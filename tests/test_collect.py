import unittest
from unittest.mock import patch
from showmyrig.collect_linux import collect
class CollectorTest(unittest.TestCase):
    @patch("showmyrig.collect_linux.run")
    def test_scoped_metadata(self,r):
        r.side_effect=["ii \tpython3\t3.12\nrc \told-package\t1\n","agent.service enabled enabled\nagent.timer disabled disabled\ninvalid.service extra flags\n"]
        d=collect("lab",True,True)
        self.assertIn("host",[o["id"] for o in d["objekte"]])
        self.assertIn("pkg:python3",[o["id"] for o in d["objekte"]])
        self.assertNotIn("pkg:old-package",[o["id"] for o in d["objekte"]])
        self.assertEqual(len(r.call_args_list),2)
        self.assertTrue(all(o["attribute"] is not None for o in d["objekte"]))
        self.assertNotIn("active",[o["status"] for o in d["objekte"]])
    def test_invalid_alias(self):
        with self.assertRaises(ValueError):collect("bad alias")
