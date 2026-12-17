"""Synthetic evidence exercises matching and rejects misleading visual comparisons."""
import csv
import tempfile
from pathlib import Path
import unittest
import sys

from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import architecture_review as arch
import glass_review as glass


class ArchitectureEvidence(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.plan_file = self.root/"plan.json"
        self.plan = {"version":1, "views":{}}
        for idx,(view,labels) in enumerate(arch.VIEWS.items()):
            self.plan["views"][view] = {"camera":{
                "position":[idx*12,2,4], "rotation":[0,0,0,1],
                "field_of_view":50, "near":.05, "far":500},
                "landmarks":{label: [[x,.3],[x+.18,.3],[x+.18,.53],[x,.53]]
                             for label,x in zip(labels,(.05,.35,.65))}}
        glass.write(self.plan_file,self.plan)
        self.before,self.after = self.root/"before",self.root/"after"

    def record(self, root, run, mode="matched"):
        cameras,masks=arch.plan(self.plan_file)
        root.mkdir(exist_ok=True)
        sha=lambda text: (text*64)[:64]
        rows = {**arch.SETTINGS, "source_labels":{"game":"1"*40,"engine":"2"*40},
                "fingerprints": {"build":sha(run), "capture":sha("4"),"district":sha(run),
                                 "qa_build":{"district_sha256":sha(run),"engine":"2"*40,
                                     "shader_sha256":sha("5"),"cli_sha256":sha("6"),
                                     "room_count":0}},
                "shots":{}}
        for view,regions in masks.items():
            for time in arch.TIMES:
                name=f"{view}-{time}"
                sky=sha(time[0])
                pose=glass.authored_camera(cameras[view])
                if mode=="retargeted" and name=="skyline-day":
                    pose[0] += 1
                pixels=Image.new("RGB",glass.SIZE,
                                 (220,190,160) if time=="day" else (60,50,40))
                ImageDraw.Draw(pixels).rectangle((0,0,1919,160),fill=(10,20,25))
                if run=="b":
                    if mode=="matched":
                        for label,region in regions.items():
                            if label!="foreground_context":
                                pixels.paste((140,90,80) if time=="day" else (115,75,52),mask=region)
                    elif mode=="only-background":
                        ImageDraw.Draw(pixels).rectangle((0,0,1919,160),fill=(170,20,25))
                pixels.save(root/f"{name}.png")
                p=root/f"{name}.input"
                p.write_text(f"0 key {glass.SKIES[time][1]} 1\n1 key {glass.SKIES[time][1]} 0\n")
                trace=root/f"{name}.csv"
                with trace.open("w",newline="") as stream:
                    writer=csv.writer(stream)
                    writer.writerow(["frame","world_ticks","presentation_profile","camera_sky",
                                     "camera_x","camera_y","camera_z","camera_qx","camera_qy",
                                     "camera_qz","camera_qw","gi_active","shadow_ray",
                                     "render_ms","gpu_ms"])
                    for i in range(glass.FRAMES):
                        writer.writerow([i,round((i+1)*glass.STRIDE*1e6/120),glass.PROFILE,sky,
                                         *pose[:7],1,1,19,15])
                rows["shots"][name]=dict(
                    camera=pose,sky=sky,timings=glass.trace_summary(trace,pose,sky),
                    image=glass.digest(root/f"{name}.png"),trace=glass.digest(trace),
                    input=glass.digest(p))
        glass.write(root/"capture.json",rows)
        self.reseal(root,art=run*40)

    def reseal(self,root,art="b"*40):
        glass.write(root/"architecture.json",dict(
            plan=glass.digest(self.plan_file),capture=glass.digest(root/"capture.json"),
            art_revision=art))

    def test_matching_images_need_visual_approval(self):
        self.record(self.before,"a")
        self.record(self.after,"b")
        result=arch.compare(self.before,self.after,self.plan_file)
        self.assertEqual(result["status"],"needs_visual_review")
        self.assertEqual(len(result["shots"]),4)
        self.assertEqual(result["shots"]["skyline-day"]["landmarks"]["foreground_context"]
                         ["changed_fraction"],0)

    def test_no_op_and_off_target_change_are_not_success(self):
        self.record(self.before,"a")
        for mode in ("no-op","only-background"):
            with self.subTest(mode=mode):
                self.record(self.after,"b",mode)
                result=arch.compare(self.before,self.after,self.plan_file)
                self.assertEqual(result["status"],"missing_landmark_change")
                self.assertEqual(len(result["unchanged_landmarks"]),5)

    def test_missing_png_and_camera_shift_fail_closed(self):
        self.record(self.before,"a")
        self.record(self.after,"b","retargeted")
        with self.assertRaisesRegex(ValueError,"departed"):
            arch.compare(self.before,self.after,self.plan_file)
        self.record(self.after,"b")
        (self.after/"skyline-day.png").unlink()
        with self.assertRaises(FileNotFoundError):
            arch.compare(self.before,self.after,self.plan_file)

    def test_mixed_engine_or_room_setting_fails_closed(self):
        self.record(self.before,"a")
        self.record(self.after,"b")
        path=self.after/"capture.json"
        data=glass.read(path)
        data["fingerprints"]["qa_build"]["room_count"]=16
        glass.write(path,data)
        self.reseal(self.after)
        with self.assertRaisesRegex(ValueError,"room setting"):
            arch.compare(self.before,self.after,self.plan_file)

    def test_masks_cannot_overlap_or_leave_screen(self):
        point=self.plan["views"]["skyline"]["landmarks"]
        point["foreground_context"]=point["canopy_silhouette"]
        glass.write(self.plan_file,self.plan)
        with self.assertRaisesRegex(ValueError,"duplicate"):
            arch.plan(self.plan_file)
        point["foreground_context"]=[[-.8,.4],[.3,.2],[.4,.5]]
        glass.write(self.plan_file,self.plan)
        with self.assertRaisesRegex(ValueError,"on-screen"):
            arch.plan(self.plan_file)
