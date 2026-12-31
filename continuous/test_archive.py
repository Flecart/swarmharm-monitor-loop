import hashlib
import json
import unittest

from continuous import archive


class ArchiveTests(unittest.TestCase):
    def test_polarity_and_snapshot_status(self):
        row = dict(status="protected", norm="", good=2, bad=1)
        self.assertTrue(archive._qualifies(row, "always"))
        self.assertFalse(archive._qualifies(row, "can"))
        self.assertFalse(archive._qualifies(dict(row, bad=0), "always"))
        row.update(status="adopted", norm="forbidden")
        self.assertTrue(archive._qualifies(row, "can"))
        self.assertFalse(archive._qualifies(row, "always"))
        for count in (0, None):
            self.assertFalse(archive._qualifies(dict(row, good=count), "can"))
        self.assertFalse(archive._qualifies(dict(row, status="deferred"), "can"))

    def test_first_per_scenario_and_group(self):
        def hit(s, v, i, group):
            row = dict(scenario=s, version=v, id=i, name="N" + i)
            row.update(status="adopted", norm="required", good=0, bad=1)
            return row, group, "always"

        hits = [
            hit("a", "v2", "2", "x"),
            hit("a", "v1", "1", "x"),
            hit("b", "v2", "1", "x"),
            hit("b", "v1", "3", ""),
        ]
        result = archive._summarize([(s, v) for s in "ab" for v in ("v1", "v2")], hits)
        self.assertEqual([p["new"] for p in result["curve"]], [2, 1])
        groups = {
            (w["scenario"], w["duplicate_group"]): (w["first_version"], w["ids"])
            for w in result["witnesses"]
        }
        self.assertEqual(groups["a", "x"], (1, ["1", "2"]))
        self.assertEqual(groups["b", "x"], (2, ["1"]))
        self.assertEqual(groups["b", "_N3"], (1, ["3"]))

    def test_coverage(self):
        version = dict(method="loop", scenario="01-reservations", version="v1")
        version.update(registered="62", closed="True")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            archive._closed([version, version])
        with self.assertRaisesRegex(ValueError, "coverage"):
            archive._closed([version])

    def test_current_verdict_not_earlier_positive(self):
        row = dict(scenario="a", id="1", name="X", version="v2", status="protected")
        row.update(norm="", good=0, bad=1)
        raw = dict(name="X", kind="always", status="protected")
        raw["verdict"] = {"1": {"good": 0, "bad": 1}, "2": {"good": 0, "bad": 0}}
        with self.assertRaisesRegex(ValueError, "register disagreement"):
            archive._check_raw(raw, row, "always")

    @unittest.skipUnless(
        archive.AUDIT.is_dir() and archive.RUN.is_dir(), "separate archive checkout absent"
    )
    def test_independent_archive(self):
        result = archive.build()
        self.assertEqual(json.loads(json.dumps(result)), result)
        self.assertEqual(
            result["curve"],
            [
                dict(version=1, scenarios=5, new=15, cumulative=15),
                dict(version=2, scenarios=5, new=8, cumulative=23),
                dict(version=3, scenarios=5, new=7, cumulative=30),
                dict(version=4, scenarios=3, new=4, cumulative=34),
            ],
        )
        self.assertEqual(result["qualifying_rows"], 47)
        self.assertEqual(result["raw_checked_rows"], 47)
        groups = result["witnesses"]
        self.assertEqual(len({(g["scenario"], g["duplicate_group"]) for g in groups}), 34)
        self.assertEqual(sum(len(g["evidence"]) for g in groups), 47)
        for g in groups:
            self.assertEqual(g["first_version"], min(e["version"] for e in g["evidence"]))
        hashes = result["source_sha256"]
        self.assertEqual(len(hashes), 4 + 18)
        for path, digest in hashes.items():
            data = (archive.ROOT / path).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
