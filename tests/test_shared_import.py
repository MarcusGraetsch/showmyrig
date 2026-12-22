import json,tempfile,unittest
from pathlib import Path
from showmyrig.build import load_shared
def doc():
    return {"schema":"showmyrig-share-1","snapshots":[{"id":"source-1","date":"","count":1}],"objects":[{"id":"object-1","local_id":"object-1","snapshot":"source-1","type":"agent","group":"Agents","name":"agent 1","version":"","status":"","purpose":"","location_hint":"","criticality":"","confidence":"","attributes":{},"evidence":[],"gap_count":0}],"edges":[],"findings":[],"coverage":[],"tables":[],"warnings":[],"bom":[]}
class SharedImportTests(unittest.TestCase):
    def load(self,d):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"share.json";p.write_text(json.dumps(d));return load_shared(p)
    def test_roundtrip(self):
        self.assertEqual(self.load(doc()),doc())
    def test_reject_private_extras(self):
        for change in (lambda d:d.update(private_data={"secret":"x"}),lambda d:d["findings"].append({"title":"private"}),lambda d:d["objects"][0].update(evidence=[{"source":"private"}]),lambda d:d["objects"][0].update(local_id="private-id"),lambda d:d["snapshots"][0].update(count=99)):
            d=doc();change(d)
            with self.assertRaises(ValueError):self.load(d)
    def test_reject_dangling_edge(self):
        d=doc();d["edges"]=[{"source":"object-1","target":"object-2","type":"nutzt","proof":"unbekannt"}]
        with self.assertRaises(ValueError):self.load(d)
