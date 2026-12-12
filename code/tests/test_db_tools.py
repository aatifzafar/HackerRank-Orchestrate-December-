"""Tests for DatabaseManager and DataToolbox against actual challenge datasets."""

from __future__ import annotations

import unittest

from db.connection import DatabaseError, DatabaseManager
from db.tools import DataToolbox


class TestDatabaseAndTools(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.db = DatabaseManager()
        cls.toolbox = DataToolbox(db_manager=cls.db)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.db.close_all()

    def test_missing_database_raises_clean_error(self) -> None:
        bad_db = DatabaseManager(dataset_dir="nonexistent_dir_xyz")
        with self.assertRaises(DatabaseError):
            bad_db.get_connection("ads")

    def test_get_marketing_request_and_brief(self) -> None:
        req = self.toolbox.get_marketing_request("case_01", csv_name="sample_marketing_requests.csv")
        self.assertEqual(req["campaign_id"], "campaign_03")
        self.assertEqual(req["as_of"], "2026-06-05")
        self.assertEqual(req["budget_usd"], 180.0)
        self.assertEqual(req["objective"], "cost_per_outcome")

        brief = self.toolbox.get_campaign_brief("campaign_03")
        self.assertEqual(brief["campaign_id"], "campaign_03")
        self.assertIn("Starbucks", brief["title"])

    def test_ineligible_and_peer_scope_exclusion(self) -> None:
        # case_02 (IKEA) has an ineligible Chicago scope in case_scopes; get_eligible_scopes must exclude it
        eligible = self.toolbox.get_eligible_scopes("case_02")
        all_scopes = self.toolbox.get_all_case_scopes("case_02")
        self.assertGreater(len(all_scopes), len(eligible))
        for s in eligible:
            self.assertEqual(s["eligible"], 1)
            self.assertEqual(s["case_id"], "case_02")

        # Verify peer scopes (case_id IS NULL) are never returned
        deliveries = self.toolbox.get_delivery_performance("case_02", "2026-01-17")
        eligible_ids = {s["scope_id"] for s in eligible}
        for d in deliveries:
            self.assertIn(d["scope_id"], eligible_ids)

    def test_campaign_ads_and_ab_tests_and_video_segments(self) -> None:
        ads = self.toolbox.get_campaign_ads("campaign_03", include_peers=False)
        self.assertTrue(all(a["ad_source"] == "campaign" for a in ads))

        deliveries = self.toolbox.get_delivery_performance("case_01", "2026-06-05")
        d_ids = [d["delivery_id"] for d in deliveries]
        ab = self.toolbox.get_ab_test_results(d_ids, "2026-06-05")
        self.assertTrue(any(r["comparison_id"] == "ab-test_01" for r in ab))

        vids = self.toolbox.get_video_segment_metrics(d_ids, "2026-06-05")
        self.assertGreater(len(vids), 0)
        self.assertTrue(all(v["reported_on"] <= "2026-06-05" for v in vids))


if __name__ == "__main__":
    unittest.main()
