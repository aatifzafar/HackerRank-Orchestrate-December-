"""Tests for temporal cutoff, latest-snapshot selection, and pending/zero states."""

from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

from db.connection import DatabaseManager
from db.tools import DataToolbox
from engine.snapshots import (
    MeasurementStatus,
    resolve_latest_ad_limits,
    resolve_latest_outcome_snapshots,
    resolve_latest_secondary_snapshots,
)


class TestSnapshots(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.toolbox = DataToolbox()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.toolbox.db.close_all()

    def test_multiple_snapshots_and_future_exclusion(self) -> None:
        # delivery_1000 has snapshots on 2026-08-20 (count=140) and 2026-08-28 (count=70)
        rows_early = self.toolbox.get_outcome_reports(["delivery_1000"], "2026-08-25")
        snaps_early = resolve_latest_outcome_snapshots(rows_early, "2026-08-25")
        key = ("delivery_1000", "verified_first_sandbox_campaign_published")
        self.assertEqual(snaps_early[key]["count"], 140)
        self.assertEqual(snaps_early[key]["reported_on"], "2026-08-20")

        rows_late = self.toolbox.get_outcome_reports(["delivery_1000"], "2026-08-28")
        snaps_late = resolve_latest_outcome_snapshots(rows_late, "2026-08-28")
        self.assertEqual(snaps_late[key]["count"], 70)
        self.assertEqual(snaps_late[key]["reported_on"], "2026-08-28")
        self.assertIsNotNone(snaps_late[key]["measurement_definition"])

    def test_pending_outcome_vs_settled_outcome(self) -> None:
        # delivery_1003 has pending snapshot on 2026-12-13 (settles_on=2026-12-15) and final 22 on 2026-12-16
        rows_pending = self.toolbox.get_outcome_reports(["delivery_1003"], "2026-12-14")
        snaps_pending = resolve_latest_outcome_snapshots(rows_pending, "2026-12-14")
        key = ("delivery_1003", "fulfilled_featured_multipack_order")
        self.assertIsNone(snaps_pending[key]["count"])
        self.assertEqual(snaps_pending[key]["status"], MeasurementStatus.PENDING.value)

        # If settles_on <= as_of and count is still NULL, it is unresolved (not zero!)
        snaps_unresolved = resolve_latest_outcome_snapshots(rows_pending, "2026-12-15")
        self.assertIsNone(snaps_unresolved[key]["count"])
        self.assertEqual(snaps_unresolved[key]["status"], MeasurementStatus.UNRESOLVED.value)

    def test_pending_secondary_vs_measured_zero(self) -> None:
        # delivery_04: 2026-06-05 has numerator=None, settles_on=2026-06-08; 2026-06-08 has numerator=0, denom=28
        rows_june5 = self.toolbox.get_secondary_reports(["delivery_04"], "2026-06-05")
        snaps_june5 = resolve_latest_secondary_snapshots(rows_june5, "2026-06-05")
        key = ("delivery_04", "seven_day_uninstall_rate")
        self.assertIsNone(snaps_june5[key]["numerator"])
        self.assertEqual(snaps_june5[key]["status"], MeasurementStatus.PENDING.value)

        rows_june8 = self.toolbox.get_secondary_reports(["delivery_04"], "2026-06-08")
        snaps_june8 = resolve_latest_secondary_snapshots(rows_june8, "2026-06-08")
        self.assertEqual(snaps_june8[key]["numerator"], 0)
        self.assertEqual(snaps_june8[key]["status"], MeasurementStatus.CONFIRMED.value)

    def test_ad_limits_effective_on_cutoff(self) -> None:
        synthetic_limits = [
            {
                "limit_id": "lim_1",
                "scope_id": "s1",
                "ad_id": "a1",
                "max_spend_usd": 100.0,
                "remaining_capacity": None,
                "effective_on": "2026-05-01",
                "reported_on": "2026-05-01",
            },
            {
                "limit_id": "lim_2",
                "scope_id": "s1",
                "ad_id": "a1",
                "max_spend_usd": 50.0,
                "remaining_capacity": 0,
                "effective_on": "2026-05-10",
                "reported_on": "2026-05-05",
            },
        ]
        # On 2026-05-06, lim_2 is reported but not yet effective!
        res_before = resolve_latest_ad_limits(synthetic_limits, "2026-05-06")
        self.assertEqual(res_before[("s1", "a1")]["limit_id"], "lim_1")
        # On 2026-05-10, lim_2 becomes effective
        res_after = resolve_latest_ad_limits(synthetic_limits, "2026-05-10")
        self.assertEqual(res_after[("s1", "a1")]["limit_id"], "lim_2")

    def test_isolated_sqlite_fixture_zero_denom_and_future_cutoff(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            conn = sqlite3.connect(tmp_path / "secondary_reports.sqlite")
            conn.execute("""
                CREATE TABLE secondary_reports (
                    report_id TEXT PRIMARY KEY, delivery_id TEXT, metric TEXT,
                    numerator INTEGER, denominator INTEGER, window_days INTEGER,
                    reported_on TEXT, settles_on TEXT
                )
            """)
            conn.execute(
                "INSERT INTO secondary_reports VALUES ('sr_1','d1','m1',0,0,7,'2026-05-01',NULL)"
            )
            conn.execute(
                "INSERT INTO secondary_reports VALUES ('sr_2','d1','m1',1,10,7,'2026-05-10',NULL)"
            )
            conn.commit()
            conn.close()

            db = DatabaseManager(dataset_dir=tmp_path)
            tb = DataToolbox(db_manager=db)
            try:
                rows = tb.get_secondary_reports(["d1"], "2026-05-05")
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0]["report_id"], "sr_1")
                snaps = resolve_latest_secondary_snapshots(rows, "2026-05-05")
                self.assertEqual(snaps[("d1", "m1")]["status"], MeasurementStatus.UNDEFINED.value)
            finally:
                db.close_all()


if __name__ == "__main__":
    unittest.main()
