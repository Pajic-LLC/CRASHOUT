import sys
from pathlib import Path
import unittest
import tempfile
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from brickell import district_shader
from native_cadence import summarize
from native_compare import identity, compare

class Integration(unittest.TestCase):
    def test_comparison_inputs(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for label in ('a', 'b'):
                player = root / label
                (player / 'content/runtime-shaders').mkdir(parents=True)
                (player / 'modules').mkdir()
                (player / 'vice.runtime.viceproj').write_text('world')
                (player / 'crashout').write_text(label)
                (player / 'content/runtime-shaders/kernel').write_text(label)
                (player / 'modules/game').write_text('same')
            a, b = root/'a/crashout', root/'b/crashout'
            left, right = identity(a), identity(b)
            self.assertEqual(left['assets'], right['assets'])
            self.assertNotEqual(left['shaders'], right['shaders'])
            self.assertNotEqual(left['player'], right['player'])
            (root/'b/modules/game').write_text('changed')
            with self.assertRaisesRegex(ValueError, 'content or modules'):
                compare(SimpleNamespace(baseline=a, candidate=b))

    def test_shaders(self):
        for path in (Path(__file__).resolve().parents[1]/"tools/brickell_shaders").glob("*.hlsl"):
            self.assertEqual(district_shader(path.name,path.read_bytes()),path.read_bytes())
            with self.assertRaises(ValueError):
                district_shader(path.name,b"unknown custom shader")
        self.assertEqual(district_shader("other.hlsl",b"custom"),b"custom")

    def test_cadence(self):
        row=dict(frame=2,profile="standard",width="1920",height="1080",wall_ms=500,
                 sim_ms=250,update_ms=10,render_wall_ms=450,gpu_ms=400,device_bytes=100,
                 clock_ms=500,discarded_ms=250,fixed_ticks=30)
        self.assertEqual(summarize([row])["fps"],2)
        quarter=dict(row,profile='quarter')
        self.assertEqual(summarize([quarter],'quarter')['profile'],'quarter')
        with self.assertRaises(ValueError):
            summarize([quarter],'interleaved')
        alternating=dict(row,profile='interleaved')
        self.assertEqual(summarize([alternating],'interleaved')['profile'],'interleaved')
        with self.assertRaises(ValueError):
            summarize([alternating])
        for invalid in [dict(width="960"),dict(profile="probes"),dict(fixed_ticks=8)]:
            with self.assertRaises(ValueError):
                summarize([dict(row,**invalid)])
        with self.assertRaises(ValueError):
            summarize([row,row])

if __name__=="__main__":
    unittest.main()
