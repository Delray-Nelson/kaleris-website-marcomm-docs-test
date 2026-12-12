# Kaleris Website / MarComm Documentation

Internal documentation for kaleris.com and Marketing Communications: design system, templates, landing pages,
forms, GTM tracking, RevOps and the MarTech stack. **Internal only: keep this repository Private.**

- `index.html`: the documentation (one file, fonts included). Open it in a browser or publish with GitHub Pages.
- `content.json`: the same content as plain text, one record per section (search and AI assistant source).
- `CHANGELOG.md`: every change, newest first (generated from the build).
- `build/`: the build script and its source data. Edit here, never index.html by hand.

## Publish with GitHub Pages (private)
1. Settings → Pages → Build and deployment → Source: **Deploy from a branch** → Branch: `main`, folder `/ (root)` → Save.
2. Visibility: **Private** (GitHub Enterprise Cloud). Only people with access to this repository can open the site.
   If Private visibility is not offered, do not publish: on other plans Pages sites are public.
3. Share the Pages URL shown on that screen with the team.

## Update the documentation
1. Edit `build/build.py` (text and sections) or refresh `build/source/` (theme.json, patterns, page manifest, forms)
   from the kaleris-blocks theme and kaleris-migrate plugin.
2. Commit to a branch and open a pull request. On merge to `main`, the **Build docs** workflow rebuilds
   `index.html` and `content.json`. To build locally instead: `python build/build.py`.

## Access
Grant access through an org team (for example "Marketing Docs – Read"), not individual collaborators,
so people joining or leaving the team gain or lose access in one place.

## Daily event health (optional, recommended)
`scripts/fetch_metrics.py` + the **Daily metrics** workflow ask GA4 every morning for yesterday's counts and write
`metrics.json`; the docs' Event health section shows it. Counts only, no personal data.
1. Google Cloud: turn on the Google Analytics Data API and create a service account; download its JSON key.
2. GA4: add the service account email as Viewer; note the numeric Property ID; register `offer_id` as an event-scoped custom dimension.
3. This repo: Settings → Secrets and variables → Actions → add `GA4_PROPERTY_ID` and `GA4_CREDENTIALS` (the whole JSON key).
4. Actions → Daily metrics → Run workflow. It then runs daily at about 6:00 am Eastern.
Keep `build/source/events.json` (the watch list) in step with the tracking plan.
