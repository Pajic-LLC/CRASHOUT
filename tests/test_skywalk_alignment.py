"""No private photos: exact PNG binding and normalized skywalk framing fixtures."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import subprocess
import unittest

from PIL import Image, ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import skywalk_alignment as qa


def rect(x0,y0,x1,y1):
    return [[x0,y0],[x1,y0],[x1,y1],[x0,y1]]


LABELS=dict(left="rounded tower and layered podium",
            right="two unequal stepped masses",canopy="folded upper ribbon",
            bridge="lower diagonal crossing")
BASE={
    "left":[rect(.03,.23,.38,.96),rect(.05,.08,.23,.41)],
    "right":[rect(.63,.37,.97,.96),rect(.65,.16,.76,.44),rect(.80,.05,.95,.45)],
    "canopy":[rect(.38,.28,.62,.42)],
    "bridge":[rect(.38,.45,.62,.51)],
}


class SkywalkAlignment(unittest.TestCase):
    def input(self,sha="a",forms=BASE,labels=LABELS,size=(1024,576),view="layered_crossing"):
        return view,size,sha*64,labels,{p:qa.combined_mask(form) for p,form in forms.items()}

    def test_small_photographic_drift_still_requires_review(self):
        forms=dict(BASE,right=[rect(.64,.37,.97,.96),*BASE["right"][1:]])
        out=qa.compare(self.input(),self.input("b",forms))
        self.assertEqual(out["status"],"needs_visual_review")
        self.assertEqual(out["flags"],[])
        self.assertGreater(out["reference"]["center_gap"]["0.60"],.22)

    def test_wrong_height_center_obstruction_and_canopy_shift(self):
        forms=dict(BASE,left=[rect(.03,.37,.53,.96)],canopy=[rect(.52,.47,.86,.71)])
        out=qa.compare(self.input(),self.input("b",forms))
        self.assertEqual(out["status"],"framing_mismatch")
        self.assertIn("left_apparent_height",out["flags"])
        self.assertIn("visual_center_width",out["flags"])
        self.assertIn("canopy_framing",out["flags"])
        self.assertIn("skyline_contour",out["flags"])
        self.assertIn("crossing_layers_not_separate",out["flags"])

    def test_open_sky_is_distinct_and_a_sky_loss_is_visible(self):
        marks={p:BASE[p] for p in qa.MASSES}
        marks["sky_aperture"]=[rect(.38,.05,.63,.36)]
        labels={p:LABELS[p] for p in qa.MASSES}
        labels["sky_aperture"]="clear upper opening"
        a=self.input(forms=marks,labels=labels,view="open_sky")
        tight=dict(marks,sky_aperture=[rect(.40,.34,.60,.47)])
        b=self.input("b",forms=tight,labels=labels,view="open_sky")
        self.assertEqual(qa.compare(a,b)["flags"],["sky_aperture_framing"])
        with self.assertRaisesRegex(ValueError,"open-sky and layered"):
            qa.compare(a,self.input("b"))

    def test_wrong_mass_identity_or_crop_is_not_comparable(self):
        labels=dict(LABELS,left=LABELS["right"],right=LABELS["left"])
        with self.assertRaisesRegex(ValueError,"visual identities"):
            qa.compare(self.input(),self.input("c",labels=labels))
        with self.assertRaisesRegex(ValueError,"aspect"):
            qa.compare(self.input(),self.input("c",size=(1000,600)))
        with self.assertRaisesRegex(ValueError,"distinct"):
            qa.compare(self.input(),self.input())

    def test_missing_anchors_and_bad_polygon_fail_closed(self):
        forms=dict(BASE,left=[rect(.03,.04,.34,.23)])
        with self.assertRaisesRegex(ValueError,"Incomplete"):
            qa.compare(self.input(),self.input("b",forms))
        forms=dict(BASE,left=[rect(-.03,.04,.34,.83)])
        with self.assertRaisesRegex(ValueError,"normalized"):
            self.input(forms=forms)

    def test_annotations_bound_to_exact_input_bytes(self):
        with tempfile.TemporaryDirectory() as scratch:
            root=Path(scratch)
            png, plan=root/"synthetic.png",root/"local.json"
            image=Image.new("RGB",(1024,576))
            ImageDraw.Draw(image).rectangle((5,5,300,100),fill=(160,80,40))
            image.save(png)
            unsigned=png.read_bytes()
            data=dict(version=1,view="layered_crossing",size=[1024,576],
                      image_sha256=hashlib.sha256(unsigned).hexdigest(),
                      landmarks={p:dict(label=LABELS[p],polygons=BASE[p]) for p in qa.VIEWS["layered_crossing"]})
            plan.write_text(json.dumps(data))
            self.assertEqual(qa.load(png,plan)[3],LABELS)
            png.write_bytes(unsigned+b"changed")
            with self.assertRaisesRegex(ValueError,"exact source"):
                qa.load(png,plan)
            blank=Image.new("RGB",(1024,576))
            blank.save(png)
            data["image_sha256"]=hashlib.sha256(png.read_bytes()).hexdigest()
            plan.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,"featureless"):
                qa.load(png,plan)

    def test_cli_reports_wrong_composition(self):
        with tempfile.TemporaryDirectory() as scratch:
            root=Path(scratch)
            forms=dict(BASE,left=[rect(.03,.38,.53,.96)])
            args=[]
            for side,tone,parts in (("reference",120,BASE),("candidate",240,forms)):
                png,plan=root/f"{side}.png",root/f"{side}.json"
                image=Image.new("RGB",(1024,576))
                ImageDraw.Draw(image).rectangle((5,5,300,100),fill=(tone,80,40))
                image.save(png)
                plan.write_text(json.dumps(dict(
                    version=1,view="layered_crossing",size=[1024,576],
                    image_sha256=hashlib.sha256(png.read_bytes()).hexdigest(),
                    landmarks={p:dict(label=LABELS[p],polygons=parts[p]) for p in parts})))
                args.extend((f"--{side}",str(png),f"--{side}-annotation",str(plan)))
            output=root/"out.json"
            run=subprocess.run([sys.executable,str(Path(qa.__file__)),*args,"--output",str(output)],
                               check=False,capture_output=True)
            self.assertEqual(run.returncode,2,run.stderr.decode())
            self.assertEqual(json.loads(output.read_text())["status"],"framing_mismatch")
