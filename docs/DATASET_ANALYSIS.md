# Dataset Analysis — HackerRank Orchestrate December 2026 ("Are the Campaigns Working?")

## 1. Overview & File Inventory

All challenge inputs live under `dataset/` and represent synthetic marketing campaign archive data across **30 client campaigns** and **500 scored budget-allocation requests** (plus 37 worked sample requests).

| Path | Format | Size / Count | Purpose |
| :--- | :--- | :--- | :--- |
| `dataset/marketing_requests.csv` | CSV | 500 rows, 13 cols | Scored marketing requests (`case_36` .. `case_537` etc.) |
| `dataset/sample_marketing_requests.csv` | CSV | 37 rows, 13 cols | Sample requests for development and validation |
| `dataset/sample_output.csv` | CSV | 37 rows, 8 cols | Worked reference plans matching `sample_marketing_requests.csv` by `case_id` |
| `dataset/output.csv` | CSV | 0 data rows (header only) | Blank submission template with exact required column order |
| `dataset/output_json.md` | Markdown | 108 lines | Specification and examples for all `_json` output columns |
| `dataset/campaign_briefs/*.md` | Markdown | 30 files | Client briefs (goal, target audience, primary metric, qualifying outcome, total budget, testing allowance, decision deadline) |
| `dataset/media/` | Binary media | 88 files across 39 subdirs (60 `.jpg`, 28 `.mp4`) | Local image and video creative assets |
| `dataset/ads.sqlite` | SQLite | 221 rows | Client (`campaign`) and competitor (`peer`) ad copy, CTAs, and media paths |
| `dataset/case_scopes.sqlite` | SQLite | 1,239 rows | Target markets, audiences, placements, eligibility flags, and scope spend caps |
| `dataset/ad_limits.sqlite` | SQLite | 792 rows | Ad- and scope-specific spending caps, remaining capacity, and restriction reasons |
| `dataset/delivery_report.sqlite` | SQLite | 2,155 rows | Historical ad deliveries: dates, impressions, clicks, interactions, video starts, spend |
| `dataset/outcome_reports.sqlite` | SQLite | 4,571 rows | Funnel and qualifying outcome counts, `reported_on`, `settles_on`, and `measurement_definition` |
| `dataset/secondary_reports.sqlite` | SQLite | 2,193 rows | Secondary guardrail metric numerators, denominators, observation windows, and settlement dates |
| `dataset/ab_tests.sqlite` | SQLite | 210 rows (98 distinct `comparison_id`s) | Completed A/B test designs, arm assignments, varied elements, and held-fixed factors |
| `dataset/video_segment_metrics.sqlite` | SQLite | 594 rows (270 distinct `delivery_id`s) | Playback retention (`playbacks_at_start`, `playbacks_at_end`) and `cta_clicks` by millisecond range |

---

## 2. Database Schemas & Relationships

All 8 SQLite databases have **100% referential integrity** across their join keys (0 orphan foreign keys verified across all tables).

### Entity-Relationship Summary
- `marketing_requests.campaign_id` -> `campaign_briefs/*.md` (matched by `- **Campaign ID** \`campaign_XX\``) and `ads.campaign_id`.
- `marketing_requests.case_id` -> `case_scopes.case_id` (note: 45 peer scopes have `case_id IS NULL`).
- `case_scopes.scope_id` -> `delivery_report.scope_id`, `ad_limits.scope_id`.
- `ads.ad_id` -> `delivery_report.ad_id`, `ad_limits.ad_id`.
- `delivery_report.delivery_id` -> `outcome_reports.delivery_id`, `secondary_reports.delivery_id`, `ab_tests.delivery_id`, `video_segment_metrics.delivery_id`.

### Table Schemas

1. **`ads.sqlite` -> `ads`** (221 rows)
   - `ad_id` (TEXT PK), `campaign_id` (TEXT), `ad_copy` (TEXT), `cta` (TEXT), `media_path` (TEXT NOT NULL DEFAULT `''`), `ad_source` (TEXT: `'campaign'` [207] | `'peer'` [14]), `brand` (TEXT). `UNIQUE (campaign_id, ad_id)`.
2. **`case_scopes.sqlite` -> `case_scopes`** (1,239 rows)
   - `scope_id` (TEXT PK), `case_id` (TEXT NULLABLE — 45 NULL rows for peer scopes), `country` (TEXT), `region` (TEXT), `audience` (TEXT), `platform` (TEXT), `channel` (TEXT), `device` (TEXT), `os` (TEXT), `language` (TEXT), `age_band` (TEXT), `eligible` (INTEGER `0` [468] | `1` [726] | `NULL` [45]), `max_spend_usd` (REAL >= 0).
3. **`ad_limits.sqlite` -> `ad_limits`** (792 rows)
   - `limit_id` (TEXT PK), `scope_id` (TEXT), `ad_id` (TEXT), `max_spend_usd` (REAL >= 0), `remaining_capacity` (INTEGER >= 0), `effective_on` (TEXT ISO date), `reported_on` (TEXT ISO date), `reason` (TEXT).
4. **`delivery_report.sqlite` -> `delivery_report`** (2,155 rows)
   - `delivery_id` (TEXT PK), `scope_id` (TEXT), `delivery_date` (TEXT ISO date), `impressions` (INTEGER >= 0), `clicks` (INTEGER >= 0), `interactions` (INTEGER >= 0), `video_starts` (INTEGER >= 0, NULL for non-video), `spend_usd` (REAL >= 0), `ad_id` (TEXT).
5. **`outcome_reports.sqlite` -> `outcome_reports`** (4,571 rows)
   - `report_id` (TEXT PK), `delivery_id` (TEXT), `event` (TEXT), `stage` (TEXT: `'funnel'` [2,289] | `'outcome'` [2,282]), `count` (INTEGER >= 0, NULL if pending [62 rows]), `reported_on` (TEXT), `settles_on` (TEXT, non-null when `count IS NULL` [62 rows]), `measurement_definition` (TEXT, non-null in 522 rows). `UNIQUE (delivery_id, event, reported_on)`.
6. **`secondary_reports.sqlite` -> `secondary_reports`** (2,193 rows)
   - `report_id` (TEXT PK), `delivery_id` (TEXT), `metric` (TEXT), `numerator` (INTEGER `0..denominator`, NULL if pending [77 rows]), `denominator` (INTEGER >= 0), `window_days` (INTEGER >= 0), `reported_on` (TEXT), `settles_on` (TEXT, non-null when `numerator IS NULL` [77 rows]). `UNIQUE (delivery_id, metric, reported_on)`.
7. **`ab_tests.sqlite` -> `ab_tests`** (210 rows, 98 comparisons)
   - `comparison_id` (TEXT), `arm_id` (TEXT), `delivery_id` (TEXT), `assignment_method` (TEXT), `changed_element` (TEXT), `held_fixed` (TEXT), `reported_on` (TEXT). `PRIMARY KEY (comparison_id, arm_id, delivery_id)`.
8. **`video_segment_metrics.sqlite` -> `video_segment_metrics`** (594 rows, 270 deliveries)
   - `segment_report_id` (TEXT PK), `delivery_id` (TEXT), `segment_start_ms` (INTEGER >= 0), `segment_end_ms` (INTEGER > `segment_start_ms`), `playbacks_at_start` (INTEGER >= 0), `playbacks_at_end` (INTEGER `0..playbacks_at_start`), `cta_clicks` (INTEGER >= 0), `reported_on` (TEXT).

---

## 3. Marketing Request Format & Metrics

### Input Columns (`marketing_requests.csv`, 500 rows)
- `case_id`, `campaign_id`, `question` (natural language prompt with specific context, constraints, or test prices/deadlines), `as_of` (ISO date `2026-01-13` to `2026-12-20`), `decision_deadline`, `budget_usd`, `objective`, `success_event`, `outcome_value_usd` (populated in 36/500 rows), `incentive_cost_usd` (populated in 10/500 rows), `secondary_metric`, `secondary_operator` (`<=` in 490 rows, `>=` in 10 rows), `secondary_limit_pct` (33 distinct secondary metrics).

### Primary Objectives & Formulas
1. **`cost_per_outcome`** (418/500 scored requests; 34/37 sample):
   - Minimize `spend_usd / qualifying_outcomes` where `qualifying_outcomes` is the `count` for `event == success_event` (and `stage == 'outcome'`).
   - Undefined/unavailable if `qualifying_outcomes == 0` or `count IS NULL`.
2. **`net_value`** (52/500 scored requests; 2/37 sample):
   - Maximize net contribution in USD. Verified against `sample_output.csv` (`case_12`, `case_27`):
     `net_value = qualifying_outcomes * (outcome_value_usd - incentive_cost_usd) - spend_usd` (treating missing `outcome_value_usd` / `incentive_cost_usd` as specified in brief/question or 0).
3. **`max_confirmed_outcomes`** (30/500 scored requests; 1/37 sample):
   - Maximize `qualifying_outcomes` (integer count) within budget and secondary limits.

### Secondary Guardrail Metrics
- Computed as `100.0 * numerator / denominator` (unit: `"percent"`).
- Checked against `secondary_limit_pct` using `secondary_operator` (`<=` or `>=`).
- `meets_limit` is `true`, `false`, or `null` (when `numerator IS NULL` / `status == "pending"` or `"unavailable"`).

---

## 4. Temporal & Reporting Constraints

- **Strict `as_of` Cutoff**: Only records with `reported_on <= as_of` (and `effective_on <= as_of` for `ad_limits`, `delivery_date <= as_of` for `delivery_report`) may be used as observed evidence.
- **Pending vs. Settled Reports**:
  - `outcome_reports` has 62 rows where `count IS NULL` and `settles_on` is populated; `secondary_reports` has 77 rows where `numerator IS NULL` and `settles_on` is populated.
  - If `settles_on > as_of` (or `reported_on > as_of`), the metric status at `as_of` is `pending` (value `null`, `meets_limit: null`).
- **Multiple Reports per Delivery**:
  - `outcome_reports` has 167 `(delivery_id, event)` pairs with multiple `reported_on` snapshots; `secondary_reports` has 76 `(delivery_id, metric)` pairs with multiple snapshots. The agent must select the **latest snapshot with `reported_on <= as_of`**.

---

## 5. Creative Assets & Formats

- `dataset/media/` contains **88 files** (60 `.jpg` images, 28 `.mp4` videos) across 39 brand subdirectories.
- `ads.sqlite` references `media_path` (e.g., `media/starbucks/...mp4`).
- **Data Quality Note**: 8 ads have `media_path = ''` (text-only ads), and **6 non-empty `media_path` entries in `ads.sqlite` are missing on disk**. Creative inspection tools must handle missing media files gracefully without crashing.
- Video ads can be cross-referenced with `video_segment_metrics.sqlite` (270 deliveries) to pinpoint high-drop-off or high-CTA-click timestamp ranges (e.g., `00:03–00:04`), which can then be visually inspected via VLM frame extraction.

---

## 6. Data Quality & Edge Cases to Handle

1. **Ineligible Scopes (`eligible = 0`)**: 468 scopes in `case_scopes` are ineligible, yet some have deliveries in `delivery_report` (e.g., `case_02` where a reviewer mistakenly copied 30 requests from an ineligible Chicago audience). Never allocate to `eligible = 0` or peer (`case_id IS NULL`) scopes.
2. **Zero-Spend Ad Limits**: 21 rows in `ad_limits` have `max_spend_usd = 0.0` (e.g., creative names the wrong market).
3. **Conflicting / Multiple Caps**: Both `case_scopes.max_spend_usd` and `ad_limits.max_spend_usd` (and `remaining_capacity`) may constrain an allocation. The effective cap is the tightest applicable limit active on or before `as_of`.
4. **Measurement Definition Mismatches**: `outcome_reports.measurement_definition` is populated on 522 rows—indicating cases where a reported event's definition may differ from the client's `success_event` (e.g., attributed vs. fulfilled, or wrong attribution window).
5. **Funnel vs. Outcome Confusion**: `outcome_reports.stage` distinguishes `'funnel'` (2,289 rows, e.g., `attributed_new_install`, clicks) from `'outcome'` (2,282 rows). Never optimize funnel counts as qualifying outcomes.

---

## 7. Evidence Retrieval Strategy for the Agent

For a given `case_id` and `as_of`:
1. **Brief**: Load `dataset/campaign_briefs/*.md` matching `campaign_id`.
2. **Scopes**: Query `case_scopes` for `case_id` (plus `case_id IS NULL` only if peer benchmarking is needed).
3. **Ads & Limits**: Query `ads` for `campaign_id` (and `ad_source = 'peer'` for creative/benchmark context) and `ad_limits` for the case's `scope_id`s with `effective_on <= as_of` and `reported_on <= as_of`.
4. **Deliveries**: Query `delivery_report` for the case's `scope_id`s with `delivery_date <= as_of`.
5. **Outcomes & Secondary**: For those `delivery_id`s, fetch the latest `outcome_reports` and `secondary_reports` with `reported_on <= as_of`, preserving `settles_on` and `measurement_definition` flags.
6. **Comparisons & Video Segments**: Query `ab_tests` and `video_segment_metrics` for the relevant `delivery_id`s with `reported_on <= as_of`.
7. **On-Demand Creative Inspection**: Only inspect `.jpg` / `.mp4` files in `dataset/media/` when creative differences, `video_segment_metrics` spikes/drops, or the request `question` indicate creative details could alter the decision or recommendation.
