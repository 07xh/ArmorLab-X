from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import labctl  # noqa: E402


class NetworkRunnerTests(unittest.TestCase):
    def test_catalog_has_unique_ids(self) -> None:
        labs = labctl.load_catalog()["labs"]
        ids = [lab["id"] for lab in labs]
        self.assertEqual(len(ids), len(set(ids)))

    def test_candidate_juice_shop_is_blocked_until_digest_and_runtime_acceptance(self) -> None:
        lab = labctl.get_lab("juice-shop")
        reasons = labctl.preflight_reasons(lab)
        self.assertTrue(any("only verified labs may start" in item for item in reasons))
        self.assertTrue(any("sha256 digest" in item for item in reasons))
        with self.assertRaises(ValueError):
            labctl.build_command(lab, "start")

    def test_disabled_upstream_is_not_runnable(self) -> None:
        lab = labctl.get_lab("knossos")
        with self.assertRaises(ValueError):
            labctl.build_command(lab, "start")

    def test_unknown_lab_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            labctl.get_lab("../outside")

    def test_unknown_action_is_rejected(self) -> None:
        lab = labctl.get_lab("juice-shop")
        with self.assertRaises(ValueError):
            labctl.build_command(lab, "shell")

    def test_dry_run_does_not_execute(self) -> None:
        self.assertEqual(labctl.run_command(["docker", "compose", "version"], dry_run=True), 0)


if __name__ == "__main__":
    unittest.main()
