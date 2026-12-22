import json
import unittest
from unittest.mock import patch

from showmyrig.collect_containers import collect, connection, inspect_template, run

CID, CID2, IID, NID = "a"*64, "b"*64, "c"*64, "d"*12


def line(*values):
    return "\t".join(json.dumps(v) for v in values) + "\n"


def tag(kind, *values):
    return kind + "\t" + line(*values)


class ContainerTests(unittest.TestCase):
    @patch("showmyrig.collect_containers.run")
    def test_docker_bindings_and_private_metadata(self, run):
        responses = {
            ("container", "ls"): line(CID,"web") + line(CID2,"worker"),
            ("image", "ls"): line("sha256:"+IID,"example/app","v1") + line("sha256:"+IID,"example/app","latest"),
            ("network", "ls"): line(NID,"net","bridge"),
            ("volume", "ls"): line("data","local"),
            ("container", "inspect"): tag("I",CID,"sha256:"+IID,"running") + tag("N",CID,"net") + tag("V",CID,"data") +
                tag("I",CID2,"sha256:"+IID,"exited") + tag("N",CID2,"unlisted") + tag("V",CID2,"/private/path"),
        }
        run.side_effect = lambda p,a: responses.get(tuple(a[:2]))
        d = collect("engine-a", "docker", "private-context", host_source="host-a")
        by_name = {o["name"]: o for o in d["objekte"]}
        self.assertEqual(by_name["web"]["status"], "running")
        self.assertEqual(by_name["worker"]["status"], "exited")
        self.assertTrue(by_name["worker"]["luecken"])
        self.assertEqual(sum(o["typ"] == "image" for o in d["objekte"]), 1)
        self.assertTrue({"uses_image","attached_to","mounts_volume"}.issubset({r["art"] for r in by_name["web"]["beziehungen"]}))
        self.assertEqual(by_name["Docker"]["beziehungen"][0]["ziel_snapshot"], "host-a")
        for value in (CID, CID2, IID, "/private/path", "private-context", "unlisted"):
            self.assertNotIn(value, json.dumps(d))
        self.assertTrue(all(c.args[0] == ["docker","--context","private-context"] for c in run.call_args_list))

    @patch("showmyrig.collect_containers.run")
    def test_podman_and_ambiguous_network(self, run):
        responses = {
            ("container","ls"): line(CID,["web"]),
            ("image","ls"): line(IID,"app","v1"),
            ("network","ls"): line("d"*12,"shared","bridge")+line("e"*12,"shared","bridge"),
            ("volume","ls"): "",
            ("container","inspect"): tag("I",CID,IID,"running")+tag("N",CID,"shared")
        }
        run.side_effect = lambda p,a: responses.get(tuple(a[:2]))
        d = collect("engine-b","podman",local=True)
        obj = next(o for o in d["objekte"] if o["name"] == "web")
        self.assertFalse(any(r["art"] == "attached_to" for r in obj["beziehungen"]))
        self.assertTrue(obj["luecken"])
        self.assertTrue(all(c.args[0] == ["podman","--remote=false"] for c in run.call_args_list))

    @patch("showmyrig.collect_containers.run")
    def test_missing_inspect_and_limit(self, run):
        run.side_effect = lambda p,a: line(CID,"one")+line(CID2,"two") if a[:2] == ["container","ls"] else None
        d = collect("rig","docker","default",max_containers=1)
        c = [o for o in d["objekte"] if o["typ"] == "container"]
        self.assertEqual(len(c), 1)
        self.assertTrue(c[0]["luecken"])
        self.assertEqual(c[0]["status"], "state unknown")
        self.assertTrue(any("limit" in x["katalog"] for x in d["catalog_status"]))

    def test_explicit_context_and_fixed_template(self):
        for args in (("docker",),("docker","x",True),("podman",),("podman","x",True),("docker","-x")):
            with self.assertRaises(ValueError):
                connection(*args)
        self.assertEqual(connection("podman","remote"),["podman","--connection","remote"])
        for t in (inspect_template("Id"),inspect_template("ID")):
            for forbidden in (".Config",".Env",".Args",".Command",".Source",".Destination",".IPAddress",".Labels"):
                self.assertNotIn(forbidden,t)
            self.assertIn('eq .Type "volume"',t)
