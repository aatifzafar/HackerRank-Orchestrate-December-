"""Deterministic primary, secondary, and spending-capacity calculations."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Sequence

from db.tools import DataToolbox
from .evidence import EvidenceCollector
from .snapshots import (
    MeasurementStatus,
    resolve_latest_ad_limits,
    resolve_latest_outcome_snapshots,
    resolve_latest_secondary_snapshots,
)


def _round_num(val: Decimal, places: int = 4) -> float:
    q = Decimal(10) ** -places
    return float(val.quantize(q, rounding=ROUND_HALF_UP))


def calculate_primary_metric(
    *,
    objective: str,
    spend_usd: float,
    qualifying_outcomes: int | None,
    outcome_status: str,
    outcome_value_usd: float | None = None,
    incentive_cost_usd: float | None = None,
    reporting_window: str | None = None,
    measurement_definition: str | None = None,
    evidence_refs: Sequence[dict[str, Any]] = (),
) -> dict[str, Any]:
    """Calculate the primary objective metric deterministically.

    Supports `cost_per_outcome`, `net_value`, and `max_confirmed_outcomes`.
    """
    spend_dec = Decimal(str(spend_usd))
    value: float | int | None = None
    status = outcome_status
    unit = "USD"

    if objective == "cost_per_outcome":
        unit = "USD"
        if outcome_status == MeasurementStatus.CONFIRMED.value and qualifying_outcomes is not None:
            if qualifying_outcomes == 0:
                value = None
                status = MeasurementStatus.UNDEFINED.value
            else:
                value = _round_num(spend_dec / Decimal(qualifying_outcomes), 4)
    elif objective == "net_value":
        unit = "USD"
        if outcome_status == MeasurementStatus.CONFIRMED.value and qualifying_outcomes is not None:
            if outcome_value_usd is None:
                value = None
                status = MeasurementStatus.UNDEFINED.value
            else:
                val_dec = Decimal(str(outcome_value_usd))
                inc_dec = Decimal(str(incentive_cost_usd)) if incentive_cost_usd is not None else Decimal("0")
                net_dec = Decimal(qualifying_outcomes) * (val_dec - inc_dec) - spend_dec
                value = _round_num(net_dec, 4)
    elif objective == "max_confirmed_outcomes":
        unit = "count"
        if outcome_status == MeasurementStatus.CONFIRMED.value and qualifying_outcomes is not None:
            value = int(qualifying_outcomes)
    else:
        raise ValueError(f"Unsupported primary objective: {objective!r}")

    return {
        "name": objective,
        "value": value,
        "unit": unit,
        "status": status,
        "supporting_spend_usd": float(spend_dec),
        "supporting_qualifying_outcomes": qualifying_outcomes,
        "reporting_window": reporting_window,
        "measurement_definition": measurement_definition,
        "evidence_refs": list(evidence_refs),
    }


def calculate_secondary_metric(
    *,
    metric_name: str,
    numerator: int | None,
    denominator: int | None,
    operator: str,
    limit_pct: float,
    reported_on: str | None,
    status: str,
    settles_on: str | None = None,
) -> dict[str, Any]:
    """Generic secondary guardrail metric calculator supporting `<=` and `>=`."""
    pct_value: float | None = None
    meets_limit: bool | None = None
    final_status = status

    if status == MeasurementStatus.CONFIRMED.value and numerator is not None and denominator is not None:
        if denominator == 0:
            final_status = MeasurementStatus.UNDEFINED.value
        else:
            pct_dec = (Decimal(numerator) * Decimal("100")) / Decimal(denominator)
            pct_value = _round_num(pct_dec, 4)
            limit_dec = Decimal(str(limit_pct))
            if operator == "<=":
                meets_limit = pct_dec <= limit_dec
            elif operator == ">=":
                meets_limit = pct_dec >= limit_dec
            else:
                raise ValueError(f"Unsupported secondary operator: {operator!r}")
    elif status == MeasurementStatus.MISSING.value:
        meets_limit = None
    elif numerator is None or denominator is None:
        if final_status == MeasurementStatus.CONFIRMED.value:
            final_status = MeasurementStatus.MISSING.value

    return {
        "name": metric_name,
        "numerator": numerator,
        "denominator": denominator,
        "value": pct_value,
        "unit": "percent",
        "operator": operator,
        "limit": limit_pct,
        "meets_limit": meets_limit,
        "reported_on": reported_on,
        "settles_on": settles_on,
        "status": final_status,
    }


def calculate_spending_capacity(
    *,
    request_budget_usd: float,
    scope: dict[str, Any],
    ad_limit: dict[str, Any] | None,
) -> dict[str, Any]:
    """Compute maximum permitted spending capacity for an ad/scope pair without allocating.

    Preserves missing-limit status rather than silently treating missing limits as unlimited.
    """
    eligible = bool(scope.get("eligible") == 1 and scope.get("case_id") is not None)
    scope_cap = scope.get("max_spend_usd")
    ad_cap = ad_limit.get("max_spend_usd") if ad_limit else None
    remaining_cap = ad_limit.get("remaining_capacity") if ad_limit else None

    if not eligible:
        return {
            "scope_id": scope["scope_id"],
            "ad_id": ad_limit["ad_id"] if ad_limit else None,
            "eligible": False,
            "max_permitted_spend_usd": 0.0,
            "remaining_capacity_units": 0 if remaining_cap == 0 else remaining_cap,
            "limit_status": "ineligible_scope",
            "missing_limits": [],
            "limiting_factor": "ineligible_scope",
        }

    candidates: list[tuple[str, float]] = [("request_budget_usd", float(request_budget_usd))]
    missing_limits: list[str] = []

    if scope_cap is not None:
        candidates.append(("scope_max_spend_usd", float(scope_cap)))
    else:
        missing_limits.append("scope_max_spend_usd")

    if ad_limit is None:
        missing_limits.append("ad_limit_record")
    else:
        if ad_cap is not None:
            candidates.append(("ad_limit_max_spend_usd", float(ad_cap)))
        else:
            missing_limits.append("ad_limit_max_spend_usd")

    if remaining_cap == 0:
        candidates.append(("ad_remaining_capacity_zero", 0.0))

    limiting_factor, max_permitted = min(candidates, key=lambda x: x[1])
    if max_permitted <= 0.0:
        limit_status = "unavailable_zero_capacity"
        max_permitted = 0.0
    elif missing_limits:
        limit_status = "partial_limits_known"
    else:
        limit_status = "bounded"

    return {
        "scope_id": scope["scope_id"],
        "ad_id": ad_limit["ad_id"] if ad_limit else None,
        "eligible": True,
        "max_permitted_spend_usd": max_permitted,
        "remaining_capacity_units": remaining_cap,
        "limit_status": limit_status,
        "missing_limits": missing_limits,
        "limiting_factor": limiting_factor,
    }


def evaluate_case_evidence(
    toolbox: DataToolbox,
    case_id: str,
    csv_name: str | None = None,
) -> dict[str, Any]:
    """Retrieve and deterministically evaluate all evidence for a single case_id as of `as_of`."""
    request = toolbox.get_marketing_request(case_id, csv_name=csv_name)
    as_of = request["as_of"]
    campaign_id = request["campaign_id"]

    brief = toolbox.get_campaign_brief(campaign_id)
    ads = toolbox.get_campaign_ads(campaign_id, include_peers=False)
    eligible_scopes = toolbox.get_eligible_scopes(case_id)
    all_scopes = toolbox.get_all_case_scopes(case_id)
    deliveries = toolbox.get_delivery_performance(case_id, as_of, include_ineligible_scopes=False)
    delivery_ids = [d["delivery_id"] for d in deliveries]

    raw_outcomes = toolbox.get_outcome_reports(delivery_ids, as_of)
    raw_secondary = toolbox.get_secondary_reports(delivery_ids, as_of)
    raw_limits = toolbox.get_ad_limits(case_id, as_of=as_of)
    ab_tests = toolbox.get_ab_test_results(delivery_ids, as_of)
    video_segments = toolbox.get_video_segment_metrics(delivery_ids, as_of)

    outcome_snaps = resolve_latest_outcome_snapshots(raw_outcomes, as_of)
    secondary_snaps = resolve_latest_secondary_snapshots(raw_secondary, as_of)
    limit_snaps = resolve_latest_ad_limits(raw_limits, as_of)

    collector = EvidenceCollector()
    collector.add(
        source_db="csv",
        table=csv_name or toolbox._default_requests_csv,
        record_id=case_id,
        reported_on=as_of,
        measurement_or_event=request["objective"],
        detail=f"Budget ${request['budget_usd']}, secondary {request['secondary_metric']} {request['secondary_operator']} {request['secondary_limit_pct']}%",
    )

    scope_map = {s["scope_id"]: s for s in eligible_scopes}
    delivery_metrics: list[dict[str, Any]] = []
    pending_outcomes_count = 0
    pending_secondary_count = 0

    for d in deliveries:
        did = d["delivery_id"]
        sid = d["scope_id"]
        aid = d["ad_id"]
        collector.add(
            source_db="delivery_report.sqlite",
            table="delivery_report",
            record_id=did,
            reported_on=d["delivery_date"],
            measurement_or_event="delivery",
            detail=f"{aid} in {sid} on {d['delivery_date']}: ${d['spend_usd']} spent, {d['impressions']} impr, {d['clicks']} clicks",
        )

        # Primary outcome matching request.success_event
        out_snap = outcome_snaps.get((did, request["success_event"]))
        if out_snap is None:
            out_status = MeasurementStatus.MISSING.value
            q_outcomes = None
            out_reported_on = None
            out_def = None
            out_refs: list[dict[str, Any]] = []
        else:
            out_status = out_snap["status"]
            q_outcomes = out_snap["count"]
            out_reported_on = out_snap["reported_on"]
            out_def = out_snap.get("measurement_definition")
            if out_status == MeasurementStatus.PENDING.value:
                pending_outcomes_count += 1
            ref = collector.add(
                source_db="outcome_reports.sqlite",
                table="outcome_reports",
                record_id=out_snap["report_id"],
                reported_on=out_reported_on,
                measurement_or_event=request["success_event"],
                detail=f"{did}: {request['success_event']}={q_outcomes} ({out_status})",
            )
            out_refs = [ref.to_dict()]

        primary = calculate_primary_metric(
            objective=request["objective"],
            spend_usd=d["spend_usd"],
            qualifying_outcomes=q_outcomes,
            outcome_status=out_status,
            outcome_value_usd=request.get("outcome_value_usd"),
            incentive_cost_usd=request.get("incentive_cost_usd"),
            reporting_window=out_reported_on,
            measurement_definition=out_def,
            evidence_refs=out_refs,
        )

        # Secondary guardrail matching request.secondary_metric
        sec_snap = secondary_snaps.get((did, request["secondary_metric"]))
        if sec_snap is None:
            secondary = calculate_secondary_metric(
                metric_name=request["secondary_metric"],
                numerator=None,
                denominator=None,
                operator=request["secondary_operator"],
                limit_pct=request["secondary_limit_pct"],
                reported_on=None,
                status=MeasurementStatus.MISSING.value,
            )
        else:
            if sec_snap["status"] == MeasurementStatus.PENDING.value:
                pending_secondary_count += 1
            collector.add(
                source_db="secondary_reports.sqlite",
                table="secondary_reports",
                record_id=sec_snap["report_id"],
                reported_on=sec_snap["reported_on"],
                measurement_or_event=request["secondary_metric"],
                detail=f"{did}: {sec_snap['numerator']}/{sec_snap['denominator']} ({sec_snap['status']})",
            )
            secondary = calculate_secondary_metric(
                metric_name=request["secondary_metric"],
                numerator=sec_snap["numerator"],
                denominator=sec_snap["denominator"],
                operator=request["secondary_operator"],
                limit_pct=request["secondary_limit_pct"],
                reported_on=sec_snap["reported_on"],
                status=sec_snap["status"],
                settles_on=sec_snap.get("settles_on"),
            )

        cap = calculate_spending_capacity(
            request_budget_usd=request["budget_usd"],
            scope=scope_map[sid],
            ad_limit=limit_snaps.get((sid, aid)),
        )
        cap["ad_id"] = aid

        delivery_metrics.append({
            "delivery_id": did,
            "ad_id": aid,
            "scope_id": sid,
            "delivery_date": d["delivery_date"],
            "spend_usd": d["spend_usd"],
            "primary": primary,
            "secondary": secondary,
            "spending_capacity": cap,
        })

    # Also compute spending capacity for any (scope, ad_limit) pairs without deliveries
    capacities = []
    for scope in eligible_scopes:
        sid = scope["scope_id"]
        matched_limits = [lim for (lsid, _), lim in limit_snaps.items() if lsid == sid]
        if matched_limits:
            for lim in matched_limits:
                c = calculate_spending_capacity(
                    request_budget_usd=request["budget_usd"],
                    scope=scope,
                    ad_limit=lim,
                )
                c["ad_id"] = lim["ad_id"]
                capacities.append(c)
        else:
            capacities.append(
                calculate_spending_capacity(
                    request_budget_usd=request["budget_usd"],
                    scope=scope,
                    ad_limit=None,
                )
            )

    return {
        "request": request,
        "brief": brief,
        "ads": ads,
        "eligible_scopes": eligible_scopes,
        "ineligible_scope_count": len(all_scopes) - len(eligible_scopes),
        "deliveries": deliveries,
        "delivery_metrics": delivery_metrics,
        "spending_capacities": capacities,
        "ab_tests": ab_tests,
        "video_segments": video_segments,
        "pending_outcomes_count": pending_outcomes_count,
        "pending_secondary_count": pending_secondary_count,
        "evidence_refs": collector.list_refs(),
    }
