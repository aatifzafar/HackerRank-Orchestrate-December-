"""Parameterized SQL query builders for the 8 challenge SQLite databases."""

from __future__ import annotations

from typing import Sequence


def placeholders(items: Sequence[str]) -> str:
    """Build a parameterized SQL IN-clause placeholder string."""
    return ",".join("?" for _ in items)


SQL_ADS_BY_CAMPAIGN = """
SELECT ad_id, campaign_id, ad_copy, cta, media_path, ad_source, brand
FROM ads
WHERE campaign_id = ? AND ad_source = 'campaign'
ORDER BY ad_id
"""

SQL_PEER_ADS_BY_CAMPAIGN = """
SELECT ad_id, campaign_id, ad_copy, cta, media_path, ad_source, brand
FROM ads
WHERE campaign_id = ? AND ad_source = 'peer'
ORDER BY ad_id
"""

SQL_PEER_ADS = """
SELECT ad_id, campaign_id, ad_copy, cta, media_path, ad_source, brand
FROM ads
WHERE ad_source = 'peer'
ORDER BY ad_id
"""

SQL_SCOPES_BY_CASE = """
SELECT scope_id, case_id, country, region, audience, platform, channel,
       device, os, language, age_band, eligible, max_spend_usd
FROM case_scopes
WHERE case_id = ?
ORDER BY scope_id
"""

SQL_ELIGIBLE_SCOPES_BY_CASE = """
SELECT scope_id, case_id, country, region, audience, platform, channel,
       device, os, language, age_band, eligible, max_spend_usd
FROM case_scopes
WHERE case_id = ? AND eligible = 1
ORDER BY scope_id
"""


def sql_deliveries_by_scopes_and_cutoff(scope_count: int) -> str:
    ph = ",".join("?" for _ in range(scope_count))
    return f"""
    SELECT delivery_id, scope_id, delivery_date, impressions, clicks,
           interactions, video_starts, spend_usd, ad_id
    FROM delivery_report
    WHERE scope_id IN ({ph}) AND delivery_date <= ?
    ORDER BY delivery_date, delivery_id
    """


def sql_outcome_reports_by_deliveries(delivery_count: int) -> str:
    ph = ",".join("?" for _ in range(delivery_count))
    return f"""
    SELECT report_id, delivery_id, event, stage, count, reported_on,
           settles_on, measurement_definition
    FROM outcome_reports
    WHERE delivery_id IN ({ph}) AND reported_on <= ?
    ORDER BY delivery_id, event, reported_on, report_id
    """


def sql_secondary_reports_by_deliveries(delivery_count: int) -> str:
    ph = ",".join("?" for _ in range(delivery_count))
    return f"""
    SELECT report_id, delivery_id, metric, numerator, denominator,
           window_days, reported_on, settles_on
    FROM secondary_reports
    WHERE delivery_id IN ({ph}) AND reported_on <= ?
    ORDER BY delivery_id, metric, reported_on, report_id
    """


def sql_ad_limits_by_scopes(scope_count: int) -> str:
    ph = ",".join("?" for _ in range(scope_count))
    return f"""
    SELECT limit_id, scope_id, ad_id, max_spend_usd, remaining_capacity,
           effective_on, reported_on, reason
    FROM ad_limits
    WHERE scope_id IN ({ph})
    ORDER BY scope_id, ad_id, effective_on, reported_on, limit_id
    """


def sql_ab_tests_by_deliveries(delivery_count: int) -> str:
    ph = ",".join("?" for _ in range(delivery_count))
    return f"""
    SELECT comparison_id, arm_id, delivery_id, assignment_method,
           changed_element, held_fixed, reported_on
    FROM ab_tests
    WHERE delivery_id IN ({ph}) AND reported_on <= ?
    ORDER BY comparison_id, arm_id, delivery_id
    """


def sql_ab_tests_by_comparison_ids(comp_count: int) -> str:
    ph = ",".join("?" for _ in range(comp_count))
    return f"""
    SELECT comparison_id, arm_id, delivery_id, assignment_method,
           changed_element, held_fixed, reported_on
    FROM ab_tests
    WHERE comparison_id IN ({ph}) AND reported_on <= ?
    ORDER BY comparison_id, arm_id, delivery_id
    """


def sql_video_segments_by_deliveries(delivery_count: int) -> str:
    ph = ",".join("?" for _ in range(delivery_count))
    return f"""
    SELECT segment_report_id, delivery_id, segment_start_ms, segment_end_ms,
           playbacks_at_start, playbacks_at_end, cta_clicks, reported_on
    FROM video_segment_metrics
    WHERE delivery_id IN ({ph}) AND reported_on <= ?
    ORDER BY delivery_id, segment_start_ms, segment_end_ms, segment_report_id
    """
