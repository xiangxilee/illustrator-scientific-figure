import json
import tempfile
import unittest
from pathlib import Path

from scripts import audit, diagram, ring, study

ROOT = Path(__file__).resolve().parents[1]


def asset(name):
    return json.loads((ROOT / "assets" / name).read_text("utf8"))


class DiagramTests(unittest.TestCase):
    def setUp(self):
        self.spec = asset("feedback.example.json")

    def test_return_and_signs(self):
        ops = {o["name"]: o for o in diagram.build(self.spec)["operations"]}
        self.assertEqual(ops["return"]["points"], [[71, 41], [23, 41], [23, 25]])
        self.assertEqual(ops["negative"]["text"], "−")
        self.assertEqual(ops["positive"]["text"], "+")

    def test_label_only(self):
        before = diagram.build(self.spec)["operations"]
        self.spec["nodes"]["drive"]["label"] = "PWM drive"
        after = diagram.build(self.spec)["operations"]
        diffs = [
            (a["name"], k)
            for a, b in zip(before, after, strict=True)
            for k in set(a) | set(b)
            if a.get(k) != b.get(k)
        ]
        self.assertEqual(diffs, [("text-drive", "text")])

    def test_bad_connection(self):
        for target in ["missing.E", "sum.W", "motor.E"]:
            self.spec["edges"][-1]["to"] = target
            with self.assertRaises(ValueError):
                diagram.build(self.spec)

    def test_unused(self):
        self.spec["nodes"]["pid"]["ports"]["N"] = "in"
        with self.assertRaisesRegex(ValueError, "Unconnected"):
            diagram.build(self.spec)

    def test_obstacle(self):
        self.spec["layout"]["sense"] = [85, 41, 28, 11]
        self.spec["routes"]["return"]["via"] = [[49, 41], [49, 10], [23, 10], [23, 35]]
        with self.assertRaisesRegex(ValueError, "cuts through pid"):
            diagram.build(self.spec)

    def test_bad_geometry(self):
        for x in (float("nan"), -30, 50, 170):
            self.spec["layout"]["drive"][0] = x
            with self.assertRaises(ValueError):
                diagram.build(self.spec)

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):
            json.loads('{"one": 1, "one": 2}', object_pairs_hook=diagram.unique_items)

    def test_ring(self):
        spec = asset("ring.example.json")
        result = ring.build(spec)
        self.assertEqual(len(result["angles_ccw_deg"]), 16)
        self.assertEqual(result["angles_ccw_deg"][1]["M"], 67.5)
        spec["magnetization"] = None
        self.assertFalse(
            any(o["op"] == "arrow" for o in ring.build(spec)["operations"])
        )


class AuditTests(unittest.TestCase):
    def test_bright(self):
        out = audit.palette(asset("palette.json")["qualitative"]["hex"])
        self.assertEqual(len(out["contrast_under_3"]), 3)
        self.assertEqual(len(out["gray_delta_L_under_10"]), 6)

    def test_scale(self):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "simple.svg"
            f.write_text(
                '<svg viewBox="0 0 305.71652 210"><text font-size="9px">A</text></svg>'
            )
            self.assertEqual(audit.inspect_svg(f, 89)["estimated_pt"], [7.427])
            self.assertEqual(audit.inspect_svg(f, 107.85)["estimated_pt"], [9.0])
            f.write_text(
                '<svg viewBox="0 0 100 100"><g transform="scale(2)"><text font-size="9">A</text></g></svg>'
            )
            self.assertIsNone(audit.inspect_svg(f, 89)["estimated_pt"])

    def test_missing(self):
        with tempfile.TemporaryDirectory() as td:
            self.assertEqual(len(audit.audit(Path(td), 100)["incomplete"]), 3)


class ReviewTests(unittest.TestCase):
    def setUp(self):
        d = self.record = study.template("edit")
        d["task"] = dict.fromkeys(d["task"], "demo")
        d["evidence"] = [
            dict(
                claim="changed label",
                basis="input",
                treatment="label",
                **{"class": "fact"},
            )
        ]
        q = d["review"]
        q.update(
            science="pass",
            basis="file diff",
            views=dict.fromkeys(q["views"], "observed"),
            scores=study.LIMITS.copy(),
            reasons=dict.fromkeys(study.LIMITS, "checked"),
        )

    def test_edit_skips_search(self):
        text, issues = study.review(self.record)
        self.assertFalse(issues)
        self.assertIn("100/100", text)

    def test_failed_science(self):
        self.record["review"]["science"] = "fail"
        text, issues = study.review(self.record)
        self.assertTrue(issues)
        self.assertNotIn("100/100", text)

    def test_incomplete_view(self):
        self.record["review"]["views"]["print"] = ""
        self.assertTrue(study.review(self.record)[1])

    def test_candidates(self):
        self.record["mode"] = "create"
        self.record["research"]["references"] = [study.reference() for _ in range(3)]
        text, issues = study.review(self.record)
        self.assertIn("已阅并去重 0 图", text)
        self.assertTrue(issues)

    def test_verified_requires_proof(self):
        self.record["rules"] = [dict(status="verified", rule="example", scope="demo")]
        self.assertTrue(study.review(self.record)[1])

    def test_bad_score(self):
        self.record["review"]["scores"]["science"] = 31
        self.assertTrue(study.review(self.record)[1])
