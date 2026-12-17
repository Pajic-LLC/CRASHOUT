import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from brickell import district_shader
from native_cadence import summarize

class Integration(unittest.TestCase):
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
