# Core Domain Contracts

This document defines the canonical AlphaExtract Live entity and contract shapes used by the backend and mirrored in shared TypeScript types.

## Canonical Entities

- `Company`: tracked issuer metadata and watchlist state.
- `SourceItem`: normalized ingestion unit for transcripts, audio, filings, news, or social content.
- `Claim`: extracted management or market statement with provenance and scoring metadata.
- `TopicState`: quarter-level topic aggregate with deterministic `drift_band`.
- `Contradiction`: structured inconsistency between current and historical or filing-backed claims.
- `ToneEvent`: aligned transcript or audio communication cue with bounded duration.
- `QAHotspot`: high-signal analyst-management exchange with repeat-pressure tracking.
- `Report`: structured research output with ordered sections and evidence appendix.

## Contract Wrappers

- `CompaniesResponse`
- `SourceItemsResponse`
- `ClaimsResponse`
- `TopicStatesResponse`
- `ContradictionsResponse`
- `ToneEventsResponse`
- `QAHotspotsResponse`
- `ReportResponse`
- `CompanyNarrativeSnapshotResponse`

## Current Modeling Rules

- All backend models are strict and reject unknown fields.
- `Company.ticker` is normalized to uppercase.
- `Claim.evidence` must contain at least one evidence reference.
- `TopicState.drift_band` is derived from `drift_score` using deterministic thresholds:
  - `< 0.25`: `stable`
  - `0.25 - < 0.6`: `emerging`
  - `>= 0.6`: `shifting`
- `ToneEvent.end_ms` must be greater than or equal to `start_ms`.
- `Report.section_ids` preserves section ordering for UI and export flows.

