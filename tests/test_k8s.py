import unittest
from unittest.mock import patch
from showmyrig.collect_k8s import collect,RESOURCES,query
class K8sTests(unittest.TestCase):
    @patch("showmyrig.collect_k8s.query")
    def test_explicit_node_and_namespace(self,q):
        rows={"namespaces":"lab <none> <none>\n","nodes":"worker-1 <none> <none>\n","pods":"pod-a lab worker-1\npod-b lab <none>\n","services":"search lab <none>\n"}
        q.side_effect=lambda c,r,n:rows.get(r)
        d=collect("cluster-a","private-context")
        pod=next(o for o in d["objekte"] if o["name"]=="pod-a")
        self.assertIn({"art":"läuft_auf","ziel":"nodes:worker-1","nachweis":"konfiguriert"},pod["beziehungen"])
        self.assertIn({"art":"enthalten_in","ziel":"namespaces:lab","nachweis":"konfiguriert"},pod["beziehungen"])
        self.assertNotIn("private-context",str(d))
        self.assertEqual(len(q.call_args_list),len(RESOURCES))
    @patch("showmyrig.collect_k8s.subprocess.run")
    def test_query_metadata_only(self,run):
        run.return_value.returncode=0;run.return_value.stdout="";query("mycontext","pods",True)
        cmd=run.call_args.args[0]
        self.assertIn("--context",cmd);self.assertIn("--all-namespaces",cmd)
        self.assertTrue(any(x.startswith("custom-columns=") for x in cmd))
        self.assertNotIn("json",cmd)
