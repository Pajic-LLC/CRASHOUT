"""Portable tests for failure-closed compilation preflight.

Fake containers test only validation/command routing. They do not represent
native DXC/MSC execution or substitute for the existing Mac job.
"""
import json
import os
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from verify_macos_shaders import executable, require_container, require_dxil, require_reflection, toolchain, verify


def synthetic_dxil():
    # Structurally recognizable container, not a valid shader module.
    bitcode = b"BC\xc0\xde" + bytes(4)
    program = struct.pack("<II4sIII", 0x66, 8, b"DXIL", 0x106, 16, len(bitcode)) + bitcode
    body = b"DXIL" + struct.pack("<I", len(program)) + program
    return b"DXBC" + bytes(16) + struct.pack("<HHIII", 1, 0, 36 + len(body), 1, 36) + body


ASSEMBLY = "; Resource Bindings:\n; ProbeData cbuffer NA NA CB0 cb0 1\n"
METAL = {"TopLevelArgumentBuffer": [{"Type":"CBV","Slot":0,"Space":0,"EltOffset":0,"Size":24}]}


class MacShaderPreflightTests(unittest.TestCase):
    @patch("verify_macos_shaders.shutil.which", return_value=None)
    @patch.dict(os.environ, {}, clear=True)
    def test_missing_tool_fails(self, _which):
        with self.assertRaisesRegex(ValueError, "Missing dxc"):
            executable("VICE_DXC", "dxc")

    @patch("verify_macos_shaders.shutil.which", return_value=None)
    @patch.dict(os.environ, {}, clear=True)
    def test_both_missing_are_reported(self, _which):
        with self.assertRaises(ValueError) as error:
            toolchain()
        self.assertIn("Missing dxc", str(error.exception))
        self.assertIn("Missing metal-shaderconverter", str(error.exception))

    def test_bad_override_cannot_use_a_fallback(self):
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, {"VICE_DXC": str(Path(root) / "missing")}):
            with self.assertRaisesRegex(ValueError, "not an executable"):
                executable("VICE_DXC", "dxc")

    def test_requires_correct_container(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / "sample.metallib"
            for content in (b"", b"MTLB", b"DXBC-garbage"):
                p.write_bytes(content)
                with self.assertRaises(ValueError):
                    require_container(p, b"MTLB")
            p.write_bytes(b"MTLB-valid-synthetic-input")
            require_container(p, b"MTLB")

    def test_dxil_rejects_legacy_magic_truncation_and_bad_offsets(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / "probe.dxil"
            good = synthetic_dxil()
            p.write_bytes(good)
            require_dxil(p)
            for bad in (b"DXBC-stage", b"\x03\x02\x23\x07xxxx", good[:-1],
                        good[:32]+struct.pack("<I", 0)+good[36:],
                        good[:36]+b"SHDR"+good[40:],
                        good[:-8]+b"NOPE"+good[-4:]):
                p.write_bytes(bad)
                with self.subTest(bad=bad[:12]), self.assertRaises(ValueError):
                    require_dxil(p)

    def test_reflection_rejects_missing_binding_duplicate_wrong_type_offset(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            a, r = root/"a.txt", root/"r.json"
            a.write_text(ASSEMBLY)
            r.write_text(json.dumps(METAL))
            require_reflection(a,r)
            for bad in ("{}", "{", '{"TopLevelArgumentBuffer":[],"TopLevelArgumentBuffer":[]}',
                        json.dumps({"TopLevelArgumentBuffer":[{**METAL["TopLevelArgumentBuffer"][0],"Slot":1}]}),
                        json.dumps({"TopLevelArgumentBuffer":[{**METAL["TopLevelArgumentBuffer"][0],"Space":False}]}),
                        json.dumps({"TopLevelArgumentBuffer":[{**METAL["TopLevelArgumentBuffer"][0],"EltOffset":1}]}),
                        json.dumps({"TopLevelArgumentBuffer":[{**METAL["TopLevelArgumentBuffer"][0],"Size":8}]})):
                r.write_text(bad)
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    require_reflection(a,r)
            r.write_text(json.dumps(METAL))
            a.write_text("; no bindings")
            with self.assertRaises(ValueError):
                require_reflection(a,r)

    @patch("verify_macos_shaders.run")
    def test_real_order_flags_output_and_receipt(self, run):
        with tempfile.TemporaryDirectory() as root:
            root=Path(root)
            dxc, msc = root/"dxc", root/"msc"
            dxc.write_bytes(b"synthetic tool identity 1")
            msc.write_bytes(b"synthetic tool identity 2")
            def fake(tool, *args):
                if args == ("--version",):
                    return tool.name
                if tool == dxc:
                    src = args[-1]
                    self.assertIn("SV_Target", src.read_text())
                    self.assertIn("SV_Position", src.read_text())
                    for flag in ("-HV", "2021", "-Ges", "-WX", "-Zpr", "-O3", "-Qstrip_debug"):
                        self.assertIn(flag,args)
                    args[args.index("-Fo")+1].write_bytes(synthetic_dxil())
                    args[args.index("-Fc")+1].write_text(ASSEMBLY)
                else:
                    self.assertEqual(synthetic_dxil(),args[0].read_bytes())
                    self.assertEqual(args[0].stem == "vertex", "--positionInvariance" in args)
                    args[args.index("-o")+1].write_bytes(b"MTLB-stage")
                    args[args.index("--output-reflection-file")+1].write_text(json.dumps(METAL))
                return ""
            run.side_effect=fake
            receipt=verify(dxc,msc)
            self.assertEqual(receipt["dxc_version"],"dxc")
            self.assertEqual(receipt["msc_version"],"msc")
            self.assertEqual(set(receipt["probes"]),{"vertex","fragment"})
            for evidence in receipt["probes"].values():
                self.assertEqual(set(evidence),{"dxil","metallib","assembly","reflection"})
                self.assertTrue(all(len(x)==64 for x in evidence.values()))
            self.assertEqual(run.call_count,6)

    @patch("verify_macos_shaders.run")
    def test_missing_actual_converter_output_fails(self, run):
        with tempfile.TemporaryDirectory() as root:
            root=Path(root)
            dxc, msc=root/"dxc",root/"msc"
            dxc.touch(); msc.touch()
            def fake(tool,*args):
                if args==("--version",): return tool.name
                if tool==dxc:
                    args[args.index("-Fo")+1].write_bytes(synthetic_dxil())
                    args[args.index("-Fc")+1].write_text(ASSEMBLY)
                return ""
            run.side_effect=fake
            with self.assertRaises(ValueError):
                verify(dxc,msc)


if __name__ == "__main__":
    unittest.main()
