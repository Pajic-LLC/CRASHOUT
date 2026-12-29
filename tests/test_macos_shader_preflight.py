"""Portable tests for failure-closed compilation preflight."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from verify_macos_shaders import executable, require_container, verify


class MacShaderPreflightTests(unittest.TestCase):
    @patch("verify_macos_shaders.shutil.which", return_value=None)
    @patch.dict(os.environ, {}, clear=True)
    def test_missing_tool_fails(self, _which):
        with self.assertRaisesRegex(ValueError, "Missing dxc"):
            executable("VICE_DXC", "dxc")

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

    @patch("verify_macos_shaders.run")
    def test_real_order_compiler_output_is_converter_input(self, run):
        fake_dxc, fake_msc = Path("/dxc"), Path("/msc")

        def run_fixture(tool, *args):
            if args == ("--version",):
                return tool.name
            if tool == fake_dxc:
                src = args[-1]
                self.assertIn("SV_Target", src.read_text())
                self.assertIn("ps_6_6", args)
                args[-2].write_bytes(b"DXBC-stage")
            else:
                self.assertEqual(b"DXBC-stage", args[0].read_bytes())
                args[-1].write_bytes(b"MTLB-stage")
            return ""

        run.side_effect = run_fixture
        self.assertEqual(verify(fake_dxc, fake_msc), {"dxc_version": "dxc", "msc_version": "msc"})
        self.assertEqual(run.call_count, 4)


if __name__ == "__main__":
    unittest.main()
