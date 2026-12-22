import json
import tempfile
import unittest
from pathlib import Path
from showmyrig.build import normalize, render, main, safe

def obj(id,typ="agent",rels=(),**kwargs):
    return {"id":id,"typ":typ,"name":id,"beziehungen":list(rels),**kwargs}

class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.base=Path(self.temp.name)
    def tearDown(self):
        self.temp.cleanup()
    def source(self,name,objs,**other):
        p=self.base/name
        p.mkdir()
        (p/"inventar.json").write_text(json.dumps({"objekte":objs,**other}))
        return name,p
    def test_isolation_and_explicit_cross_source_edges(self):
        a=self.source("vm",[obj("id",rels=[{"art":"nutzt","ziel":"id","ziel_snapshot":"k8s","nachweis":"konfiguriert"}])])
        b=self.source("k8s",[obj("id","skill")])
        d=normalize([a,b])
        self.assertNotEqual(d["objects"][0]["id"],d["objects"][1]["id"])
        self.assertEqual(len(d["edges"]),1)
        self.assertEqual(d["edges"][0]["target"],d["objects"][1]["id"])
    def test_duplicate_reference_not_guessed(self):
        a=self.source("vm",[obj("a",rels=[{"art":"nutzt","ziel":"b"}]),obj("b",ort="/etc/systemd/system/b"),obj("b",ort="/home/test/.config/systemd/user/b")])
        d=normalize([a])
        self.assertEqual(len(set(o["id"] for o in d["objects"])),3)
        self.assertEqual(d["edges"],[])
        self.assertEqual(len(d["warnings"]),2)
        self.assertNotEqual(d["objects"][1]["location_hint"],d["objects"][2]["location_hint"])
    def test_dangling_and_missing_relations(self):
        a=self.source("vm",[obj("a",rels=[{"art":"nutzt","ziel":"missing"}]),obj("b")])
        d=normalize([a]);self.assertEqual(d["edges"],[]);self.assertEqual(len(d["warnings"]),1)
    def test_redaction_and_script_escape(self):
        a=self.source("vm",[obj("a",zweck="password=not-for-export",attribute={"token":"hiddenABC","os":"Linux"},belege=[{"quelle":"secret content 123","nachweis":"beobachtet"}],name="</script><img src=x onerror=alert(1)>")])
        d=normalize([a])
        html=render(d)
        self.assertNotIn("not-for-export",html);self.assertNotIn("hiddenABC",html)
        self.assertNotIn("secret content 123",html)
        self.assertNotIn("</script><img",html)
        self.assertEqual(d["objects"][0]["attributes"],{"os":"Linux"})
        self.assertIn("[redacted]",html)
    def test_bom_and_empty_csv(self):
        a=self.source("vm",[obj("a")])
        (a[1]/"tabellen").mkdir();(a[1]/"tabellen"/"skills.csv").write_text("id,name\n")
        (a[1]/"bom").mkdir();(a[1]/"bom"/"sbom.cdx.json").write_text(json.dumps({"components":[{"name":"Python","version":"3.12","type":"application","properties":[{"name":"secret","value":"never export"}]}]}))
        d=normalize([a])
        self.assertEqual(next(t["count"] for t in d["tables"] if t["name"]=="skills"),0)
        self.assertIsNone(next(t["count"] for t in d["tables"] if t["name"]=="workflows"))
        self.assertEqual(len(d["bom"]),1);self.assertNotIn("never export",render(d))
    def test_cli_no_overwrite(self):
        a=self.source("vm",[obj("a")]);p=self.base/"out.html"
        args=["--source",f"vm={a[1]}","-o",str(p)]
        self.assertEqual(main(args),0);self.assertEqual(main(args),1)
        self.assertEqual(main(args+["--force"]),0)
        self.assertEqual(main(["--source",f"vm={a[1]}","-o",str(a[1]/"inventar.json"),"--force"]),1)

if __name__=="__main__":unittest.main()
