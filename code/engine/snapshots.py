"""Temporal cutoff and latest-snapshot resolution for reporting tables."""

from __future__ import annotations

from enum import Enum
from typing import Any, Sequence


class MeasurementStatus(str, Enum):
    CONFIRMED = "confirmed"
    PENDING = "pending"
    UNRESOLVED = "unresolved"
    MISSING = "missing"
    UNDEFINED = "undefined"
    NOT_APPLICABLE = "not_applicable"


def _classify_pending_or_unresolved(settles_on: str | None, as_of: str) -> MeasurementStatus:
    """Distinguish expected future settlement from passed-settlement unresolved states."""
    if settles_on and settles_on > as_of:
        return MeasurementStatus.PENDING
    return MeasurementStatus.UNRESOLVED


def resolve_latest_outcome_snapshots(
    rows: Sequence[dict[str, Any]],
    as_of: str,
) -> dict[tuple[str, str], dict[str, Any]]:
    """Select the latest valid outcome/funnel snapshot per (delivery_id, event) <= as_of.

    Deterministic tie-breaking: (reported_on, report_id).
    Preserves measured zero (`count == 0` -> confirmed) separately from NULL (`pending`/`unresolved`).
    """
    latest: dict[tuple[str, str], dict[str, Any]] = {}
    for row in rows:
        reported_on = row.get("reported_on")
        if not reported_on or reported_on > as_of:
            continue
        key = (row["delivery_id"], row["event"])
        prev = latest.get(key)
        if prev is None or (reported_on, row["report_id"]) > (prev["reported_on"], prev["report_id"]):
            latest[key] = dict(row)

    resolved: dict[tuple[str, str], dict[str, Any]] = {}
    for key, row in latest.items():
        count = row.get("count")
        settles_on = row.get("settles_on")
        if count is not None:
            status = MeasurementStatus.CONFIRMED.value
        else:
            status = _classify_pending_or_unresolved(settles_on, as_of).value
        row["status"] = status
        resolved[key] = row
    return resolved


def resolve_latest_secondary_snapshots(
    rows: Sequence[dict[str, Any]],
    as_of: str,
) -> dict[tuple[str, str], dict[str, Any]]:
    """Select the latest valid secondary report per (delivery_id, metric) <= as_of.

    Deterministic tie-breaking: (reported_on, report_id).
    """
    latest: dict[tuple[str, str], dict[str, Any]] = {}
    for row in rows:
        reported_on = row.get("reported_on")
        if not reported_on or reported_on > as_of:
            continue
        key = (row["delivery_id"], row["metric"])
        prev = latest.get(key)
        if prev is None or (reported_on, row["report_id"]) > (prev["reported_on"], prev["report_id"]):
            latest[key] = dict(row)

    resolved: dict[tuple[str, str], dict[str, Any]] = {}
    for key, row in latest.items():
        numerator = row.get("numerator")
        denominator = row.get("denominator")
        settles_on = row.get("settles_on")
        if numerator is not None and denominator is not None:
            if denominator == 0:
                status = MeasurementStatus.UNDEFINED.value
            else:
                status = MeasurementStatus.CONFIRMED.value
        else:
            status = _classify_pending_or_unresolved(settles_on, as_of).value
        row["status"] = status
        resolved[key] = row
    return resolved


def resolve_latest_ad_limits(
    rows: Sequence[dict[str, Any]],
    as_of: str,
) -> dict[tuple[str, str], dict[str, Any]]:
    """Select the latest active ad limit per (scope_id, ad_id) with effective_on <= as_of and reported_on <= as_of.

    Deterministic tie-breaking: (effective_on, reported_on, limit_id).
    """
    latest: dict[tuple[str, str], dict[str, Any]] = {}
    for row in rows:
        effective_on = row.get("effective_on")
        reported_on = row.get("reported_on")
        if not effective_on or not reported_on:
            continue
        if effective_on > as_of or reported_on > as_of:
            continue
        key = (row["scope_id"], row["ad_id"])
        prev = latest.get(key)
        cur_sort = (effective_on, reported_on, row["limit_id"])
        if prev is None or cur_sort > (prev["effective_on"], prev["reported_on"], prev["limit_id"]):
            latest[key] = dict(row)
    return latest
