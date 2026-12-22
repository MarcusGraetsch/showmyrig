import json
import unittest
from unittest.mock import patch

from showmyrig.collect_k8s import collect, RESOURCES, query, template


def row(tag, *values):
    return tag + "\t" + "\t".join(json.dumps(v) for v in values) + "\n"


def obj(name, ns, uid, node="", phase="", replicas=""):
    return row("O", name, ns, uid, node, phase, replicas)


class K8sTests(unittest.TestCase):
    @patch("showmyrig.collect_k8s.query")
    def test_uid_verified_topology(self, q):
        rows = {
            "namespaces": obj("lab", "", "00000001"),
            "nodes": obj("worker-1", "", "00000002"),
            "deployments.apps": obj("api", "lab", "00000003", replicas="2"),
            "replicasets.apps": obj("api-rs", "lab", "00000004") + row("R", "api-rs", "lab", "apps/v1", "Deployment", "api", "00000003"),
            "pods": (obj("pod-a", "lab", "00000005", "worker-1", "Running") +
                     row("R", "pod-a", "lab", "apps/v1", "ReplicaSet", "api-rs", "00000004") +
                     row("C", "pod-a", "lab", "disk") +
                     obj("pod-b", "lab", "00000006") +
                     row("R", "pod-b", "lab", "apps/v1", "ReplicaSet", "api-rs", "00009999")),
            "services": obj("search", "lab", "00000007"),
            "ingresses.networking.k8s.io": obj("ingress", "lab", "00000008") + row("I", "ingress", "lab", "search"),
            "endpointslices.discovery.k8s.io": (
                obj("search-slice", "lab", "00000009") + row("S", "search-slice", "lab", "search") +
                row("R", "search-slice", "lab", "v1", "Service", "search", "00000007") +
                row("E", "search-slice", "lab", "Pod", "lab", "pod-a", "00000005") +
                row("E", "search-slice", "lab", "Pod", "lab", "pod-b", "00009999") +
                row("E", "search-slice", "lab", "Pod", "other-ns", "pod-b", "00000006")),
            "persistentvolumeclaims": obj("disk", "lab", "00000010") + row("V", "disk", "lab", "pv-disk"),
            "persistentvolumes": obj("pv-disk", "", "00000011"),
        }
        q.side_effect = lambda c, r, n, s=None: rows.get(r)
        d = collect("cluster-a", "private-context")
        items = {o["name"]: o for o in d["objekte"]}
        def links(name):
            return {(r["art"], r["ziel"]) for r in items[name]["beziehungen"]}
        self.assertIn(("läuft_auf", "nodes:worker-1"), links("pod-a"))
        self.assertIn(("enthalten_in", "namespaces:lab"), links("pod-a"))
        self.assertIn(("owned_by", "replicasets.apps:lab:api-rs"), links("pod-a"))
        self.assertIn(("owned_by", "deployments.apps:lab:api"), links("api-rs"))
        self.assertNotIn(("owned_by", "replicasets.apps:lab:api-rs"), links("pod-b"))
        self.assertIn(("backend_ref", "pods:lab:pod-a"), links("search"))
        self.assertNotIn(("backend_ref", "pods:lab:pod-b"), links("search"))
        self.assertIn(("has_endpoint_slice", "endpointslices.discovery.k8s.io:lab:search-slice"), links("search"))
        self.assertIn(("backend_ref", "services:lab:search"), links("ingress"))
        self.assertIn(("uses_claim", "persistentvolumeclaims:lab:disk"), links("pod-a"))
        self.assertIn(("bound_to", "persistentvolumes:pv-disk"), links("disk"))
        self.assertTrue(items["pod-b"]["luecken"])
        self.assertEqual(items["api"]["attribute"]["replicas"], 2)
        self.assertNotIn("private-context", str(d))
        self.assertNotIn("00000005", str(d))
        self.assertEqual(len(q.call_args_list), len(RESOURCES))

    @patch("showmyrig.collect_k8s.query")
    def test_namespace_scope_does_not_list_unselected_cluster_resources(self, q):
        q.side_effect = lambda c, r, n, s=None: obj("lab", "", "00000001") if r == "namespaces" else ""
        d = collect("rig", "context", ["lab"])
        self.assertTrue(all(call.args[3] == "lab" for call in q.call_args_list))
        self.assertFalse(any(call.args[1] in ("nodes", "persistentvolumes") for call in q.call_args_list))
        self.assertTrue(any(x["status"] == "nicht ausgewählt" for x in d["catalog_status"]))

    @patch("showmyrig.collect_k8s.query")
    def test_disagreeing_slice_owner_does_not_imply_service_backend(self, q):
        rows = {
            "services": obj("svc", "lab", "00000001"),
            "pods": obj("pod", "lab", "00000002"),
            "endpointslices.discovery.k8s.io": (
                obj("slice", "lab", "00000003") + row("S", "slice", "lab", "svc") +
                row("R", "slice", "lab", "v1", "Service", "svc", "00009999") +
                row("E", "slice", "lab", "Pod", "lab", "pod", "00000002"))
        }
        q.side_effect = lambda c,r,n,s=None: rows.get(r)
        d = collect("rig", "context")
        svc = next(o for o in d["objekte"] if o["name"] == "svc")
        self.assertFalse(any(r["art"] in ("backend_ref", "has_endpoint_slice") for r in svc["beziehungen"]))

    @patch("showmyrig.collect_k8s.query")
    def test_argocd_repository_links_are_metadata_only(self, q):
        rows = {
            "applications.argoproj.io": obj("orders", "argocd", "00000012") +
                row("G", "orders", "argocd", "https://git.example.test/team/orders.git?token=not-exported"),
            "appprojects.argoproj.io": obj("platform", "argocd", "00000013") +
                row("G", "platform", "argocd", "ssh://git@git.example.test/team/*"),
        }
        q.side_effect = lambda c, r, n, s=None: rows.get(r)
        d = collect("cluster-a", "private-context")
        apps = {o["name"]: o for o in d["objekte"]}
        app_links = apps["orders"]["beziehungen"]
        project_links = apps["platform"]["beziehungen"]
        self.assertTrue(any(r["art"] == "configured_from" for r in app_links))
        self.assertTrue(any(r["art"] == "allows_repository" for r in project_links))
        repos = [o for o in d["objekte"] if o["typ"] == "repository"]
        self.assertEqual(len(repos), 2)
        self.assertIn("git.example.test/team/orders.git", {o["name"] for o in repos})
        self.assertIn("git.example.test/team/*", {o["name"] for o in repos})
        self.assertNotIn("token=not-exported", str(d))
        self.assertNotIn("git@", str(d))

    @patch("showmyrig.collect_k8s.subprocess.run")
    def test_query_metadata_only(self, run):
        run.return_value.returncode = 0
        run.return_value.stdout = b""
        query("mycontext", "pods", True, "lab")
        cmd = run.call_args.args[0]
        self.assertIn("--context", cmd)
        self.assertIn("--namespace", cmd)
        self.assertNotIn("--all-namespaces", cmd)
        self.assertTrue(any(x.startswith("go-template=") for x in cmd))
        self.assertNotIn("json", cmd)
        for resource, _, _ in RESOURCES:
            t = template(resource)
            for forbidden in (".env", ".command", ".args", ".data", ".tls", ".addresses", ".hostIP", ".podIP", ".hostPath", ".spec.selector"):
                self.assertNotIn(forbidden, t)
