import json
import sys
from pathlib import Path
import unittest
import tempfile
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from brickell import district_shader
from native_cadence import summarize, measurement
from world_reuse import DOCS, rows, check_route, visual_summary, ray_summary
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
            with self.assertRaisesRegex(ValueError, 'identical players'):
                compare(SimpleNamespace(baseline=a, candidate=b, world_ray_reuse='trace'))
            (root/'b/modules/game').write_text('changed')
            with self.assertRaisesRegex(ValueError, 'content or modules'):
                compare(SimpleNamespace(baseline=a, candidate=b))

    def test_native_windows(self):
        for i, label in enumerate('ABBA', 1):
            data = rows(DOCS / f'world-lighting/abfinal/{i}-{label}/native.csv')
            run = measurement(data, 'interleaved', 4, 44)
            self.assertEqual((run['first_frame'], run['samples']), (6, 44))
            self.assertEqual(run['fps'], summarize(data[4:48], 'interleaved')['fps'])
            with self.assertRaises(ValueError):
                measurement(data[:47], 'interleaved', 4, 44)
            with self.assertRaises(ValueError):
                measurement(data[:3] + data[4:], 'interleaved', 4, 40)

    def test_route(self):
        base = DOCS / 'world-lighting'
        data = rows(base / 'world/frames.csv')
        check_route(data, 'interleaved')
        for change in (dict(gi_active='0'), dict(camera_x='nan'), dict(camera_sky='different'),
                       dict(world_ticks='1'), dict(ray_instances='0'), dict(frame='7')):
            with self.assertRaises(ValueError):
                check_route([dict(data[0], **change)] + data[1:], 'interleaved')
        report = json.loads((base / 'compare-screen-world.json').read_text())
        summary = visual_summary(report)
        self.assertEqual(summary['display']['changed_pixels'], 23237)
        self.assertEqual(summary['display']['peak'], 29)
        with self.assertRaises(ValueError):
            visual_summary(dict(report, size=[641, 361]))
        with self.assertRaises(ValueError):
            visual_summary(dict(report, frames=report['frames'][:-1]))
        report['frames'][0]['display']['edge_count'] = 0
        with self.assertRaises(ValueError):
            visual_summary(report)

    def test_counters(self):
        def log(saved):
            return '\n'.join(f'VICE_WORLD_RAY_COUNTERS frame={n} eligible=100 '
                             f'traced={100-saved} reused={saved}' for n in range(1, 30))
        self.assertEqual(ray_summary('', '')['status'], 'unavailable')
        self.assertEqual(ray_summary(log(0), log(0))['status'], 'no_reduction')
        result = ray_summary(log(0), log(20))
        self.assertEqual((result['control_traced'], result['candidate_traced']), (1700, 1360))
        for invalid in ['', log(20).replace('frame=18 ', 'frame=17 '),
                        log(20).replace('traced=80', 'traced=79'),
                        log(20).replace('eligible=100 traced=80', 'eligible=99 traced=79')]:
            with self.assertRaises(ValueError):
                ray_summary(log(0), invalid)
        with self.assertRaises(ValueError):
            ray_summary(log(1), log(20))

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
