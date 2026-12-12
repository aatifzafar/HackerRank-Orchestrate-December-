"""Reusable data retrieval tools returning structured dicts/lists for the agent."""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Any, Sequence

from . import queries
from .connection import DatabaseManager


def _to_float_or_none(val: str | None) -> float | None:
    if val is None or val == "":
        return None
    return float(val)


def _parse_campaign_brief_markdown(path: Path) -> dict[str, Any]:
    """Parse a campaign brief Markdown file into structured sections."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    title = ""
    campaign_id = ""
    sections: dict[str, list[str]] = {}
    current_section = "overview"

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("# ") and not title:
            title = stripped[2:].strip()
            continue
        m_cid = re.search(r"\*\*Campaign ID\*\*\s*`([^`]+)`", stripped)
        if m_cid:
            campaign_id = m_cid.group(1).strip()
            continue
        if stripped.startswith("## "):
            current_section = stripped[3:].strip().lower().replace(" ", "_")
            sections.setdefault(current_section, [])
            continue
        if stripped:
            sections.setdefault(current_section, []).append(stripped)

    return {
        "campaign_id": campaign_id,
        "title": title,
        "file_name": path.name,
        "sections": {k: "\n".join(v) for k, v in sections.items()},
        "raw_markdown": text,
    }


class DataToolbox:
    """Cached, read-only data retrieval toolbox backed by DatabaseManager."""

    def __init__(
        self,
        db_manager: DatabaseManager | None = None,
        dataset_dir: Path | str | None = None,
        requests_csv: str = "marketing_requests.csv",
    ) -> None:
        self.db = db_manager if db_manager is not None else DatabaseManager(dataset_dir=dataset_dir)
        self.dataset_dir = self.db.dataset_dir
        self._requests_cache: dict[str, dict[str, dict[str, Any]]] = {}
        self._briefs_cache: dict[str, dict[str, Any]] | None = None
        self._default_requests_csv = requests_csv

    def _load_requests_csv(self, csv_name: str) -> dict[str, dict[str, Any]]:
        if csv_name in self._requests_cache:
            return self._requests_cache[csv_name]

        csv_path = self.dataset_dir / csv_name
        if not csv_path.exists():
            raise FileNotFoundError(f"Requests CSV not found: {csv_path}")

        records: dict[str, dict[str, Any]] = {}
        with csv_path.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                cid = row["case_id"]
                records[cid] = {
                    "case_id": cid,
                    "campaign_id": row["campaign_id"],
                    "question": row["question"],
                    "as_of": row["as_of"],
                    "decision_deadline": row["decision_deadline"],
                    "budget_usd": float(row["budget_usd"]),
                    "objective": row["objective"],
                    "success_event": row["success_event"],
                    "outcome_value_usd": _to_float_or_none(row.get("outcome_value_usd")),
                    "incentive_cost_usd": _to_float_or_none(row.get("incentive_cost_usd")),
                    "secondary_metric": row["secondary_metric"],
                    "secondary_operator": row["secondary_operator"],
                    "secondary_limit_pct": float(row["secondary_limit_pct"]),
                }
        self._requests_cache[csv_name] = records
        return records

    def _load_all_briefs(self) -> dict[str, dict[str, Any]]:
        if self._briefs_cache is not None:
            return self._briefs_cache

        briefs_dir = self.dataset_dir / "campaign_briefs"
        briefs: dict[str, dict[str, Any]] = {}
        if briefs_dir.exists():
            for md_path in sorted(briefs_dir.glob("*.md")):
                parsed = _parse_campaign_brief_markdown(md_path)
                if parsed["campaign_id"]:
                    briefs[parsed["campaign_id"]] = parsed
        self._briefs_cache = briefs
        return briefs

    # A. get_marketing_request
    def get_marketing_request(
        self, case_id: str, csv_name: str | None = None
    ) -> dict[str, Any]:
        """Retrieve a marketing request by case_id."""
        target_csv = csv_name or self._default_requests_csv
        records = self._load_requests_csv(target_csv)
        if case_id in records:
            return dict(records[case_id])
        # Fallback: if not in default CSV, check sample_marketing_requests.csv when csv_name not forced
        if csv_name is None and target_csv != "sample_marketing_requests.csv":
            sample_path = self.dataset_dir / "sample_marketing_requests.csv"
            if sample_path.exists():
                sample_records = self._load_requests_csv("sample_marketing_requests.csv")
                if case_id in sample_records:
                    return dict(sample_records[case_id])
        raise KeyError(f"Marketing request {case_id!r} not found in {target_csv}")

    def list_marketing_requests(self, csv_name: str | None = None) -> list[dict[str, Any]]:
        """Return all marketing requests from the specified CSV in file order."""
        target_csv = csv_name or self._default_requests_csv
        return [dict(r) for r in self._load_requests_csv(target_csv).values()]

    # B. get_campaign_brief
    def get_campaign_brief(self, campaign_id: str) -> dict[str, Any]:
        """Retrieve and parse the Markdown brief for campaign_id."""
        briefs = self._load_all_briefs()
        if campaign_id not in briefs:
            raise KeyError(f"Campaign brief not found for {campaign_id!r}")
        return dict(briefs[campaign_id])

    # C. get_campaign_ads
    def get_campaign_ads(self, campaign_id: str, include_peers: bool = False) -> list[dict[str, Any]]:
        """Retrieve campaign ads (and optionally peer ads for that campaign) with metadata."""
        rows = self.db.query("ads", queries.SQL_ADS_BY_CAMPAIGN, (campaign_id,))
        if include_peers:
            peer_rows = self.db.query("ads", queries.SQL_PEER_ADS_BY_CAMPAIGN, (campaign_id,))
            seen = {r["ad_id"] for r in rows}
            for pr in peer_rows:
                if pr["ad_id"] not in seen:
                    rows.append(pr)
        return rows

    # D. get_eligible_scopes
    def get_eligible_scopes(self, case_id: str) -> list[dict[str, Any]]:
        """Retrieve explicitly eligible scopes (eligible == 1 and case_id IS NOT NULL)."""
        if not case_id:
            return []
        return self.db.query("case_scopes", queries.SQL_ELIGIBLE_SCOPES_BY_CASE, (case_id,))

    def get_all_case_scopes(self, case_id: str) -> list[dict[str, Any]]:
        """Retrieve all scopes (eligible and ineligible) tied to case_id for auditing."""
        if not case_id:
            return []
        return self.db.query("case_scopes", queries.SQL_SCOPES_BY_CASE, (case_id,))

    # E. get_delivery_performance
    def get_delivery_performance(
        self, case_id: str, as_of: str, include_ineligible_scopes: bool = False
    ) -> list[dict[str, Any]]:
        """Retrieve delivery records for case_id scopes on or before as_of."""
        scopes = self.get_all_case_scopes(case_id) if include_ineligible_scopes else self.get_eligible_scopes(case_id)
        scope_ids = [s["scope_id"] for s in scopes]
        if not scope_ids:
            return []
        sql = queries.sql_deliveries_by_scopes_and_cutoff(len(scope_ids))
        return self.db.query("delivery_report", sql, (*scope_ids, as_of))

    # F. get_outcome_reports
    def get_outcome_reports(self, delivery_ids: Sequence[str], as_of: str) -> list[dict[str, Any]]:
        """Retrieve outcome and funnel reports for delivery_ids with reported_on <= as_of."""
        ids = list(dict.fromkeys(delivery_ids))
        if not ids:
            return []
        sql = queries.sql_outcome_reports_by_deliveries(len(ids))
        return self.db.query("outcome_reports", sql, (*ids, as_of))

    # G. get_secondary_reports
    def get_secondary_reports(self, delivery_ids: Sequence[str], as_of: str) -> list[dict[str, Any]]:
        """Retrieve secondary metric reports for delivery_ids with reported_on <= as_of."""
        ids = list(dict.fromkeys(delivery_ids))
        if not ids:
            return []
        sql = queries.sql_secondary_reports_by_deliveries(len(ids))
        return self.db.query("secondary_reports", sql, (*ids, as_of))

    # H. get_ad_limits
    def get_ad_limits(self, case_id: str, as_of: str | None = None) -> list[dict[str, Any]]:
        """Retrieve ad limits for all scopes of case_id (optionally filtered by as_of)."""
        scopes = self.get_all_case_scopes(case_id)
        scope_ids = [s["scope_id"] for s in scopes]
        if not scope_ids:
            return []
        sql = queries.sql_ad_limits_by_scopes(len(scope_ids))
        rows = self.db.query("ad_limits", sql, scope_ids)
        if as_of is not None:
            rows = [r for r in rows if r["reported_on"] <= as_of and r["effective_on"] <= as_of]
        return rows

    # I. get_ab_test_results
    def get_ab_test_results(self, delivery_ids: Sequence[str], as_of: str) -> list[dict[str, Any]]:
        """Retrieve completed A/B test rows touching delivery_ids (and all sibling arms) by as_of."""
        ids = list(dict.fromkeys(delivery_ids))
        if not ids:
            return []
        sql = queries.sql_ab_tests_by_deliveries(len(ids))
        initial = self.db.query("ab_tests", sql, (*ids, as_of))
        comp_ids = list(dict.fromkeys(r["comparison_id"] for r in initial))
        if not comp_ids:
            return []
        sql_all = queries.sql_ab_tests_by_comparison_ids(len(comp_ids))
        return self.db.query("ab_tests", sql_all, (*comp_ids, as_of))

    # J. get_video_segment_metrics
    def get_video_segment_metrics(self, delivery_ids: Sequence[str], as_of: str) -> list[dict[str, Any]]:
        """Retrieve video segment metrics for delivery_ids with reported_on <= as_of."""
        ids = list(dict.fromkeys(delivery_ids))
        if not ids:
            return []
        sql = queries.sql_video_segments_by_deliveries(len(ids))
        return self.db.query("video_segment_metrics", sql, (*ids, as_of))


# Module-level convenience functions backed by a default shared DataToolbox
_default_toolbox: DataToolbox | None = None


def _get_default_toolbox() -> DataToolbox:
    global _default_toolbox
    if _default_toolbox is None:
        _default_toolbox = DataToolbox()
    return _default_toolbox


def get_marketing_request(case_id: str, csv_name: str | None = None) -> dict[str, Any]:
    return _get_default_toolbox().get_marketing_request(case_id, csv_name=csv_name)


def get_campaign_brief(campaign_id: str) -> dict[str, Any]:
    return _get_default_toolbox().get_campaign_brief(campaign_id)


def get_campaign_ads(campaign_id: str, include_peers: bool = False) -> list[dict[str, Any]]:
    return _get_default_toolbox().get_campaign_ads(campaign_id, include_peers=include_peers)


def get_eligible_scopes(case_id: str) -> list[dict[str, Any]]:
    return _get_default_toolbox().get_eligible_scopes(case_id)


def get_delivery_performance(
    case_id: str, as_of: str, include_ineligible_scopes: bool = False
) -> list[dict[str, Any]]:
    return _get_default_toolbox().get_delivery_performance(
        case_id, as_of, include_ineligible_scopes=include_ineligible_scopes
    )


def get_outcome_reports(delivery_ids: Sequence[str], as_of: str) -> list[dict[str, Any]]:
    return _get_default_toolbox().get_outcome_reports(delivery_ids, as_of)


def get_secondary_reports(delivery_ids: Sequence[str], as_of: str) -> list[dict[str, Any]]:
    return _get_default_toolbox().get_secondary_reports(delivery_ids, as_of)


def get_ad_limits(case_id: str, as_of: str | None = None) -> list[dict[str, Any]]:
    return _get_default_toolbox().get_ad_limits(case_id, as_of=as_of)


def get_ab_test_results(delivery_ids: Sequence[str], as_of: str) -> list[dict[str, Any]]:
    return _get_default_toolbox().get_ab_test_results(delivery_ids, as_of)


def get_video_segment_metrics(delivery_ids: Sequence[str], as_of: str) -> list[dict[str, Any]]:
    return _get_default_toolbox().get_video_segment_metrics(delivery_ids, as_of)
