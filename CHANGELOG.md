# Change log

Kaleris Website / MarComm Documentation. Newest first. Generated from build/build.py (CHANGES).

| Date | What changed | Details | By |
|---|---|---|---|
| 2026-12-12 | Campaign timeline | Tracking section shows campaigns labelled Active / Planned / Not scheduled / Ended with a timeline tree of their items (from build/source/campaigns.json); daily job adds visits, forms and meetings per utm_campaign. Seeded: site relaunch, IDC MarketScape TMS 2026, exit offer. | Delray / Claude |
| 2026-12-12 | Event health (daily) | Daily GitHub job (scripts/fetch_metrics.py + Daily metrics workflow) asks GA4 for yesterday’s counts and writes metrics.json; docs show event status (OK / Zero / Dropped), conversions by page, exit offer and top pages. Needs a GA4 service account and two repo secrets. | Delray / Claude |
| 2026-12-12 | Documentation | Hand-off group: leave-of-absence protocol, Delray’s workflow, block theme quick start for new developers, AI prompt library. | Delray / Claude |
| 2026-12-12 | kaleris-core 1.1.0 | Lead dialog with the exit offer (Solutions Architect assessment): 8 offers by URL, 6sense offer swap, HubSpot Forms API, Chili Piper qualification and booking, 10% hold-out. Switched off until configured; editor preview with ?kal_offer=preview. | Delray / Claude |
| 2026-12-12 | Documentation | Exit offer, calculator lead flow (designed), Theme and plugins, MarTech stack, go-live runbook, AI search plan; Carbon Kaleris styling; renamed Kaleris Website / MarComm Documentation; GitHub package with auto-rebuild. | Delray / Claude |
| 2026-12-12 | Tracking plan | Created the Kaleris RevOps tracking plan (Launch events, Forms & campaigns, Team handoffs, MarTech stack, Launch QA, Roadmap). Added calculator and exit-offer events. | Delray / Claude |
| 2026-12-12 | GTM container file | Importable container: 2 GA4 tags, 2 triggers, 35 variables; pre-filled GTM-T22BZJK3 and G-RKPY3KY1Y4. | Delray / Claude |
| 2026-12-12 | kaleris-core 1.0.0 | New must-use plugin: page context, form_submit, meeting_booked, asset_download, cta_click, contact_click, faq_expand, video_progress, consent updates; GTM loads after the page is idle. | Delray / Claude |
| 2026-12-12 | Kaleris Blocks 1.5.13 | HubSpot form wrapper carries data-form-id and data-campaign; Chili Piper onSuccess sends meeting_booked. | Delray / Claude |
| 2026-12-12 | Launch Ticket | Launch moved to Dec 18; added items 10–13 (tracking events, campaign per form, team handoffs, RevOps QA). | Delray / Claude |
| 2026-12-12 | IDC landing page | Elementor import (live solution-page style): typography pass, report card, fit list, 3-column capabilities with download card, textures. Copy pending PMM and IDC Permissions. | Delray / Claude |
| 2026-12-11 | Baseline | Kaleris Blocks 1.5.12 and kaleris-migrate 0.18.5 on siterevamp: 63 rebuilt pages, legal template, resources hub nav, breadcrumbs. | Delray / Claude |
