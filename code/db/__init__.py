"""Database access layer for the campaign optimization system."""

from .connection import DatabaseManager, get_project_root
from .tools import (
    DataToolbox,
    get_ab_test_results,
    get_ad_limits,
    get_campaign_ads,
    get_campaign_brief,
    get_delivery_performance,
    get_eligible_scopes,
    get_marketing_request,
    get_outcome_reports,
    get_secondary_reports,
    get_video_segment_metrics,
)

__all__ = [
    "DatabaseManager",
    "DataToolbox",
    "get_project_root",
    "get_marketing_request",
    "get_campaign_brief",
    "get_campaign_ads",
    "get_eligible_scopes",
    "get_delivery_performance",
    "get_outcome_reports",
    "get_secondary_reports",
    "get_ad_limits",
    "get_ab_test_results",
    "get_video_segment_metrics",
]
