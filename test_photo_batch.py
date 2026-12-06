import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageDraw
from render_photo_batch import render_batch

def brief():
    return {"brand":"Example","header":"SYNTHETIC DEMO","items":[
        {"id":f"demo-{i:02}","category":"Fit check","design":{"overlay_headline":f"Measure your space {i}","supporting_text":"Check the available space before choosing a product."}} for i in range(1,11)]}

class RendererTests(unittest.TestCase):
    def test_batch(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            source=root/"synthetic.png"
            im=Image.new("RGB",(600,400),"white")
            ImageDraw.Draw(im).rectangle((25,25,575,375),fill="navy")
            im.save(source)
            out=root/"drafts"
            report=render_batch(brief(),source,out)
            self.assertEqual(report["status"],"needs_review")
            self.assertEqual(len(report["items"]),10)
            self.assertEqual(len({r["sha256"] for r in report["items"]}),10)
            self.assertTrue((out/"contact-sheet.jpg").exists())
            for row in report["items"]:
                with Image.open(out/row["path"]) as result:
                    self.assertEqual(result.size,(1000,1500))
            with self.assertRaises(ValueError):
                render_batch(brief(),source,out)
    def test_bad_brief_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            b=brief()
            b["items"][0]["id"]="../escape"
            with self.assertRaises(ValueError):
                render_batch(b,Path(d)/"photo.png",Path(d)/"out")

if __name__=="__main__":
    unittest.main()
