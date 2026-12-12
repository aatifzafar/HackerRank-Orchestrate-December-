"""Tests for primary metrics, secondary metrics, spending capacity, and evidence integrity."""

from __future__ import annotations

import unittest

from db.tools import DataToolbox
from engine.metrics import (
    calculate_primary_metric,
    calculate_secondary_metric,
    calculate_spending_capacity,
    evaluate_case_evidence,
)
from engine.snapshots import MeasurementStatus


class TestMetricsAndCapacity(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.toolbox = DataToolbox()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.toolbox.db.close_all()

    def test_primary_cost_per_outcome_and_zero_outcomes(self) -> None:
        cpo = calculate_primary_metric(
            objective="cost_per_outcome",
            spend_usd=72.0,
            qualifying_outcomes=12,
            outcome_status=MeasurementStatus.CONFIRMED.value,
        )
        self.assertEqual(cpo["value"], 6.0)
        self.assertEqual(cpo["status"], MeasurementStatus.CONFIRMED.value)

        zero_cpo = calculate_primary_metric(
            objective="cost_per_outcome",
            spend_usd=72.0,
            qualifying_outcomes=0,
            outcome_status=MeasurementStatus.CONFIRMED.value,
        )
        self.assertIsNone(zero_cpo["value"])
        self.assertEqual(zero_cpo["status"], MeasurementStatus.UNDEFINED.value)

    def test_primary_net_value_and_max_outcomes(self) -> None:
        # Matches case_12: 19 * 26 - 58 = 436
        nv = calculate_primary_metric(
            objective="net_value",
            spend_usd=58.0,
            qualifying_outcomes=19,
            outcome_status=MeasurementStatus.CONFIRMED.value,
            outcome_value_usd=26.0,
            incentive_cost_usd=None,
        )
        self.assertEqual(nv["value"], 436.0)

        nv_inc = calculate_primary_metric(
            objective="net_value",
            spend_usd=50.0,
            qualifying_outcomes=10,
            outcome_status=MeasurementStatus.CONFIRMED.value,
            outcome_value_usd=20.0,
            incentive_cost_usd=2.0,
        )
        self.assertEqual(nv_inc["value"], 130.0)

        mco = calculate_primary_metric(
            objective="max_confirmed_outcomes",
            spend_usd=64.0,
            qualifying_outcomes=17,
            outcome_status=MeasurementStatus.CONFIRMED.value,
        )
        self.assertEqual(mco["value"], 17)
        self.assertEqual(mco["unit"], "count")

    def test_secondary_operators_and_zero_denominator_and_pending(self) -> None:
        le_pass = calculate_secondary_metric(
            metric_name="uninstall_rate",
            numerator=1,
            denominator=25,
            operator="<=",
            limit_pct=10.0,
            reported_on="2026-06-03",
            status=MeasurementStatus.CONFIRMED.value,
        )
        self.assertEqual(le_pass["value"], 4.0)
        self.assertTrue(le_pass["meets_limit"])

        ge_fail = calculate_secondary_metric(
            metric_name="delivery_success_rate",
            numerator=80,
            denominator=100,
            operator=">=",
            limit_pct=90.0,
            reported_on="2026-06-03",
            status=MeasurementStatus.CONFIRMED.value,
        )
        self.assertEqual(ge_fail["value"], 80.0)
        self.assertFalse(ge_fail["meets_limit"])

        zero_denom = calculate_secondary_metric(
            metric_name="rate",
            numerator=0,
            denominator=0,
            operator="<=",
            limit_pct=5.0,
            reported_on="2026-06-03",
            status=MeasurementStatus.CONFIRMED.value,
        )
        self.assertIsNone(zero_denom["value"])
        self.assertIsNone(zero_denom["meets_limit"])
        self.assertEqual(zero_denom["status"], MeasurementStatus.UNDEFINED.value)

        pending = calculate_secondary_metric(
            metric_name="rate",
            numerator=None,
            denominator=28,
            operator="<=",
            limit_pct=10.0,
            reported_on="2026-06-05",
            status=MeasurementStatus.PENDING.value,
            settles_on="2026-06-08",
        )
        self.assertIsNone(pending["value"])
        self.assertIsNone(pending["meets_limit"])
        self.assertEqual(pending["status"], MeasurementStatus.PENDING.value)

    def test_spending_capacity_limits_and_missing_and_zero(self) -> None:
        eligible_scope = {"scope_id": "s1", "case_id": "c1", "eligible": 1, "max_spend_usd": 110.0}
        cap_missing = calculate_spending_capacity(
            request_budget_usd=180.0,
            scope=eligible_scope,
            ad_limit=None,
        )
        self.assertEqual(cap_missing["max_permitted_spend_usd"], 110.0)
        self.assertEqual(cap_missing["limit_status"], "partial_limits_known")
        self.assertIn("ad_limit_record", cap_missing["missing_limits"])

        cap_zero = calculate_spending_capacity(
            request_budget_usd=180.0,
            scope=eligible_scope,
            ad_limit={"ad_id": "a1", "max_spend_usd": 0.0, "remaining_capacity": None},
        )
        self.assertEqual(cap_zero["max_permitted_spend_usd"], 0.0)
        self.assertEqual(cap_zero["limit_status"], "unavailable_zero_capacity")

    def test_end_to_end_case_01_evidence_integrity(self) -> None:
        res = evaluate_case_evidence(self.toolbox, "case_01", csv_name="sample_marketing_requests.csv")
        self.assertEqual(res["pending_secondary_count"], 1)
        self.assertEqual(len(res["eligible_scopes"]), 2)
        self.assertGreater(len(res["evidence_refs"]), 0)
        for ref in res["evidence_refs"]:
            self.assertTrue(ref["record_id"])
            self.assertTrue(ref["source_db"])


if __name__ == "__main__":
    unittest.main()
