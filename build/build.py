"""Builds Kaleris Website / MarComm Documentation: one self-contained, searchable HTML file (docs/index.html).
Data that already lives in code (tokens, patterns, built pages, forms) is read from the source, so a rebuild stays current."""
import html, json, re
import os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
exec(open(os.path.join(HERE, 'data.py')).read())
E = html.escape
UPDATED = 'December 12, 2026'

def table(head, rows, cls=''):
    h = ''.join(f'<th>{E(x)}</th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="tbl {cls}"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'
def code(s, wrap=False): return f'<div class="snippet{" snippet--wrap" if wrap else ""}"><pre><code>{E(s)}</code></pre><button type="button" class="copy" aria-label="Copy code">Copy</button></div>'
def c(s): return f'<code>{E(s)}</code>'
ICON = {'rule': '<path d="M16 2a14 14 0 1 0 0 28 14 14 0 0 0 0-28Zm-1 6h2v11h-2Zm1 17a1.5 1.5 0 1 1 0-3 1.5 1.5 0 0 1 0 3Z"/>',
        'warn': '<path d="M16 2 1 29h30Zm-1 9h2v9h-2Zm1 15a1.5 1.5 0 1 1 0-3 1.5 1.5 0 0 1 0 3Z"/>',
        'tip': '<path d="M16 2a14 14 0 1 0 0 28 14 14 0 0 0 0-28Zm-2 20-5-5 1.4-1.4 3.6 3.6 7.6-7.6L23 13Z"/>'}
def note(kind, title, body): return f'<div class="note note--{kind}" role="note"><svg viewBox="0 0 32 32" aria-hidden="true">{ICON[kind]}</svg><div><strong>{E(title)}</strong> {body}</div></div>'
def steps(items): return '<ol class="steps">' + ''.join(f'<li>{i}</li>' for i in items) + '</ol>'
def ul(items): return '<ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'

SECTIONS = []  # (group, id, title, html)
def sec(group, sid, title, body): SECTIONS.append((group, sid, title, body))

TRACKING_PLAN = 'https://claude.ai/artifact/DER4AtToxfsx9CgdYdCsoj'
LAUNCH_TICKET = 'https://claude.ai/artifact/FmvgMshNVfEvj1hAzo23bf'
def link(url, text): return f'<a href="{url}" target="_blank" rel="noopener">{E(text)}</a>'

# ───────────────────────── START HERE
sec('Start here', 'about', 'About this documentation', f'''
<p class="lead">How Kaleris builds, measures and runs kaleris.com and its marketing communications: the design system, every page template and landing page, forms and lead flow, Google Tag Manager, and RevOps for Marketing. If a process isn't written here, it isn't the process yet.</p>
{table(['Area', 'Owner', 'Source of truth'], [
 ['Website build, theme, plugins', 'Web Marketing (Delray)', 'GitHub repo + this documentation'],
 ['Tracking, GTM, GA4', 'Web Marketing + RevOps', link(TRACKING_PLAN, 'Kaleris RevOps tracking plan') + ' (Launch events tab)'],
 ['Forms, campaigns, attribution', 'RevOps', link(TRACKING_PLAN, 'Tracking plan') + ' (Forms &amp; campaigns, Team handoffs)'],
 ['Launch work', 'Web Marketing', link(LAUNCH_TICKET, 'Kaleris Revamp Launch Ticket')],
 ['Solution and product copy', 'Product Marketing (Suzy)', 'Figma board + PMM review lists'],
 ['Campaign messaging (IDC)', 'MarComm', 'IDC MarketScape TMS 2026 Messaging Guide v2'],
])}
<p>Last updated {UPDATED}. Press <kbd>/</kbd> anywhere to search.</p>
''')

sec('Start here', 'rules', 'Golden rules', f'''
{ul([
 '<strong>Live is read-only.</strong> Every change is made and tested on the Pantheon multidev ' + c('kaleris2.siterevamp') + ' first. Never push the staging database to Live, and never refresh staging from Live without a decision.',
 '<strong>Dry-run and back up before any conversion or bulk change.</strong> Keep ' + c('_elementor_data') + ' on converted pages.',
 '<strong>Approved content only:</strong> quotes, logos, customer names and statistics must be approved. No placeholder content goes live.',
 '<strong>New third-party scripts need IT approval</strong> before they reach Live (this includes widgets, pixels and chat tools).',
 '<strong>Secrets never go in code.</strong> API tokens live in the Pantheon environment.',
 '<strong>Lightweight first.</strong> Every addition must justify its weight: no libraries for small jobs, scripts deferred, tags loaded after the page.',
 '<strong>Git:</strong> branch first, never force-push (use ' + c('--force-with-lease') + ').',
 '<strong>Document every change:</strong> no release, setting or process change ships without a Change log entry and an update to the section it affects.',
 '<strong>SEO/GEO, JSON-LD and llms.txt</strong> work is on hold until the SEMrush audit.',
])}
''')

sec('Start here', 'hosting', 'Where this documentation lives', f'''
<p>The documentation is one HTML file plus a machine-readable copy ({c('content.json')}) for search and AI. It is internal: it lists form IDs, campaign IDs, vendor contacts and processes, so it always sits behind company sign-in.</p>
{table(['Stage', 'Where', 'Why'], [
 ['Source (now)', 'Private repo in the Marketing GitHub org (planned Jan 11–17); until then a private repo you own', 'Version history and review by pull request, next to the theme and plugins it documents'],
 ['Team access (now)', 'Internal static host behind company single sign-on, for example docs.kaleris.com or an intranet page. Options to put to IT: Cloudflare Pages + Cloudflare Access, GitHub Pages with private visibility (GitHub Enterprise Cloud), or the company intranet', 'Everyone signs in with their Kaleris account; nothing is public; the URL never changes'],
 ['Stopgap', 'The private Claude page, shared with named teammates', 'Works today while IT approves the host'],
 ['AI search (later)', 'The same host plus a small server function that answers questions from content.json with an AI model', 'The search box becomes an assistant; see "AI search assistant" below'],
])}
{note('rule', 'Not on kaleris.com', 'Do not publish this on the public website, even on a hidden page: hidden pages get found and indexed. Any new host needs IT approval.')}
''')

sec('Start here', 'ai-search', 'AI search assistant (plan)', f'''
<p>Goal: ask the search box a question ("How do I add a campaign ID to a blog form?") and get an answer with links to the right sections.</p>
{steps([
 '<strong>Content ready (done):</strong> every rebuild writes ' + c('content.json') + ': one record per section with its title, group, link and plain text. This is what an AI model reads.',
 '<strong>Host behind sign-in</strong> (see above) so only staff can ask questions.',
 '<strong>Answer function:</strong> a small server function (Cloudflare Worker, Pantheon/Next.js API route, or similar) that finds the best-matching sections in content.json and asks an AI model to answer only from them, with section links. The API key lives in the host\'s secrets, never in the page.',
 '<strong>Search box:</strong> keep today\'s instant search; add an "Ask" option that calls the function and shows the answer with its sources.',
 '<strong>Approvals:</strong> IT for the host and the AI vendor; Security for what content the model may see (no passwords or tokens are in these docs).',
])}
<p>This fits the planned <em>ask.kaleris.com</em> Intelligence Hub and the MCP prototype: the same content.json can feed both.</p>
''')

# ───────────────────────── PROCESS
sec('Process', 'environments', 'Environments and release', f'''
{table(['Environment', 'Use', 'Rules'], [
 [c('kaleris2.siterevamp') + ' (multidev)', 'All building, converting and testing', 'Every writing command targets this environment'],
 [c('kaleris2.live'), 'kaleris.com', 'Read-only until launch. Commands need ' + c('--allow-live') + ' and should not be run'],
])}
<h3>Ship a theme or plugin change</h3>
{steps([
 'Make the change in the repo on a branch; bump the version in ' + c('style.css') + ' (theme) or the plugin header.',
 'Zip and upload to siterevamp (Appearance → Themes, or Plugins → Add New → Upload). Must-use plugins go to ' + c('wp-content/mu-plugins/') + ' by SFTP or Git.',
 'Clear the Pantheon cache and the browser cache.',
 'Test desktop and mobile on the templates the change touches. For tracking changes, run GTM Preview (see Tracking QA).',
 'Merge the branch; note the version in the Launch Ticket or change log.',
])}
''')

sec('Process', 'golive', 'Go-live runbook: tracking layer', f'''
<p>Status: the tracking layer is <strong>built but not installed</strong>. Do these in order on siterevamp, then it travels to Live with the launch.</p>
{steps([
 '<strong>Install the plugin (1.1.0):</strong> put Pantheon siterevamp in SFTP mode, upload ' + c('kaleris-core.php') + ' and the ' + c('kaleris-core/') + ' folder (from kaleris-core-mu-plugin.zip) into ' + c('wp-content/mu-plugins/') + ', then commit in the Pantheon dashboard. Or commit them to the multidev branch with Git.',
 '<strong>Install the theme:</strong> upload kaleris-blocks.zip (1.5.13) under Appearance → Themes and replace the current version.',
 '<strong>Move GTM to idle loading:</strong> add ' + c("define( 'KALERIS_GTM_ID', 'GTM-T22BZJK3' );") + ' to wp-config.php (commit it), then turn off the GTM snippet in WPCode the same day. Check in Tag Assistant that GTM loads once.',
 '<strong>Import the GTM container:</strong> GTM → Admin → Import Container → gtm-kaleris-tracking-layer.json → new workspace → Merge, rename conflicts. GA4 ID G-RKPY3KY1Y4 is pre-filled: confirm it is the live property.',
 '<strong>Add page_type to page views:</strong> in the Google tag, add the parameter ' + c('page_type') + ' = ' + c('{{DLV - page_type}}') + '.',
 '<strong>Test:</strong> GTM Preview on siterevamp: home, a product page, /contact/, a blog post with a form, the IDC page. Every event in the Launch events tab shows in GA4 DebugView.',
 '<strong>Publish GTM.</strong> Safe before launch: the new tags only fire on events the new site sends, and Live does not send them yet.',
 '<strong>GA4 admin:</strong> mark key events, register custom dimensions, link BigQuery (see GTM container setup).',
 '<strong>Salesforce and HubSpot:</strong> create the campaigns and put their IDs on each form (Forms &amp; campaigns tab); Nigel maps UTM_Source__c, UTM_Campaign__c, First_Touch_Page__c.',
 '<strong>Security:</strong> written sign-off from Cyber Security (Alexander, James) on the consent setup before go-live.',
 '<strong>Tick the Launch QA tab</strong>, then launch Dec 18 and do the 24-hour check.',
])}
{note('tip', 'Event names', 'Earlier plans used resource_download and demo_booked. The tracking plan now uses asset_download and meeting_booked; use these names everywhere (GA4, Looker Studio, dashboards) so reports don\'t split.')}
''')


# Newest first. Every release, setting or process change gets an entry here before it ships.
CHANGES = [
 ('2026-12-12', 'Campaign timeline', 'Tracking section shows campaigns labelled Active / Planned / Not scheduled / Ended with a timeline tree of their items (from build/source/campaigns.json); daily job adds visits, forms and meetings per utm_campaign. Seeded: site relaunch, IDC MarketScape TMS 2026, exit offer.', 'Delray / Claude'),
 ('2026-12-12', 'Event health (daily)', 'Daily GitHub job (scripts/fetch_metrics.py + Daily metrics workflow) asks GA4 for yesterday\u2019s counts and writes metrics.json; docs show event status (OK / Zero / Dropped), conversions by page, exit offer and top pages. Needs a GA4 service account and two repo secrets.', 'Delray / Claude'),
 ('2026-12-12', 'Documentation', 'Hand-off group: leave-of-absence protocol, Delray\u2019s workflow, block theme quick start for new developers, AI prompt library.', 'Delray / Claude'),
 ('2026-12-12', 'kaleris-core 1.1.0', 'Lead dialog with the exit offer (Solutions Architect assessment): 8 offers by URL, 6sense offer swap, HubSpot Forms API, Chili Piper qualification and booking, 10% hold-out. Switched off until configured; editor preview with ?kal_offer=preview.', 'Delray / Claude'),
 ('2026-12-12', 'Documentation', 'Exit offer, calculator lead flow (designed), Theme and plugins, MarTech stack, go-live runbook, AI search plan; Carbon Kaleris styling; renamed Kaleris Website / MarComm Documentation; GitHub package with auto-rebuild.', 'Delray / Claude'),
 ('2026-12-12', 'Tracking plan', 'Created the Kaleris RevOps tracking plan (Launch events, Forms & campaigns, Team handoffs, MarTech stack, Launch QA, Roadmap). Added calculator and exit-offer events.', 'Delray / Claude'),
 ('2026-12-12', 'GTM container file', 'Importable container: 2 GA4 tags, 2 triggers, 35 variables; pre-filled GTM-T22BZJK3 and G-RKPY3KY1Y4.', 'Delray / Claude'),
 ('2026-12-12', 'kaleris-core 1.0.0', 'New must-use plugin: page context, form_submit, meeting_booked, asset_download, cta_click, contact_click, faq_expand, video_progress, consent updates; GTM loads after the page is idle.', 'Delray / Claude'),
 ('2026-12-12', 'Kaleris Blocks 1.5.13', 'HubSpot form wrapper carries data-form-id and data-campaign; Chili Piper onSuccess sends meeting_booked.', 'Delray / Claude'),
 ('2026-12-12', 'Launch Ticket', 'Launch moved to Dec 18; added items 10–13 (tracking events, campaign per form, team handoffs, RevOps QA).', 'Delray / Claude'),
 ('2026-12-12', 'IDC landing page', 'Elementor import (live solution-page style): typography pass, report card, fit list, 3-column capabilities with download card, textures. Copy pending PMM and IDC Permissions.', 'Delray / Claude'),
 ('2026-12-11', 'Baseline', 'Kaleris Blocks 1.5.12 and kaleris-migrate 0.18.5 on siterevamp: 63 rebuilt pages, legal template, resources hub nav, breadcrumbs.', 'Delray / Claude'),
]
sec('Process', 'changelog', 'Change log', f"""
<p>Every change to the theme, plugins, tracking, forms, landing pages or these docs gets an entry here (and in {c('CHANGELOG.md')}) before it ships. Newest first.</p>
{table(['Date', 'What changed', 'Details', 'By'], [[c(d), f'<strong>{E(w)}</strong>', E(t), E(b)] for d, w, t, b in CHANGES])}
<h3>How to add an entry</h3>
{steps(['Add a line at the top of ' + c('CHANGES') + ' in ' + c('build/build.py') + ': date, what changed (with version), details, who.',
        'Update the section the change affects (for example a new event in the Event dictionary, a new setting under kaleris-core).',
        'Open a pull request; on merge the Build docs workflow regenerates index.html, content.json and CHANGELOG.md.'])}
""")
sec('Process', 'launch', 'Launch checklist (Dec 18)', f'''
<p>The full, tickable list is the {link(TRACKING_PLAN, 'tracking plan')} Launch QA tab and {link(LAUNCH_TICKET, 'Launch Ticket')} items 10–13. The non-negotiables:</p>
{ul([
 'Baseline logged before launch: sessions, conversion rate, leads per week, top 20 pages.',
 'GA4 export to BigQuery turned on (it only collects from the day it is switched on).',
 'All launch-day events send; form_submit, meeting_booked, calculator_lead and asset_download marked as key events.',
 'Test leads from the contact form, a HubSpot form and a Chili Piper booking reach Salesforce with source and campaign.',
 'Tagged URLs keep their tags through 301 redirects.',
 'Launch-day smoke test on Live, then a 24-hour check: leads flowing, no 404 spike.',
])}
''')

sec('Process', 'governance', 'Approvals and governance', table(['What', 'Who approves', 'Notes'], [
 ['New third-party script, pixel or widget', 'IT', 'The Ask AI widget is waiting on IT approval before Live'],
 ['Figma connections to company accounts', 'IT', 'Writing to Figma also needs sign-off'],
 ['Quotes, logos, customer names, statistics', 'Product Marketing / Legal', 'Approved sources only'],
 ['Anything that references IDC', 'IDC Permissions (permissions@idc.com)', 'See the IDC landing page section'],
 ['Consent defaults and cookie categories', 'Legal', 'Decide before turning on KALERIS_CONSENT_DEFAULT'],
 ['New tools or licences', 'RevOps', 'Recorded in the Vendor &amp; License Audit'],
]))

# ───────────────────────── DESIGN SYSTEM
sw = ''.join(f'<div class="sw"><span style="background:{v}"></span><b>{E(n)}</b><code>{E(s)}</code><em>{E(v)}</em></div>' for s, v, n in palette)
sec('Design system', 'colors', 'Colour tokens', f'''
<p>Use tokens, never raw hex values, in blocks: pick them from the editor's colour palette, or in CSS use {c('var(--wp--preset--color--brand-navy)')}. Core brand: <strong>Brand Navy #001C38</strong> and <strong>Brand Green #00B160</strong>.</p>
<div class="swatches">{sw}</div>
{note('rule', 'Contrast', 'Body text uses Primary Text (#161616) or Secondary Text (#525252) on white. White text only on Brand Navy or darker. Green is for actions and accents, not long text.')}
''')

sec('Design system', 'type', 'Typography', f'''
<p>Primary font: <strong>IBM Plex Sans</strong> (self-hosted, preloaded). Inter is for symbols; Roboto for the navigation.</p>
{table(['Token', 'Size', 'Use'], [[c(s), E(v), E(n)] for s, v, n in sizes])}
<h3>Rules</h3>
{ul(['Headings are in Title Case; the theme corrects common lowercase words automatically.',
     'One H1 per page (the hero). Sections use H2, cards and list items use H3, in order.',
     'Body line height about 1.6; headings 1.15–1.3. Keep paragraphs to about 70 characters per line.',
     'Eyebrows (small capitals above headings) use the paragraph style "Eyebrow", not a heading tag.'])}
''')

sec('Design system', 'spacing', 'Spacing and layout', f'''
{table(['Token', 'Size'], [[c(s), E(v)] for s, v in spacing])}
<p>Content width <strong>760px</strong> for reading; wide width <strong>1280px</strong> for sections. Use the spacing tokens in block settings rather than typed pixel values.</p>
''')

sec('Design system', 'styles', 'Block styles and section looks', table(['Block', 'Style', 'What it does'], [
 ['Group (section)', 'Kaleris section · White / Grey / Grid texture / Navy band', 'One-click section backgrounds; change the look, never the copy'],
 ['Group (section)', 'Kaleris section · Compact spacing', 'Tighter top and bottom padding'],
 ['Group (row)', 'Image row · Swap image side', 'Flips image and copy'],
 ['Group', 'Section · Subtle / Navy, Card, Card · Green edge', 'Containers and cards'],
 ['Paragraph', 'Eyebrow, Lead', 'Small capitals label; larger intro text'],
 ['Button', 'Fill (default), Outline, Navy, Ghost', 'Fill is the primary action; one primary button per section'],
 ['List', 'Checklist · Two columns', 'Green-tick list in two columns'],
]))

sec('Design system', 'buttons', 'Buttons, CTAs and naming', f'''
<p>Give every button wrapper a class that names it, starting with {c('cta-')}, for example {c('cta-hero-demo')} or {c('cta-band-demo')} (Block → Advanced → Additional CSS class). The tracking layer reports that name as {c('cta_id')}, so reports show which button was clicked without extra setup.</p>
{ul(['Primary action text: "Request a demo", "Talk to our team", "Read the excerpt". Verb first, no "Click here".',
     'One primary (filled) button per section; the rest are Outline or Ghost.',
     'Add ' + c('data-no-track') + ' to any element that should never send an event.'])}
''')

# ───────────────────────── TEMPLATES & PATTERNS
TPL = [
 ('page-solution-category', 'Solution category', 'Top-level solution pages that list products'),
 ('page-product-detail', 'Product detail', 'Every product and solution page (33 pages)'),
 ('page-industry', 'Industry', 'Industry pages (8)'),
 ('page-landing-lp', 'Landing page', 'Campaign landing pages: no main navigation, one goal'),
 ('page-interactive-tool', 'Interactive tool', 'Calculators and tools'),
 ('page-resources-hub', 'Resources hub', 'Case studies, webinars, white papers and other collections (7)'),
 ('page-legal', 'Legal', 'Privacy, cookie, terms, compliance; shows the last-updated date'),
 ('single-case-study', 'Case study', 'Case study posts'),
 ('page-contact', 'Contact', 'Split-form contact page (Gravity Forms + Chili Piper)'),
]
sec('Pages', 'templates', 'Page templates', f'''
<p>Choose the template in the page settings (Template). Pages converted by the migration tool can pick it automatically from the URL ({c('--template=auto')}).</p>
{table(['Template', 'Name', 'Use for'], [[c(a), E(b), E(d)] for a, b, d in TPL])}
<p>Header and footer parts: {c('header')}, {c('header-minimal')} (landing pages), {c('footer')}, {c('footer-minimal')}, {c('footer-v2')}.</p>
''')

cats = {}
for slug, title, cat, desc in patterns:
    cats.setdefault(cat.split(',')[0].strip() or 'other', []).append((slug, title, desc))
CATN = {'kaleris-heroes': 'Heroes', 'kaleris-sections': 'Sections', 'kaleris-cta': 'CTAs and forms', 'kaleris-pages': 'Full pages', 'kaleris-home': 'Homepage', 'footer': 'Footer'}
ph = ''
for k in ['kaleris-heroes', 'kaleris-sections', 'kaleris-cta', 'kaleris-pages', 'kaleris-home', 'footer']:
    if k in cats:
        ph += f'<h3>{CATN[k]}</h3>' + table(['Pattern', 'What it is'], [[f'<strong>{E(t)}</strong><br>{c(s)}', E(d)] for s, t, d in cats[k]])
sec('Pages', 'patterns', 'Pattern library', f'''
<p>Insert from the editor: <em>+ → Patterns → Kaleris · …</em>. Patterns are starting points; after inserting, replace placeholder copy, images and numbers with approved content.</p>{ph}''')

SC = [
 ('[kaleris_hubspot_form portal="47509316" id="…" region="na1" campaign="701…" chilipiper="router"]', 'HubSpot form styled by the theme. campaign = Salesforce campaign ID (required, see Forms). chilipiper = router that books a meeting after submit.'),
 ('[kaleris_form src="https://global.kaleris.com/l/…" height="640"]', 'Legacy Pardot form (only Kaleris/Pardot hosts load). Being reviewed: see Forms.'),
 ('[kaleris_calculator type="evp" report="/resources/"]', 'Live benchmark calculator.'),
 ('[kaleris_wistia id="abc123defg"]', 'Wistia video (loads Wistia only where used).'),
 ('[kaleris_post_card id="123" style="plain|rule|image|bar"]', 'A resource card that reads title, link, type and image from the post itself. title="…" finds a post by exact title.'),
 ('[kaleris_resource_filter]', 'Search box with content type and solution filters.'),
 ('[kaleris_hub_nav]', 'Links to the resource collections, current one marked.'),
 ('[kaleris_announcements count="2"]', 'Header ticker of the newest press releases.'),
 ('[kaleris_toc label="In this article" levels="2"]', 'Article table of contents, filled from the page headings.'),
 ('[kaleris_byline]', '"Author · 6 min read" (updated="1" shows the updated date).'),
 ('[kaleris_dek]', 'Summary under an article title (excerpt, else SEO description).'),
 ('[kaleris_author_card]', 'About the author, from the author profile.'),
 ('[kaleris_breadcrumbs]', 'Resources › Category › Article on posts.'),
 ('[kaleris_updated]', '"Last updated: …" on legal pages.'),
 ('[kaleris_offices]', 'Global offices: search, list and map.'),
 ('[kaleris_cookie_settings]', 'Button that reopens the HubSpot cookie banner.'),
]
sec('Pages', 'shortcodes', 'Shortcodes', table(['Shortcode', 'What it does'], [[c(a), E(b)] for a, b in SC]))

rows = [[f'<a href="https://kaleris.com{E(m["url"])}" target="_blank" rel="noopener">{E(m["title"])}</a>', c(m['url']), c(m['template']), c(str(m['ID']))] for m in sorted(manifest, key=lambda x: x['url'])]
sec('Pages', 'inventory', 'Page inventory (rebuilt pages)', f'''
<p>{len(manifest)} pages rebuilt from the Figma designs with every Live word kept. Rebuilds are listed in WordPress under <em>Tools → Kaleris page builds</em>.</p>
{table(['Page', 'URL', 'Template', 'ID'], rows, 'tbl--long')}''')


# ───────────────────────── THEME & PLUGINS
sec('Theme and plugins', 'theme', 'Kaleris Blocks theme', f"""
<p><strong>Kaleris Blocks 1.5.13</strong>: a lightweight WordPress block theme built from the Kaleris Design System. Core blocks only, no page builder. It handles <em>presentation</em>; tracking and lead-flow code lives in the kaleris-core plugin.</p>
{table(['Requirement', 'Value'], [['WordPress', '6.6 or later (tested to 6.8)'], ['PHP', '8.0 or later'], ['Design tokens', c('theme.json') + ' (version 3): colours, type, spacing, block styles'], ['Fonts', 'IBM Plex Sans, Inter, Roboto: self-hosted in ' + c('assets/fonts/') + ' (no Google Fonts calls)']])}
<h3>What's in the folder</h3>
{table(['Path', 'What it holds'], [
 [c('style.css'), 'Theme header: name and <strong>Version</strong> (bump on every release)'],
 [c('theme.json'), 'All design tokens and block styles: change colours, type and spacing here, not in CSS'],
 [c('templates/'), '15 page templates (see Page templates)'],
 [c('parts/'), 'Header, minimal header, footer, minimal footer, footer v2'],
 [c('patterns/'), '34 patterns (see Pattern library)'],
 [c('assets/css/'), 'kaleris.css (base), sections.css (sections and forms), home.css (homepage), editor.css (editor only)'],
 [c('assets/js/'), 'mega-menu.js (menu, ticker), sections.js (tabs, TOC, video), home.js (hero, calculator), story.js (globe story), offices.js. All deferred, no libraries'],
 [c('inc/templates.php'), 'Shortcodes: forms, posts, resources, TOC, byline, Wistia, cookie settings'],
 [c('inc/title-case.php'), 'Title Case for headings on the rendered page (nothing rewritten in the database)'],
 [c('inc/breadcrumbs.php'), 'Visible breadcrumbs on nested pages'],
 [c('inc/offices.php'), 'Office finder without a map library'],
 [c('inc/performance.php'), 'Video preload and logo loading fixes'],
 [c('inc/review-mode.php'), 'Content review mode for approvers'],
 [c('inc/askai.php'), 'Ask AI widget loader'],
 [c('functions.php'), 'Loads the above, registers pattern categories, block styles, the announcement ticker and the calculator'],
])}
<h3>Switches (no theme release needed)</h3>
{table(['Switch', 'How', 'Effect'], [
 ['Ask AI widget off', c("define( 'KALERIS_ASKAI_OFF', true );") + ' in wp-config.php', 'Stops the widget loading'],
 ['Breadcrumbs off', c("add_filter( 'kaleris_breadcrumbs', '__return_false' );"), 'Hides visible breadcrumbs'],
 ['Review mode on', c('terminus wp kaleris2.siterevamp -- option update kaleris_review_mode 1'), 'Shows migrated copy exactly as typed, hides template-added sections'],
 ['Review mode off', c('terminus wp kaleris2.siterevamp -- option delete kaleris_review_mode'), 'Back to normal'],
])}
{note('warn', 'Ask AI widget', 'The theme loads the Ask AI widget on every public page, and it still needs IT approval. Until IT approves, set KALERIS_ASKAI_OFF on Live.')}
""")

sec('Theme and plugins', 'theme-use', 'Use the theme in the editor', ul([
 '<strong>Pages:</strong> pick the template in the page sidebar (Template), then build with patterns: + → Patterns → Kaleris · Heroes, Sections, CTAs and forms, Full pages.',
 '<strong>Looks:</strong> select a section group → Styles → Kaleris section · White / Grey / Grid texture / Navy band. Buttons: Fill, Outline, Navy, Ghost. Paragraphs: Eyebrow, Lead.',
 '<strong>Header, footer and templates:</strong> Appearance → Editor. Edits made there are saved in the database and <em>override the theme files</em>. After a theme update, a template edited in the Site Editor will not change; use the template’s menu → Reset to get the theme version back.',
 '<strong>Don’t:</strong> type raw colours or pixel sizes (use the tokens), add Custom HTML for tracking (use GTM and kaleris-core), or install page builders on new pages.',
]))

sec('Theme and plugins', 'theme-update', 'Update the theme', f"""
{steps([
 '<strong>Branch:</strong> make the change in the repo on a branch. Design changes go in theme.json first; CSS only for what tokens can’t do.',
 '<strong>Version:</strong> bump ' + c('Version:') + ' in style.css (for example 1.5.13 → 1.5.14). The version also busts the browser cache for CSS and JS.',
 '<strong>Package:</strong> zip the folder so the zip contains ' + c('kaleris-blocks/') + ' at its root (the folder name must stay kaleris-blocks).',
 '<strong>Install on siterevamp:</strong> the multidev must be in SFTP mode. Appearance → Themes → Add New → Upload → choose the zip → <em>Replace current with uploaded</em>. Then commit the change in the Pantheon dashboard (or push the branch with Git).',
 '<strong>Clear caches:</strong> Pantheon dashboard → Clear Caches; hard-refresh the browser.',
 '<strong>Test:</strong> desktop and mobile on every template the change touches; for tracking-related changes, GTM Preview.',
 '<strong>Promote:</strong> Live code is read-only on Pantheon. Code reaches Live only through Dev → Test → Live deploys. Never upload a theme on Live.',
 '<strong>Record:</strong> merge the branch, tag the version and add a line to the change log in the repo.',
])}
{note('rule', 'Rollback', 'Keep the previous zip. To roll back, upload it the same way, or revert the commit and redeploy.')}
""")

sec('Theme and plugins', 'core-plugin', 'kaleris-core (must-use plugin)', f"""
<p><strong>kaleris-core 1.1.0</strong>: the tracking layer (page context, events, idle GTM loading, Gravity Forms events) and the lead dialog (exit offer; next, the calculator savings review). Must-use plugins are always on and can’t be switched off in the admin by accident.</p>
{table(['File', 'Purpose'], [
 [c('mu-plugins/kaleris-core.php'), 'Loader and version (KALERIS_CORE_VERSION)'],
 [c('mu-plugins/kaleris-core/tracking.php'), 'Page context, GTM loader, consent defaults, Gravity Forms hook'],
 [c('mu-plugins/kaleris-core/track.js'), 'Readable source of the tracker'],
 [c('mu-plugins/kaleris-core/track.min.js'), 'What the site loads (about 2.9 KB)'],
 [c('mu-plugins/kaleris-core/lead-dialog.php'), 'Lead dialog settings, offers by URL, exclusions (off until configured)'],
 [c('mu-plugins/kaleris-core/lead.js / lead.min.js / lead.css'), 'Dialog, triggers, HubSpot submit, Chili Piper hand-off (about 3.3 KB gzipped, eligible pages only)'],
 [c('mu-plugins/kaleris-core/README.md'), 'Install notes, events, lead dialog set-up'],
])}
<h3>Settings</h3>
{table(['Setting', 'Where', 'Effect'], [
 [c("define( 'KALERIS_GTM_ID', 'GTM-T22BZJK3' );"), 'wp-config.php', 'Loads GTM after the page is idle; remove the WPCode GTM snippet when you set it'],
 [c("define( 'KALERIS_CONSENT_DEFAULT', 'denied' );"), 'wp-config.php', 'Consent Mode defaults before GTM (only after Legal decides)'],
 [c("add_filter( 'kaleris_page_context', … )"), 'Theme or plugin code', 'Change page_type for a page'],
 [c("define( 'KALERIS_LEAD_DIALOG', true );") + ' + ' + c('KALERIS_EXIT_FORM_GUID') + ' + ' + c('KALERIS_EXIT_ROUTER'), 'wp-config.php', 'Switch the exit offer on (see Exit offer)'],
 [c('kaleris_lead_offers / kaleris_lead_excluded / kaleris_lead_settings'), 'Filters', 'Offer wording and URL matches, excluded pages, timing and hold-out'],
])}
<h3>Update it</h3>
{steps([
 'Edit ' + c('track.js') + ' or ' + c('lead.js') + ' (never the .min files by hand), then rebuild: ' + c('npx terser track.js -c -m --format ascii_only=true -o track.min.js') + ' (same for lead.js).',
 'Bump the version in ' + c('kaleris-core.php') + ' (both the header and KALERIS_CORE_VERSION) so browsers fetch the new script.',
 'Add or change the event in the tracking plan first; keep the README event table in step.',
 'Deploy by SFTP or Git to ' + c('wp-content/mu-plugins/') + ' on siterevamp (must-use plugins can’t be uploaded from the Plugins screen), commit, test with GTM Preview, then promote Dev → Test → Live.',
])}
""")

sec('Theme and plugins', 'migrate-plugin', 'kaleris-migrate plugin', f"""
<p><strong>kaleris-migrate 0.18.5</strong>: the one-off migration toolkit: Elementor → blocks conversion, Figma page rebuilds (<em>Tools → Kaleris page builds</em>), content audits, blog clean-up and rollback. Commands are in the Migration toolkit section.</p>
{ul(['<strong>Update:</strong> Plugins → Add New → Upload the new zip → Replace current with uploaded (siterevamp, SFTP mode), then commit.',
     '<strong>Before any bulk run:</strong> back up the database and dry-run first.',
     '<strong>After launch:</strong> keep it active through the rollback window (backups it made are stored per page). Once no rollback is needed, deactivate and remove it to keep the stack lean.'])}
""")

PLUGINS = [
 ('Gravity Forms', 'Contact page form (/contact/) with Chili Piper', 'Active', 'Highest-intent form. Plan: move to a HubSpot form so one tool feeds Salesforce'),
 ('Yoast SEO', 'Titles, meta descriptions, canonicals, schema graph, sitemap', 'Active', 'Its meta description is the fallback for [kaleris_dek]. SEO changes wait for the SEMrush audit'),
 ('Redirection', '301 redirects for changed URLs', 'Active / launch', 'Old→new URL map goes in before launch; check that tagged URLs keep their tags'),
 ('WPCode', 'Code snippets, currently including the GTM snippet', 'Being reduced', 'Remove the GTM snippet when KALERIS_GTM_ID is set; audit the rest and move anything needed into kaleris-core'),
 ('HubSpot (leadin)', 'Legacy HubSpot form blocks; may also load the tracking code', 'Review', 'Forms now use [kaleris_hubspot_form]. Make sure the HubSpot tracking code loads exactly once (GTM or plugin, not both)'),
 ('Elementor + Elementor Pro', 'Legacy page builder; Elementor landing pages (e.g. IDC)', 'Legacy', 'Keep while any page uses it; converted pages keep _elementor_data for rollback. Element Custom CSS needs Pro'),
 ('Object cache (Redis)', 'Pantheon Redis object cache', 'Confirm', 'Check it is on: terminus redis:info'),
]
sec('Theme and plugins', 'plugins', 'Third-party plugins', f"""
<p>Plugins this documentation knows about from the build. Confirm against the live list and update this table: {c('terminus wp kaleris2.siterevamp -- plugin list --format=csv > plugins.csv')}.</p>
{table(['Plugin', 'Used for', 'Status', 'Notes'], [[f'<strong>{E(a)}</strong>', E(b), E(st), E(n)] for a, b, st, n in PLUGINS])}
<h3>Not plugins (scripts the theme loads only where needed)</h3>
{table(['Script', 'Loaded when'], [
 ['HubSpot forms embed', 'A page has [kaleris_hubspot_form]'],
 ['Chili Piper Concierge', 'A form has a router (and, for the calculator, only after opt-in)'],
 ['Wistia', 'A page has [kaleris_wistia]'],
 ['Pardot form iframe', 'A page has [kaleris_form] (legacy, being reviewed)'],
 ['Ask AI widget', 'Every public page unless KALERIS_ASKAI_OFF (IT approval pending)'],
 ['GTM and everything inside it', 'After the page is idle, via kaleris-core'],
])}
""")

sec('Theme and plugins', 'plugin-rules', 'Plugin and update rules', ul([
 '<strong>Fewer is better.</strong> Before adding a plugin, check whether a pattern, a shortcode or a few lines in kaleris-core do the job. Every plugin adds weight, updates and risk.',
 '<strong>Approval:</strong> a new plugin needs IT approval (security) and, if paid, a line in the Vendor &amp; License Audit.',
 '<strong>Updates:</strong> once a month (security updates as soon as released), always on siterevamp or Dev first, then Test, then Live. Never update on Live.',
 '<strong>After each update:</strong> check forms (submit a test), GTM Preview on two templates, and one page per template.',
 '<strong>Record</strong> plugin versions in the repo with each release (the plugin list command above).',
]))

# ───────────────────────── LANDING PAGES
sec('Landing pages', 'new-landing', 'Build a new landing page', f'''
{steps([
 '<strong>Brief:</strong> one goal, one audience, one primary CTA. Get the copy approved first (Product Marketing; IDC Permissions if it mentions IDC).',
 '<strong>Campaign first:</strong> create the Salesforce campaign and the HubSpot campaign, and write the tagged links (see Campaign naming). No campaign ID, no launch.',
 '<strong>Page:</strong> Pages → Add New → Template <em>Landing page</em>. Insert a hero (Split-CTA or Split-Form), then sections from the pattern library.',
 '<strong>Form:</strong> use ' + c('[kaleris_hubspot_form]') + ' with the campaign ID, and a Chili Piper router if the goal is a meeting.',
 '<strong>Name the CTAs:</strong> give each button a ' + c('cta-…') + ' class.',
 '<strong>Check:</strong> one H1, headings in order, alt text, mobile layout, PageSpeed 95+ target.',
 '<strong>Track:</strong> GTM Preview shows page context, cta_click and form_submit (with the campaign ID). Submit a test lead and find it in Salesforce in the campaign.',
 '<strong>Publish</strong> on siterevamp, review, then promote. Add the page to the Forms &amp; campaigns tab.',
])}''')

sec('Landing pages', 'elementor', 'Elementor landing pages (agenda / solution style)', f'''
<p>Some campaign pages are built as Elementor templates in the Live solution-page style (Open Sans, Navy #001C38, Green #00AB5A, rounded cards). They import as JSON.</p>
{steps([
 'Templates → Saved Templates → Import Templates → choose the ' + c('.json') + ' file.',
 'Create the page, open it with Elementor, folder icon → My Templates → Insert.',
 'Replace any empty button links (for example the excerpt URL) before publishing.',
 'Textures and accents use each section\'s Advanced → Custom CSS (Elementor Pro). Without Pro they simply don\'t show.',
])}
<h3>Typography used</h3>
{table(['Role', 'Size / weight / line height'], [
 ['H1', '48 / 700 / 1.15 (mobile 32)'], ['H2', '36 / 700 / 1.2 (mobile 28)'], ['H3', '22–24 / 700 / 1.3'],
 ['Lead', '18 / 400 / 1.6, max 680px wide'], ['Body', '16 / 400 / 1.6'], ['Eyebrow', '13 / 700, capitals, letter-spacing 1.5px (paragraph, not a heading)'],
 ['Spacing', '8-point steps: 8/12/16/24/32/48/64/96; sections 96px desktop, 64px mobile'],
])}''')

sec('Landing pages', 'idc', 'IDC MarketScape landing page', f'''
{ul([
 'File: ' + c('elementor-idc-marketscape-tms-2026.json') + '. Copy is word-for-word from the messaging guide; extra lines are on the PMM review list.',
 'Use "included in the IDC MarketScape". Never "leader", "top-ranked", rankings, "global/worldwide" (except in the report title), agentic AI, the 90% statistic, or the MarketScape chart.',
 'Every excerpt button has the class ' + c('idc-excerpt-cta') + ': the tracking layer sends ' + c('asset_download') + ' with ' + c('asset_type=idc_excerpt') + '.',
 'Excerpt licence expires <strong>November 4, 2027</strong>: the note has the class ' + c('idc-license-note') + '. Take the page down or renew before then.',
 'All copy and graphics go to permissions@idc.com before publishing. The required IDC attribution line is still to come from IDC.',
])}''')

# ───────────────────────── FORMS
fc = {}
for r in forms: fc[r[3]] = fc.get(r[3], 0) + 1
sec('Forms and lead flow', 'forms', 'Forms and lead flow', f'''
<div class="flow"><span>Visitor</span><span>Form (HubSpot / Gravity)</span><span>HubSpot contact</span><span>Salesforce lead + campaign</span><span>Chili Piper meeting</span><span>BDR</span><span>Opportunity</span></div>
{table(['Tool', 'Where', 'Status'], [
 ['HubSpot forms (' + c('[kaleris_hubspot_form]') + ')', 'Product, industry and blog pages', 'Standard. Every form needs its own Salesforce campaign ID'],
 ['Gravity Forms + Chili Piper', c('/contact/'), 'Highest-intent form. Must pass the HubSpot cookie and campaign tags'],
 ['Pardot (' + c('[kaleris_form]') + ')', 'TMS (19600), Enterprise Rail (12156), 12642', 'Decision pending: keep or move to HubSpot'],
 ['HubSpot Forms API', 'Calculator lead pop-ups', 'Being built (Launch Ticket #9)'],
])}
{note('warn', 'Campaign IDs today', f'Of {len(forms)} forms, {fc.get("Shared ID",0)} share one catch-all campaign (701Qp00000ejNsiIAE) and {fc.get("None",0)} pass none. Salesforce can\'t tell which content produced a deal until each has its own campaign. Live list: ' + link(TRACKING_PLAN, 'Forms & campaigns tab') + '.')}
<h3>Form checklist</h3>
{ul(['Salesforce campaign ID set on the shortcode.', 'Chili Piper router set if the goal is a meeting.', 'Thank-you state tested.', 'A test submission appears in HubSpot with the right original source and in Salesforce in the right campaign.', 'Row added to the Forms &amp; campaigns tab.'])}''')


sec('Forms and lead flow', 'calculator', 'Calculator lead flow (savings review)', f"""
<p>How a calculator visitor becomes a BDR conversation with their numbers attached. Built for the EVP benchmark calculator ({c('[kaleris_calculator type="evp"]')}); every future calculator uses the same flow. Status: <strong>designed, not built</strong> (Launch Ticket #9).</p>
<div class="flow"><span>Visitor</span><span>6sense: company from IP (with consent)</span><span>Calculator results</span><span>"Review my savings" opt-in</span><span>HubSpot contact + report</span><span>Chili Piper booking</span><span>Salesforce lead → BDR</span></div>
{note('rule', 'What 6sense can and can’t know', '6sense resolves the visitor’s IP address to a <em>company</em> (name, industry, size, buying stage). It never identifies the person. The person is only known when they opt in. 6sense runs only after marketing consent in the cookie banner; without it the flow still works from the form fields.')}
<h3>Step by step</h3>
{steps([
 '<strong>Account, anonymously:</strong> after consent, GTM loads the 6sense WebTag. When 6sense returns company details, kaleris-core sends ' + c('account_identified') + ' (segment, buying stage, industry; no company name to GA4) and keeps the details in memory for step 4. Nothing is stored in a cookie by Kaleris.',
 '<strong>Calculator use:</strong> ' + c('calculator_start') + ' on the first input; ' + c('calculator_complete') + ' once the results settle (1.5 s after the last change, once per distinct result, not on every keystroke).',
 '<strong>Opt-in:</strong> under the results, the button <em>Review my savings with a specialist</em> (' + c('cta-calculator-review') + ') opens an accessible dialog and sends ' + c('calculator_review_open') + '. The dialog repeats their results so they see exactly what will be shared.',
 '<strong>Form:</strong> first name, last name, work email (free email domains refused), company (prefilled from 6sense when known, editable), and a required checkbox: <em>Have a Kaleris specialist review these results with me</em>, with the privacy policy link.',
 '<strong>HubSpot first:</strong> the dialog posts to the HubSpot Forms API (no embed script) with the fields below, the HubSpot cookie (so the visit history joins the contact) and the consent text. On success it sends ' + c('calculator_lead') + ' (GA4 key event). On failure it says so and keeps their entries for a retry; it never shows a false success.',
 '<strong>Chili Piper next:</strong> Chili Piper’s script loads only now, and its custom-form submit passes the same lead (name, email, company, calculator summary) to the new router ' + c('calculator-review') + '. The scheduler opens inside the dialog; a booking sends ' + c('meeting_booked') + ' (router calculator-review) and writes the meeting, with the summary, to Salesforce.',
 '<strong>Salesforce:</strong> the HubSpot form adds the contact to the calculator campaign; the sync creates or updates the lead with the calculator and 6sense fields; Lead Source = Web, Lead Source Detail = Calculator – EVP.',
 '<strong>No booking?</strong> The lead still lands; assignment gives it to the routed BDR with a same-day task: "Review savings report".',
 '<strong>The BDR sees:</strong> savings, score and OTIF; the four inputs; a link that reopens the calculator with their inputs; the 6sense account and buying stage; pages viewed (HubSpot timeline); and the meeting if booked.',
])}
<h3>Data map</h3>
{table(['Data', 'Captured by', 'HubSpot property', 'Salesforce lead', 'Chili Piper', 'GA4'], [
 ['Name, work email, company', 'Dialog form', 'firstname, lastname, email, company', 'Standard fields', 'Yes (lead)', 'No'],
 ['Opt-in consent', 'Required checkbox', 'Consent record (legal consent options)', 'Consent fields', '—', 'No'],
 ['Calculator type', 'Hidden', 'calculator_type', 'Calculator_Type__c', 'Yes (routing)', 'calculator'],
 ['Inputs (volume, exception rate, inquiries, hours)', 'Hidden, as readable text', 'calculator_inputs', 'Calculator_Inputs__c (long text)', 'In meeting notes', 'No'],
 ['Results (savings, score, OTIF uplift)', 'Hidden', 'calculator_savings, calculator_score, calculator_otif', 'Matching __c fields', 'In meeting notes', 'savings'],
 ['Report link', 'Built from inputs only (no personal data in the URL)', 'calculator_report_url', 'Calculator_Report_URL__c', 'In meeting notes', 'No'],
 ['6sense account (company, industry, size, segment, buying stage)', '6sense WebTag', 'sixsense_company, sixsense_industry, sixsense_segment, sixsense_buying_stage', 'Matching fields (6sense also writes its own account fields)', 'Yes (routing)', 'segment, buying_stage only'],
 ['Source', 'HubSpot cookie, UTM tags, page', 'Original source; utm_source, utm_campaign; first page', 'UTM_Source__c, UTM_Campaign__c, First_Touch_Page__c', '—', 'page_type'],
 ['Lead source', 'HubSpot workflow', 'lead_source_detail = Calculator – EVP', 'Lead Source = Web; Lead Source Detail', '—', '—'],
])}
<h3>Routing (router calculator-review)</h3>
{ul(['Existing account owner in Salesforce wins.',
     'Otherwise by 6sense segment or industry: ports, terminals and ocean → Marine/TOS round robin (Javi, Ale, Faye); shippers, rail, yard and logistics → Inland (Amanda, Noah).',
     'Unknown company → Inland by default (the EVP calculator is a shipper tool); BDR reassigns if needed.'])}
<h3>Build checklist</h3>
{table(['Who', 'Task'], [
 ['Web (theme + kaleris-core)', 'Review button opening the shared lead dialog (' + c('kalLeadDialog.open') + ', already in kaleris-core 1.1.0); Forms API submit; Chili Piper loaded on opt-in; report link; debounced calculator_complete; account_identified from 6sense'],
 ['HubSpot admin', 'One form "Calculator · savings review" with the hidden properties above; Salesforce campaign set on the form; workflow for lead source detail'],
 ['Salesforce Ops (Nigel)', 'Calculator and 6sense fields on Lead/Contact; mapping from HubSpot; assignment + same-day task'],
 ['Chili Piper admin', 'Router calculator-review with the rules above; turn off lead creation for this router (HubSpot creates the lead) to avoid duplicates'],
 ['6sense', 'Confirm the company-details callback and that our licence includes it; WebTag in GTM under marketing consent (IT approval)'],
 ['Security / Legal', 'Consent wording and cookie category for 6sense'],
])}
""")

OFFERS = [('Terminal operating system (TOS)', 'TOS pages, N4, Advanced Optimization, Ports & Terminals', 'your terminal', 'Marine/TOS'),
          ('Carrier & vessel (CVS)', 'Carrier & vessel solutions, CVS pages, Ocean Carriers', 'your fleet', 'Marine/TOS'),
          ('Yard management (YMS)', 'Yard management, Yard Intelligence Suite, PINC, YMS-Rail', 'your yard', 'Inland'),
          ('Transportation management (TMS)', 'TMS pages, Prospero, Execution Visibility Platform, ColdLink', 'your transportation operation', 'Inland'),
          ('Rail', 'Rail TMS, Enterprise Rail Management, railcar maintenance', 'your rail operation', 'Inland'),
          ('Maintenance & repair (MRO)', 'MRO and chassis/container maintenance', 'your maintenance and repair operation', 'Inland'),
          ('Shipper industries', 'Automotive, Consumer Goods, Energy/Chemicals/Mining, Food + Beverage, Retail, Shippers & 3PLs', 'your supply chain', 'Inland'),
          ('Default', 'Every other eligible page (home, resources, blog, company)', 'your operation', 'Inland')]
sec('Forms and lead flow', 'exit-offer', 'Exit offer: Solutions Architect assessment', f"""
<p>A pop-up tailored to the product or industry of the page, shown once as the visitor is about to leave. It collects a short form, sends it to HubSpot, then Chili Piper qualifies the visitor (using 6sense data) and opens the right BDR or Solutions Architect’s calendar inside the pop-up, the same booking experience as the Contact page. Status: <strong>built into kaleris-core 1.1.0, switched off</strong> until the HubSpot form, the Chili Piper router and approved wording exist.</p>
<div class="flow"><span>Leaving the page</span><span>Tailored offer</span><span>Short form</span><span>HubSpot contact + campaign</span><span>Chili Piper qualifies (6sense)</span><span>Booked with BDR / SA</span><span>Salesforce</span></div>
<h3>When it shows</h3>
{table(['Device', 'Trigger'], [
 ['Desktop', 'Exit intent (pointer leaves toward the tabs or close button) after 25 seconds on the page or 40% scrolled'],
 ['Phone and tablet', 'A small teaser slides up after 60% scrolled; the form opens only when tapped (no full-screen pop-up on mobile)'],
])}
{ul(['Once per session; not again for 7 days after a dismissal; never after any form submission or booking.',
     'Never on Contact, Login, Privacy, Cookie, Compliance, Careers, Support or thank-you pages, nor on search and 404 pages.',
     '10% of browsers are a hold-out and never see it, so RevOps can measure the pipeline it really adds.',
     'Accessible: keyboard focus stays inside, Esc closes, visible close button, respects reduced motion.'])}
<h3>Offers (draft wording, Product Marketing to approve)</h3>
<p>Headline pattern: <em>See what Kaleris could save {{area}}</em>. Body: <em>Get a cost-savings assessment for {{area}} with a Kaleris Solutions Architect.</em> Button: <em>Book my assessment</em>. Matched by URL; the most specific match wins.</p>
{table(['Offer', 'Pages', '{area}', 'Team'], [[E(a), E(b), E(c), E(d)] for a, b, c, d in OFFERS])}
{note('tip', 'Promise only what the call delivers', 'Outside the calculator there is no instant report, so the wording offers an assessment with a Solutions Architect rather than a ready-made report.')}
<h3>6sense</h3>
{ul(['After marketing consent, a GTM tag passes 6sense company details to the page with ' + c('window.kalSetAccount({ company, domain, industry, employee_range, segment, buying_stage })') + '. Details stay in memory only.',
     'When the company is known, the form skips Company and Role.',
     'On general and industry pages, the offer switches to the visitor’s world (terminal, fleet or rail). Product pages keep their own offer.',
     '6sense fields are sent to HubSpot and Chili Piper for qualification and routing. Salesforce should take firmographics from 6sense’s own integration as the trusted version.'])}
<h3>Qualification and routing (Chili Piper router exit-offer)</h3>
{ul(['Rules on the passed fields: segment, employee range, buying stage, country and offer team (set with sales leadership).',
     'Qualified: the scheduler opens inside the pop-up. Existing account owner first; otherwise Marine/TOS (Javi, Ale, Faye) or Inland (Amanda, Noah).',
     'Not qualified, closed without booking, or Chili Piper unavailable: a thank-you message; the lead still lands in HubSpot and Salesforce for nurture or a BDR task.'])}
<h3>Set up and switch on</h3>
{table(['Who', 'Task'], [
 ['HubSpot admin', 'Form "Exit offer · SA review" with fields: firstname, lastname, email, company, jobtitle (visible) and kal_offer_id, kal_offer_team, page_type, sixsense_company, sixsense_domain, sixsense_industry, sixsense_employee_range, sixsense_segment, sixsense_buying_stage (hidden). Salesforce campaign on the form; nurture workflow for unbooked leads'],
 ['Chili Piper admin', 'Router exit-offer with qualification rules and both round robins; lead keys FirstName, LastName, Email, Company, Title, OfferId, OfferTeam, Industry, EmployeeRange, Segment, BuyingStage; lead creation off (HubSpot creates the lead). Confirm option names with the Chili Piper CSM'],
 ['Salesforce Ops (Nigel)', 'Offer and 6sense fields, assignment, same-day task for unbooked leads'],
 ['Product Marketing', 'Approve the offer wording (change it with the kaleris_lead_offers filter)'],
 ['IT / Legal', '6sense tag and consent wording'],
 ['Web', 'Add to wp-config.php: ' + c("define( 'KALERIS_LEAD_DIALOG', true );") + ', ' + c("define( 'KALERIS_EXIT_FORM_GUID', '…' );") + ', ' + c("define( 'KALERIS_EXIT_ROUTER', 'exit-offer' );")],
])}
<p><strong>Preview before launch:</strong> logged in as an editor, open any page with {c('?kal_offer=preview')}. It shows immediately and sends nothing until the form ID is set. <strong>Rollout:</strong> desktop on TOS, YMS and TMS/rail first; review after two weeks against the hold-out; then industries and mobile.</p>
""")
# ───────────────────────── TRACKING
EV = [
 ('form_submit', 'Conversion', 'A HubSpot form succeeds, the Gravity contact form confirms, or the exit offer is accepted by HubSpot', 'form_tool, form_id, form_name, sfdc_campaign_id, offer_id', 'kaleris-core'),
 ('meeting_booked', 'Conversion', 'Chili Piper confirms a booking', 'meeting_source, router, form_id', 'kaleris-core + theme'),
 ('calculator_lead', 'Conversion', 'Savings-review opt-in accepted by HubSpot', 'calculator, savings, score, form_id', 'Calculator flow (to build)'),
 ('exit_offer_view', 'Intent', 'Exit offer shown', 'offer_id, team', 'kaleris-core lead dialog'),
 ('exit_offer_expand / exit_offer_dismiss', 'Micro', 'Mobile teaser opened / offer closed', 'offer_id, how', 'kaleris-core lead dialog'),
 ('exit_offer_holdout', 'System', 'Visitor in the 10% hold-out reached the trigger (not shown)', 'offer_id', 'kaleris-core lead dialog'),
 ('exit_offer_no_booking', 'Intent', 'Form sent but no meeting booked', 'offer_id', 'kaleris-core lead dialog'),
 ('calculator_review_open', 'Intent', '"Review my savings" dialog opened', 'calculator, savings', 'Calculator flow (to build)'),
 ('account_identified', 'Account', '6sense returned company details (after consent)', 'sixsense_segment, buying_stage, industry', 'kaleris-core + 6sense (to build)'),
 ('asset_download', 'Intent', 'PDF link or anything inside .idc-excerpt-cta', 'asset_id, asset_type, asset_url, cta_text', 'kaleris-core'),
 ('cta_click', 'Intent', 'Any button or CTA', 'cta_id, cta_text, cta_url, section', 'kaleris-core'),
 ('contact_click', 'Intent', 'tel: or mailto: link', 'link_type, link_url', 'kaleris-core'),
 ('calculator_start / calculator_complete', 'Intent', 'Calculator used / result shown', 'calculator, savings', 'Theme'),
 ('faq_expand', 'Micro', 'FAQ item opened', 'question', 'kaleris-core'),
 ('video_progress', 'Micro', 'Wistia 25/50/75/100 %', 'video_id, video_title, percent', 'kaleris-core'),
 ('video_play', 'Micro', 'Video starts', 'video_id', 'Theme'),
 ('nav_open / nav_click', 'Micro', 'Mega menu', 'nav_menu, nav_text, nav_url', 'Theme'),
 ('announcement_click', 'Micro', 'Header ticker', 'announcement_title, announcement_url', 'Theme'),
 ('hero_slide / tab_select', 'Micro', 'Homepage hero / tabs', 'slide_index, tab_label', 'Theme'),
 ('consent_update', 'System', 'HubSpot cookie banner choice', 'consent_analytics, consent_ads', 'kaleris-core'),
]
sec('Tracking and GTM', 'tracking', 'How tracking works', f'''
<div class="flow"><span>Page (theme + kaleris-core)</span><span>dataLayer</span><span>Google Tag Manager</span><span>GA4 · HubSpot · Lead Forensics</span><span>BigQuery</span></div>
{ul([
 '<strong>The site describes, GTM decides.</strong> Pages only push named events into the dataLayer; GTM decides which tools receive them. No vendor code is added to pages for tracking.',
 '<strong>Page context first:</strong> every page pushes ' + c('page_type') + ' (home, solution, product, industry, resource, blog, contact, legal, company), ' + c('page_template') + ' and ' + c('content_type') + ' before any tag runs.',
 '<strong>Lightweight:</strong> the tracker is one 2.9 KB script with no libraries, deferred. GTM loads after the page has loaded and the browser is idle, or on the first tap, key or scroll. Events from before GTM loads wait in the dataLayer and are not lost.',
])}
{note('rule', 'Do not delay GTM until interaction only', 'Waiting for a click would drop every visitor who reads and leaves, and Lead Forensics would miss them. Idle loading keeps the speed gain without losing data.')}''')

sec('Tracking and GTM', 'health', 'Event health (daily)', f"""
<p>Every morning a GitHub job asks GA4 for yesterday’s counts and compares them with the previous 7 days, so broken tracking shows up the next day, not weeks later in a pipeline report. Counts only, no personal data.</p>
<div id="kal-health" class="health" aria-live="polite"><p class="health__empty">Live numbers appear here on the GitHub-hosted docs once the daily job is set up (steps below).</p></div>
<h3>What the statuses mean</h3>
{table(['Status', 'Meaning', 'Do'], [
 ['<span class="st st--ok">OK</span>', 'Firing as expected', 'Nothing'],
 ['<span class="st st--bad">Zero</span>', 'An important event fired 0 times yesterday', 'Check it the same day: GTM Preview on the page, then the plugin or form behind it'],
 ['<span class="st st--bad">Dropped</span>', 'Less than half its 7-day average', 'Look for a release, a broken form or a consent change'],
 ['<span class="st">Waiting for launch</span>', 'Not expected to fire until its start date', 'Nothing'],
 ['<span class="st">Not switched on</span>', 'Built but turned off (exit offer, calculator flow, 6sense)', 'Set its start date in build/source/events.json when it goes live'],
])}
<h3>Set it up (once)</h3>
{steps(['<strong>IT / Google Cloud:</strong> create a project, turn on the <em>Google Analytics Data API</em>, and create a service account. Download its JSON key and hand it over securely.',
        '<strong>GA4 admin:</strong> Admin → Property access management → add the service account’s email as <strong>Viewer</strong>. Note the numeric <strong>Property ID</strong> (Admin → Property details), not the G- ID.',
        '<strong>GA4 admin:</strong> register ' + c('offer_id') + ' as an event-scoped custom dimension (needed for the offer table).',
        '<strong>GitHub:</strong> in the docs repo, Settings → Secrets and variables → Actions → add ' + c('GA4_PROPERTY_ID') + ' and ' + c('GA4_CREDENTIALS') + ' (paste the whole JSON key). Never commit the key.',
        '<strong>Run it:</strong> Actions → Daily metrics → Run workflow. It then runs every day at about 6:00 am Eastern and commits ' + c('metrics.json') + '.',
        '<strong>Keep the watch list current:</strong> ' + c('build/source/events.json') + ' lists every event, the date it should start firing and whether a zero day is a problem. Update it with the tracking plan.'])}
{note('rule', 'Numbers are GA4’s view', 'With consent mode some figures are modelled, and very small counts may be withheld. Use this for tracking health; pipeline and revenue come from Salesforce and the Looker Studio dashboard.')}
""")

CJSON = json.dumps(campaigns, ensure_ascii=False).replace('</', '<\\/')
sec('Tracking and GTM', 'campaigns', 'Campaign timeline', f"""
<p>Every campaign, labelled by status, with its pieces in a timeline tree. Dates come from {c('build/source/campaigns.json')}; once the daily job runs, each campaign also shows visits and conversions from GA4 (matched on its {c('utm_campaign')}).</p>
<div id="kal-campaigns" class="ctl" aria-live="polite"></div>
<script type="application/json" id="kal-campaigns-data">{CJSON}</script>
<h3>Add or update a campaign</h3>
{steps(['Create the Salesforce campaign and agree the link tag (see Campaign and tag naming).',
        'Add the campaign to ' + c('build/source/campaigns.json') + ': name, owner, Salesforce campaign ID, utm_campaign, start and end, and its items. An item takes a fixed ' + c('date') + ' or an ' + c('offset') + ' in days after the start, so a campaign can be planned before its launch date is known.',
        'Open a pull request; on merge the docs rebuild. Statuses (Active, Planned, Not scheduled, Ended) update by themselves from the dates.'])}
""")

sec('Tracking and GTM', 'events', 'Event dictionary', f'''
<p>The full plan, with launch status and who uses each event: {link(TRACKING_PLAN, 'Launch events tab')}.</p>
{table(['Event', 'Tier', 'Fires when', 'Properties', 'Sent by'], [[c(a), E(b), E(d), E(p), E(s)] for a, b, d, p, s in EV])}
<h3>Naming rules</h3>
{ul(['Event names: lowercase, words joined by underscores, object then action (' + c('form_submit') + ', ' + c('asset_download') + ').',
     'Reuse existing properties before adding new ones; every event carries ' + c('page_type') + '.',
     'Never send personal data (names, personal emails, phone numbers typed by visitors) to GA4.',
     'A new event needs a row in the tracking plan before it ships.'])}''')

sec('Tracking and GTM', 'kaleris-core', 'Install the tracking layer (kaleris-core)', f'''
{steps([
 'Unzip ' + c('kaleris-core-mu-plugin.zip') + ' (1.1.0)' + ' into ' + c('wp-content/mu-plugins/') + ' on siterevamp (it must contain ' + c('kaleris-core.php') + ' and the ' + c('kaleris-core/') + ' folder).',
 'Install theme 1.5.13 (forms carry their form and campaign IDs; Chili Piper reports bookings).',
 'Optional, recommended: in ' + c('wp-config.php') + ' add ' + c("define( 'KALERIS_GTM_ID', 'GTM-T22BZJK3' );") + ', then remove the GTM snippet from WPCode the same day.',
 'Optional, after Legal decides: ' + c("define( 'KALERIS_CONSENT_DEFAULT', 'denied' );") + ' sets Consent Mode defaults before GTM.',
 'Check: open any page, run ' + c('dataLayer') + ' in the browser console and confirm the page_type entry.',
])}
<h3>Send an event from your own script</h3>
{code("window.kalTrack && kalTrack('calculator_lead', { calculator: 'evp', savings: 120000, form_id: '…' });")}
<h3>Override page_type for one page</h3>
{code("add_filter( 'kaleris_page_context', function ( $c ) {\n  return is_page( 'idc-marketscape-tms-2026' ) ? array_merge( $c, [ 'page_type' => 'campaign' ] ) : $c;\n} );")}''')

sec('Tracking and GTM', 'gtm', 'GTM container setup', f'''
{steps([
 'GTM → Admin → Import Container → choose ' + c('gtm-kaleris-tracking-layer.json') + ', workspace "Kaleris tracking", option <strong>Merge → Rename conflicting tags</strong>.',
 'Open the variable <em>GA4 Measurement ID</em>: it is pre-filled with G-RKPY3KY1Y4. Confirm it is the live property.',
 'In your existing Google tag (GA4 configuration), add the parameter ' + c('page_type') + ' = ' + c('{{DLV - page_type}}') + ' so page views carry it.',
 'Preview on home, a solution page, contact, a blog post and the IDC page; check each event in GA4 DebugView.',
 'Publish with a version name such as "Kaleris tracking layer 1.0".',
])}
<p>The container adds 2 GA4 event tags (conversion and intent; micro), 2 triggers and 35 variables, in the folder "Kaleris tracking layer". The micro tag can be paused if GA4 volume needs trimming.</p>
<h3>GA4 admin</h3>
{ul(['Admin → Events: mark ' + c('form_submit') + ', ' + c('meeting_booked') + ', ' + c('calculator_lead') + ', ' + c('asset_download') + ' as key events.',
     'Admin → Custom definitions: register event-scoped dimensions for page_type, form_id, sfdc_campaign_id, cta_id, asset_id, asset_type, section, router (parameters are only reportable once registered).',
     'Admin → BigQuery links: turn on the daily export. It only collects from the day it is turned on.',
     'Enhanced measurement: keep page views and scrolls; turn off "file downloads" to avoid double-counting asset_download.'])}''')

sec('Tracking and GTM', 'qa', 'Tracking QA', ul([
 '<strong>GTM Preview (Tag Assistant):</strong> each tag fires once on the right event; nothing from WPCode duplicates it.',
 '<strong>GA4 DebugView:</strong> the event arrives with its parameters.',
 '<strong>Forms:</strong> submit a test lead; check form_submit carries form_id and sfdc_campaign_id; find the lead in HubSpot (original source) and Salesforce (campaign).',
 '<strong>Consent:</strong> accept and reject in the cookie banner; check the consent_update event and that tags respect the choice.',
 '<strong>Speed:</strong> re-run PageSpeed on five templates after any GTM change.',
]))

# ───────────────────────── REVOPS
sec('RevOps for Marketing', 'funnel', 'Funnel and definitions', f'''
{table(['Stage', 'Definition (agree with sales ops)', 'Where it lives'], [
 ['Visitor', 'A session on kaleris.com', 'GA4'],
 ['Known account', 'Visitor company identified by IP', 'Lead Forensics'],
 ['Lead', 'A person who submitted a form or booked a meeting', 'HubSpot → Salesforce lead'],
 ['MQL', 'A lead that meets the fit and engagement threshold', 'HubSpot / Salesforce'],
 ['SQL', 'A lead a BDR has qualified', 'Salesforce lead status'],
 ['Meeting held', 'A booked meeting that took place', 'Chili Piper → Salesforce event'],
 ['Opportunity', 'A qualified deal in the pipeline', 'Salesforce'],
 ['Closed-won', 'Signed revenue', 'Salesforce'],
])}
{note('tip', 'Single source of truth', 'Salesforce is the system of record for leads, campaigns and revenue. HubSpot holds marketing touches; GA4 holds behaviour; BigQuery joins them. Definitions change only with RevOps sign-off.')}''')

sec('RevOps for Marketing', 'naming', 'Campaign and tag naming (proposed)', f'''
<p>Proposed conventions; confirm with RevOps and keep them identical across Salesforce, HubSpot and links.</p>
{table(['Field', 'Format', 'Example'], [
 ['Salesforce campaign', 'YYYY-MM | Channel | Campaign | Asset', '2026-12 | Web | IDC MarketScape TMS | Excerpt'],
 [c('utm_source'), 'Where the click came from, lowercase', 'linkedin, google, newsletter, hubspot-email'],
 [c('utm_medium'), 'The type of channel', 'paid-social, organic-social, email, cpc, referral, event'],
 [c('utm_campaign'), 'yyyy-mm_campaign-slug', '2026-12_idc-marketscape-tms'],
 [c('utm_content'), 'The creative or asset', 'launch-post, rail-post, excerpt-cta'],
])}
<h3>Campaign member statuses (every website campaign)</h3>
<p>Submitted form · Downloaded · Meeting booked · Meeting held</p>''')

sec('RevOps for Marketing', 'handoffs', 'Team handoffs: BDRs, Chili Piper, Salesforce, MarComm', f'''
{table(['Team', 'Gets', 'Rule to agree'], [
 ['BDRs', 'New inbound leads with context (form, page, campaign, calculator savings), routed meetings, visit history on the record, later account intent alerts', 'First-touch time; every lead dispositioned with a reason from a fixed list'],
 ['Chili Piper', 'Routing that matches the live forms; bookings written to Salesforce and sent as meeting_booked', 'Every router maps to a live form; booked, held and no-show sync to Salesforce'],
 ['Salesforce', 'One campaign per form or asset; standard member statuses; source tags on every lead; campaign influence', 'No shared catch-all campaign; contact roles on every opportunity'],
 ['MarComm', 'Conversion by page, CTA, asset and channel; later pipeline per campaign', 'No publish without a campaign ID and tagged links'],
])}
<p>Full detail with triggers and owners: {link(TRACKING_PLAN, 'Team handoffs tab')}.</p>''')

sec('RevOps for Marketing', 'roadmap', 'Roadmap', table(['Phase', 'Dates', 'Milestone'], [
 ['Launch', 'Dec 12 – Dec 18', 'Capture works on launch day; baseline logged; BigQuery export on'],
 ['Days 1–30', 'Dec 19 – Jan 17', 'Every lead carries its source: own campaign per form, tag naming, tags kept in hidden fields, BDR SLA live; forms consolidated'],
 ['Days 31–60', 'Jan 18 – Feb 16', 'One account timeline in BigQuery: GA4, HubSpot, Salesforce and Chili Piper joined; touches stamped with opportunity stage'],
 ['Days 61–90', 'Feb 17 – Mar 18', 'Attribution (campaign influence, stage-based), account intent score in Salesforce, owner alerts, funnel dashboard with cost per opportunity'],
]))


STACK = [
 ('Chili Piper', 'Meeting scheduling and routing (Concierge)',
  'concierge.js loads only on pages with a form that has a router (theme shortcode chilipiper="…"); the /contact/ Gravity form; booking sends meeting_booked to the dataLayer',
  'Meetings and outcomes to Salesforce; routers main-contact-us-20, blog-cta; round robins Inland (Amanda, Noah) and Marine/TOS (Javi, Ale, Faye)',
  'Speed to meeting; meetings booked and held by source and campaign; no-show rate', 'Web Marketing (Delray), admin'),
 ('HubSpot', 'Marketing automation: forms, tracking cookie, cookie banner, email',
  'Forms embed (theme shortcode); tracking code (once, via GTM or plugin); cookie banner (consent_update event); portal 47509316',
  'Contacts with original source sync to Salesforce; sfdcCampaignId adds them to the Salesforce campaign',
  'Form conversion by page; original source; email engagement; MQLs', 'To confirm'),
 ('Salesforce', 'CRM: system of record for leads, campaigns and revenue',
  'No script on the site. Receives leads from HubSpot, meetings from Chili Piper, accounts and intent from 6sense and Lead Forensics',
  'Campaigns (one per form or asset); attribution fields UTM_Source__c, UTM_Campaign__c, First_Touch_Page__c (planned)',
  'Pipeline and closed-won by source, campaign influence, velocity', 'Salesforce Ops (Nigel)'),
 ('SEMrush Enterprise', 'SEO / GEO: site audit, rankings, AI visibility',
  'No script. Crawls the site; audit drives sitemap, redirect and title fixes. SEO/GEO, JSON-LD and llms.txt work waits for its audit',
  'Site health and rankings; organic landing pages tie to pipeline through GA4 and Salesforce',
  'Organic and non-brand traffic to leads and pipeline; technical health score', 'Web Marketing'),
 ('6sense', 'Account identification, intent and buying stage',
  'Not on the site yet. Planned: 6sense WebTag through GTM under marketing consent (needs IT approval); company details feed the calculator savings-review flow and later personalisation (Jan 25–31)',
  'Account, intent and segment data to Salesforce and HubSpot; segments for page personalisation',
  'In-market accounts, account engagement, intent alerts for BDRs', 'To confirm'),
 ('Lead Forensics', 'Reverse-IP company identification of anonymous visitors',
  'Tag in GTM (moved from page code); fires on every page',
  'Identified companies and pages viewed; CRM integration and alerts',
  'Known-account visits; BDR outreach lists', 'To confirm'),
]

sec('MarTech stack', 'stack', 'Stack map', f'''
<p>How each platform touches kaleris.com and feeds RevOps. Salesforce is the system of record; everything else feeds it or reports on it.</p>
<h3>Capture</h3><div class="flow"><span>Visitor</span><span>kaleris.com (WordPress on Pantheon)</span><span>kaleris-core dataLayer</span><span>GTM</span><span>GA4 · HubSpot tracking · Lead Forensics · 6sense</span></div>
<h3>Convert</h3><div class="flow"><span>HubSpot or Gravity form</span><span>Chili Piper router</span><span>HubSpot contact</span><span>Salesforce lead + campaign</span><span>BDR</span></div>
<h3>Report</h3><div class="flow"><span>GA4 · HubSpot · Salesforce · 6sense · Lead Forensics</span><span>BigQuery / Looker Studio</span><span>RevOps dashboard</span></div>
{note('warn', 'Overlap to review', '6sense and Lead Forensics both identify companies by IP. Before 6sense goes on the site, decide what each one is for and record it in the Vendor &amp; License Audit.')}
''')

sec('MarTech stack', 'platforms', 'Platform guide', ''.join(
  f'<h3>{E(n)}</h3>' + table(['', ''], [['Role', E(r)], ['On the site', E(site)], ['Data flow', E(flow)], ['RevOps use', E(use)], ['Internal owner', E(own)]], 'tbl--kv')
  for n, r, site, flow, use, own in STACK))

sec('MarTech stack', 'contacts', 'Platform owners and vendor contacts', f'''
<p>The live, editable list is the {link(TRACKING_PLAN, 'MarTech stack tab')} in the tracking plan. Update it there; this table is refreshed on each rebuild.</p>
{table(['Platform', 'Internal owner', 'Vendor CSM', 'CSM email', 'Renewal'], [[f'<strong>{E(n)}</strong>', E(own), '<em>To add</em>', '<em>To add</em>', '<em>To add</em>'] for n, r, site, flow, use, own in STACK])}
''')


# ───────────────────────── HAND-OFF
sec('Hand-off', 'handoff', 'Hand-off protocol (leave of absence)', f"""
<p>Use this when the Web &amp; Marketing Technology owner (Delray) is away. Goal: the site stays safe, leads keep flowing, and nothing half-built reaches Live.</p>
{note('rule', 'First rule for a cover developer', 'If you are unsure, stop and ask. Nothing on Live is ever urgent enough to skip siterevamp, a backup and a dry-run.')}
<h3>Who to contact</h3>
{table(['Area', 'Person', 'For'], [
 ['Web, theme, plugins, tracking', 'Delray (owner) · cover: <em>to assign</em>', 'Anything in this documentation'],
 ['Salesforce', 'Nigel (Salesforce Ops)', 'Fields, campaigns, assignment, lead issues'],
 ['Pantheon hosting', 'Alex', 'Multidev, deploys, backups, access'],
 ['Security and consent', 'Alexander, James (Cyber Security)', 'New scripts, consent, tracking sign-off'],
 ['Copy and approvals', 'Suzy (Product Marketing), Prashant (leadership)', 'Page copy, design sign-off'],
 ['IDC campaign', 'MarComm (Dominique, Kirubaa, Donnisha)', 'IDC copy, permissions, social and email'],
 ['BDR routing', 'Inland: Amanda, Noah · Marine/TOS: Javi, Ale, Faye', 'Chili Piper round robins'],
 ['Vendors', 'MarTech stack tab in the tracking plan', 'CSM contacts and renewals'],
])}
<h3>Access a cover developer needs</h3>
{table(['System', 'Level', 'Used for'], [
 ['Pantheon (kaleris2)', 'Developer on siterevamp; Dev/Test deploy', 'Code, SFTP mode, backups, Terminus'],
 ['WordPress (siterevamp)', 'Administrator', 'Pages, templates, plugins'],
 ['GitHub (Marketing org)', 'Write on the theme, kaleris-core and docs repos', 'Code and documentation'],
 ['Google Tag Manager / GA4', 'Publish / Editor', 'Tags, events, key events'],
 ['HubSpot', 'Marketing access to forms and properties', 'Forms, fields, campaigns'],
 ['Chili Piper', 'Admin (or via Delray’s cover)', 'Routers'],
 ['Figma', 'View on the redesign file', 'Designs'],
 ['Claude', 'Team seat with access to these docs and the tracking plan', 'AI pair work (see AI prompt library)'],
])}
<h3>Before a leave starts (owner checklist)</h3>
{steps(['Update the Launch Ticket and tracking plan statuses so they match reality.',
        'Add a Change log entry for anything released in the last week.',
        'Name a cover developer and grant the access above; share this documentation and the tracking plan with them.',
        'List work in progress below (what, branch, state, next step) and anything that must not be touched.',
        'Make sure siterevamp has a fresh Pantheon backup.'])}
<h3>Cover developer: first day</h3>
{steps(['Read Golden rules, Environments and release, and the Change log.',
        'Open the Launch Ticket and the tracking plan; note anything due in the next two weeks.',
        'Check forms still work: submit one test lead (qa+date@kaleris.com) and confirm it in HubSpot and Salesforce.',
        'Run GTM Preview on the homepage and one product page.',
        'Agree with Nigel and Product Marketing who approves what while the owner is away.'])}
<h3>Allowed vs ask first</h3>
{table(['Fine to do', 'Ask first (Product Marketing, IT or the owner’s cover lead)'], [
 ['Fix typos and broken links on siterevamp, then promote', 'Any change to Live outside a normal Dev → Test → Live deploy'],
 ['Add a page from existing patterns with approved copy', 'New plugins, scripts, pixels or vendors'],
 ['Update the docs and the Change log', 'Database pushes, staging refreshes from Live, bulk conversions'],
 ['Re-run audits and reports (dry-run)', 'Turning on the exit offer, 6sense or consent defaults'],
 ['Add a Salesforce campaign ID to a form (from Nigel)', 'Changing event names or GTM triggers that dashboards use'],
])}
<h3>Work in progress (as of {UPDATED})</h3>
{table(['Item', 'State', 'Next step'], [
 ['Site launch', 'Target Dec 18; Launch Ticket items 1–13 open', 'Work the Launch QA tab'],
 ['Tracking layer (kaleris-core 1.0/1.1)', 'Built and tested in a browser; not installed', 'Go-live runbook'],
 ['Exit offer', 'Built, switched off', 'HubSpot form, Chili Piper router, wording approval, then preview'],
 ['Calculator savings review', 'Designed; dialog ready in kaleris-core', 'Wire the calculator button; HubSpot and Salesforce fields'],
 ['IDC landing page', 'Elementor import ready', 'Excerpt URL, IDC attribution, approvals'],
 ['Campaign IDs on forms', '24 shared, 33 missing', 'Nigel creates campaigns; add IDs'],
 ['SEO/GEO', 'On hold', 'Waits for the SEMrush audit'],
])}
""")

sec('Hand-off', 'workflow', 'How Delray works (workflow)', f"""
<p>The working method behind this site. A cover developer can pick up any ticket because every ticket is written the same way.</p>
<h3>The ticket method</h3>
{table(['Field', 'Meaning'], [
 ['Task', 'One finished thing, not an activity (“Contact form leads reach Salesforce with a campaign”, not “work on forms”)'],
 ['Epic · Priority · Target date', 'Where it belongs (e.g. GTM Engineering), P1–P3, and when'],
 ['Confidence (1–10)', 'How sure you are you can do it start to finish. Start only at 8+'],
 ['Recon: the unknown', 'If confidence is below 8, write the exact unknown and research that first'],
 ['Definition of done', 'Checkboxes that prove it is done (a screenshot, a record ID, a passing check)'],
 ['Steps', 'The ordered how'],
 ['Needs / blocked by', 'People, access or other tickets it waits on'],
 ['Status', 'Recon → Ready → In progress → In review → Done (Done only with proof)'],
])}
<h3>Daily rhythm</h3>
{ul(['<strong>Morning standup with yourself:</strong> at most 3 tickets for the day; read each Definition of done out loud; anything under 8 gets recon first.',
     '<strong>Stuck more than 5 minutes?</strong> Write the question down, do a short recon (docs, a test, ask someone), then return to building.',
     '<strong>End of day:</strong> tick what is proven done; move the rest with a note on where it stopped.'])}
<h3>How a website change flows</h3>
<div class="flow"><span>Request (MarCom / PMM)</span><span>Ticket with DoD</span><span>Figma design + Live copy</span><span>Build on siterevamp</span><span>Audit + PMM review</span><span>QA (forms, GTM, speed)</span><span>Dev → Test → Live</span><span>Change log + docs</span></div>
<h3>Principles</h3>
{ul(['<strong>Revenue plumbing first:</strong> every task says how it helps leads, pipeline or reporting (the RevOps line in each update).',
     '<strong>Single source of truth:</strong> one place per fact: Salesforce for revenue, the tracking plan for events and forms, this documentation for process.',
     '<strong>Live copy is sacred:</strong> redesigns keep every approved Live word; new copy goes to Product Marketing review lists.',
     '<strong>Lightweight and reversible:</strong> no libraries for small jobs; backups and dry-runs before bulk changes; everything can be rolled back.',
     '<strong>Ask when unsure:</strong> a question costs minutes; a wrong change on Live costs leads.'])}
<p>Where the tickets live: the Launch Ticket and tracking plan (Claude Sheets) for launch work; the owner’s Notion daily tickets for personal planning; Monday.com for team intake once live.</p>
""")

sec('Hand-off', 'dev-start', 'Block theme quick start (new developers)', f"""
<h3>Mental model</h3>
{ul(['<strong>Kaleris Blocks theme</strong> = how things look (templates, patterns, tokens, CSS, small JS).',
     '<strong>kaleris-core</strong> = how things behave (tracking, lead dialog). It works under any theme.',
     '<strong>kaleris-migrate</strong> = one-off migration tools (convert, audit, rollback).',
     '<strong>Content</strong> lives in WordPress; <strong>design tokens</strong> in theme.json; <strong>events and forms</strong> in the tracking plan.'])}
<h3>Set up</h3>
{steps(['Get access (Hand-off protocol table) and install Terminus (Pantheon CLI); log in with your machine token.',
        'Clone the theme, kaleris-core and docs repos from the Marketing GitHub org.',
        'Check you can reach siterevamp: ' + c('terminus wp kaleris2.siterevamp -- option get home') + '.',
        'Read: Golden rules, Colour tokens, Typography, Pattern library, Shortcodes, Event dictionary.'])}
<h3>Common tasks</h3>
{table(['Task', 'How'], [
 ['Change a colour, font size or spacing', 'Edit the token in theme.json, bump the theme version, release. Never hard-code hex values in CSS or blocks'],
 ['Add a section pattern', 'Copy a file in patterns/, change Title, Slug, Categories and Description in its header, build the block markup in the editor and paste it in. Use existing block styles; give buttons a cta-… class'],
 ['Add a page template', 'Add templates/page-xyz.html and register it under customTemplates in theme.json; reuse header and footer parts'],
 ['Add a shortcode', 'Add it in inc/templates.php with a doc comment above it; escape all output (esc_html, esc_attr, esc_url); load any script only when the shortcode is used'],
 ['Add a tracked event', 'Add a row to the tracking plan first; push it with ' + c("kalTrack('event_name', {...})") + '; add it to the GTM trigger regex; document it in the Event dictionary'],
 ['Fix copy on a rebuilt page', 'Edit in the block editor on siterevamp; for bulk fixes use kaleris-migrate with --dry-run first'],
])}
<h3>Code rules</h3>
{ul(['PHP 8, WordPress coding standards, escape everything you print, check capabilities for anything admin-only.',
     'JavaScript: vanilla, deferred, no libraries for small jobs, no inline handlers; respect prefers-reduced-motion.',
     'CSS: use theme tokens (var(--wp--preset--…)); square corners and Carbon spacing; mobile first.',
     'Accessibility: one H1, headings in order, labels on every input, visible focus, 44px targets.',
     'Every release: version bump, Change log entry, docs updated.'])}
""")

PROMPTS = [
 ('Context block (paste first in any AI chat)', 'You are helping on kaleris.com, a WordPress block site on Pantheon. Rules: work only on the kaleris2.siterevamp multidev; Live is read-only; never push the database to Live; dry-run and back up before bulk changes; keep every approved Live word in redesigns; use only approved quotes, logos and statistics; no new third-party scripts without IT approval; secrets never in code; keep code lightweight (vanilla JS, no libraries for small jobs). Design: Kaleris Design System (IBM Carbon base, IBM Plex Sans, Brand Navy #001C38, Brand Green #00B160, tokens in theme.json). Tracking: events go to the dataLayer via kaleris-core and are listed in the Kaleris RevOps tracking plan. Ask me before anything irreversible. Explain results in plain language.'),
 ('Build a landing page from a brief', 'Using the Kaleris Blocks patterns (heroes, sections, CTAs) and the attached brief, draft a landing page in WordPress block markup for the Landing page template. One H1, headings in order, one primary CTA with a cta-… class, a HubSpot form via [kaleris_hubspot_form] with the Salesforce campaign ID I give you. Use only the copy in the brief; list any extra wording you had to add for Product Marketing review.'),
 ('Elementor landing page in the Live style', 'Create an Elementor import JSON (Templates → Import) in the Live solution-page style: Open Sans, Navy #001C38, Green #00AB5A, 8-point spacing, H1 48/H2 36/H3 22–24, body 16/1.6, max line length 680px. Use the copy in the attached document word for word; list anything new you added. Render a preview image and check desktop and mobile.'),
 ('Add or change a tracked event', 'I want to track [what the visitor does]. Propose the event name (lowercase_with_underscores, object then action), its properties, where it fires, and whether it is a GA4 key event. Then: add it to kaleris-core track.js (or show the kalTrack call), update the GTM trigger regex, add the tracking plan row, and update the Event dictionary in the docs. Keep the script lightweight and test it in a browser.'),
 ('Debug a form that isn’t reaching Salesforce', 'A test lead from [page / form ID] did not reach Salesforce. Walk me through checking, in order: the form_submit event in GTM Preview; the HubSpot submission and contact (original source, campaign); the HubSpot → Salesforce sync log; the Salesforce campaign ID on the shortcode; Chili Piper if a router is set. Tell me what to look at on each screen and what a pass looks like.'),
 ('Convert or audit a page safely', 'For page ID [x] on siterevamp: give me the exact Terminus commands to back up, dry-run the conversion (wp kaleris convert [x] --dry-run), audit text coverage (wp kaleris audit [x] --details), and roll back if needed. Do not run anything that writes until I confirm.'),
 ('Review copy against the IDC messaging guide', 'Check the attached page copy against the IDC MarketScape TMS 2026 Messaging Guide: full report title on first reference; “included in” wording; no Leader/Major Player, rankings, global claims, agentic AI or the 90% statistic; no direct quotes unless approved. Return a pass/fail table with the exact text to change.'),
 ('Release QA', 'I am releasing theme [version] / kaleris-core [version] to siterevamp. Give me a 15-minute QA checklist for this change: pages and templates to open, forms to submit, GTM events to confirm, PageSpeed pages to re-test, and what to write in the Change log.'),
 ('Update the documentation', 'We changed [what]. Update the Kaleris Website / MarComm Documentation: add a Change log entry (date, what with version, details, who), update the affected sections, rebuild, check it renders on desktop and phone, and give me the updated GitHub package.'),
]
sec('Hand-off', 'ai-prompts', 'AI prompt library', f"""
<p>Prompts that get the best results from Claude (or another AI assistant) on this site. Paste the <strong>context block</strong> first, then the task prompt, and attach the files it mentions.</p>
<h3>Getting the best results</h3>
{ul(['<strong>Give it the real sources:</strong> attach the theme or plugin zip, the docs, the tracking plan link, the brief or Live copy. It should never work from memory.',
     '<strong>State the rules:</strong> the context block covers them; add anything specific (deadline, approver).',
     '<strong>Ask for a dry-run or preview first</strong> and confirm before anything that writes, deploys or sends.',
     '<strong>Ask it to verify:</strong> render a preview, run the test, check the copy word for word, and report what it could not check.',
     '<strong>Ask for plain language</strong> and a short list of what needs a human (approvals, access, decisions).',
     '<strong>Finish with documentation:</strong> every AI-assisted change still gets a Change log entry.'])}
""" + ''.join(f'<h3>{E(t)}</h3>' + code(p, True) for t, p in PROMPTS))

# ───────────────────────── TOOLKIT
sec('Toolkit', 'migrate', 'Migration toolkit (wp kaleris)', f'''
<p>Plugin <strong>kaleris-migrate</strong>. Run on siterevamp with Terminus or WP-CLI. Every command that writes backs up first; always dry-run first.</p>
{table(['Command', 'What it does'], [
 [c('wp kaleris convert 10252 --dry-run'), 'Preview converting an Elementor page to blocks'],
 [c('wp kaleris convert 10252 --set-featured --template=auto'), 'Convert, set the featured image and pick the template from the URL'],
 [c('wp kaleris rollback 10252'), 'Put a converted page back exactly as it was'],
 [c('wp kaleris audit --all --format=csv > content-audit.csv'), 'Text coverage of every migrated page'],
 [c('wp kaleris inventory > inventory.csv'), 'Every page with its builder and template'],
 [c('wp kaleris export --paths=solutions > pages.json'), 'Export pages as JSON'],
 [c('wp kaleris apply 10252 < page.html'), 'Apply block markup to a page'],
 [c('wp kaleris audit-builds > audit-builds.csv'), 'Check the Figma rebuilds against Live copy'],
 [c('wp kaleris sync-check > sync-check.csv'), 'Compare staging with the Live snapshot'],
 [c('wp kaleris clean-posts --all --source=live --dry-run'), 'Clean blog posts, taking Live\'s newer copy and HubSpot forms'],
])}
{note('rule', 'Protected pages', 'convert --all never touches the homepage, the blog page, Contact or pages locked with _kaleris_protected.')}''')

sec('Toolkit', 'glossary', 'Glossary', table(['Term', 'Meaning'], [
 ['dataLayer', 'The page\'s list of events that GTM reads'],
 ['Key event', 'A GA4 event counted as a conversion'],
 ['Campaign influence', 'Salesforce feature that credits campaigns that touched an opportunity\'s contacts'],
 ['Multidev', 'A Pantheon copy of the site for building and testing (siterevamp)'],
 ['Must-use plugin', 'A plugin in mu-plugins that is always on and can\'t be deactivated by accident'],
 ['Pattern', 'A ready-made group of blocks inserted from the editor'],
 ['Router (Chili Piper)', 'The rule set that decides which rep gets a meeting'],
]))

# ───────────────────────── RENDER
groups = []
for g, sid, t, _ in SECTIONS:
    if g not in [x[0] for x in groups]: groups.append((g, []))
    [x for x in groups if x[0] == g][0][1].append((sid, t))
nav = ''.join(f'<p class="nav__g">{E(g)}</p>' + ''.join(f'<a href="#{s}">{E(t)}</a>' for s, t in items) for g, items in groups)
body = ''.join(f'<section id="{sid}" data-group="{E(g)}"><p class="eyebrow">{E(g)}</p><h2>{E(t)}</h2>{h}</section>' for g, sid, t, h in SECTIONS)

CSS = open(os.path.join(HERE, 'fonts.css')).read() + '''
/* Kaleris Design System (IBM Carbon base): tokens from kaleris-blocks theme.json */
:root{color-scheme:light;--navy:#001C38;--navy-h:#173B58;--navy-a:#000F20;--green:#00B160;--green-h:#00964F;
--g10:#F4F4F4;--g20:#E0E0E0;--g30:#C6C6C6;--g50:#8D8D8D;--g60:#6F6F6F;--g70:#525252;--g100:#161616;
--sel:#F0F7F3;--prog:#E8F9F0;--focus:#0F62FE;--warn:#A44A00;--warn-s:#FFF4E6;--warn-b:#FF7918;--ok-s:#A7F0BA;--ok-t:#0E6027;
--mono:"IBM Plex Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
*{box-sizing:border-box;min-width:0}html{scroll-padding-top:64px}
body{margin:0;font:400 16px/1.5 "IBM Plex Sans",-apple-system,"Segoe UI",Arial,sans-serif;letter-spacing:0;color:var(--g100);background:#fff;overflow-x:clip}
:focus-visible{outline:2px solid var(--focus);outline-offset:-2px}
/* UI shell header (48px) */
header{position:sticky;top:0;z-index:10;display:flex;align-items:stretch;height:48px;background:var(--navy);color:#fff;border-bottom:1px solid var(--navy-a)}
.brand{display:flex;align-items:center;gap:6px;padding:0 32px 0 16px;font-size:14px;line-height:18px;white-space:nowrap;color:#fff;text-decoration:none}
.brand b{font-weight:600;letter-spacing:.16px;color:#fff}.brand span{font-weight:400;color:#fff}
.brand::before{content:"";width:4px;height:16px;background:var(--green);margin-right:6px}
.search{position:relative;flex:1;max-width:640px;display:flex;align-items:center}
.search input{width:100%;height:48px;padding:0 48px 0 44px;border:0;border-bottom:1px solid transparent;background:var(--navy-h);color:#fff;font:inherit;font-size:14px;letter-spacing:.16px}
.search input::placeholder{color:#B8CCDA}.search input:focus{outline:2px solid #fff;outline-offset:-2px}
.search svg{position:absolute;left:14px;width:16px;height:16px;fill:#fff}
.search kbd,header .search kbd{background:transparent;position:absolute;right:14px;font:12px var(--mono);color:#B8CCDA;border:1px solid #547083;padding:0 5px}
.meta{margin-left:auto;display:flex;align-items:center;padding:0 16px;font-size:12px;color:#B8CCDA;letter-spacing:.32px;white-space:nowrap}
/* search results: Carbon menu */
.results{position:absolute;top:48px;left:0;right:0;background:#fff;color:var(--g100);box-shadow:0 2px 6px rgba(0,0,0,.3);max-height:70vh;overflow:auto;display:none}
.results.open{display:block}.results a{display:block;padding:11px 16px;border-bottom:1px solid var(--g20);text-decoration:none;color:inherit;border-left:3px solid transparent}
.results a:hover{background:#E8E8E8}.results a.on{background:var(--g20);border-left-color:var(--green)}
.results b{display:block;font-size:14px;font-weight:600;line-height:18px}.results small{display:block;margin-top:2px;color:var(--g70);font-size:12px;line-height:16px;letter-spacing:.32px}
.results p{margin:0;padding:14px 16px;color:var(--g70);font-size:14px}
/* shell */
.wrap{display:grid;grid-template-columns:256px minmax(0,1fr)}
nav{position:sticky;top:48px;align-self:start;height:calc(100vh - 48px);overflow:auto;background:var(--g10);border-right:1px solid var(--g20);padding:16px 0 48px}
.nav__g{margin:16px 0 4px;padding:0 16px;font-size:12px;line-height:16px;font-weight:600;letter-spacing:.32px;color:var(--g70)}
nav a{display:flex;align-items:center;min-height:32px;padding:7px 16px 7px 29px;color:var(--g70);text-decoration:none;font-size:14px;line-height:18px;letter-spacing:.16px;border-left:3px solid transparent}
nav a:hover{background:#E8E8E8;color:var(--g100)}nav a.cur{background:var(--g20);color:var(--g100);font-weight:600;border-left-color:var(--green)}
main{min-width:0}
/* page header band */
.pagehead{background:var(--navy);color:#fff;padding:48px 64px 40px;border-bottom:4px solid var(--green)}
.crumbs{margin:0 0 16px;font-size:14px;line-height:18px;color:#B8CCDA;letter-spacing:.16px}.crumbs b{color:#fff;font-weight:400}
.pagehead h1{margin:0;max-width:900px;font-size:42px;line-height:50px;font-weight:300;letter-spacing:0}
.pagehead p{margin:16px 0 0;max-width:720px;font-size:18px;line-height:28px;color:#E0E0E0}
.tags{display:flex;flex-wrap:wrap;gap:8px;margin-top:24px}
.tag{display:inline-flex;align-items:center;height:24px;padding:0 8px;border-radius:24px;font-size:12px;line-height:16px;letter-spacing:.32px;background:var(--ok-s);color:var(--ok-t)}
.tag--dark{background:var(--navy-h);color:#fff}
.content{padding:16px 64px 128px;max-width:1184px}
section{padding:48px 0;border-bottom:1px solid var(--g20)}
.eyebrow{margin:0 0 8px;font-size:12px;line-height:16px;font-weight:600;letter-spacing:.32px;color:var(--g70)}
h2{margin:0 0 24px;font-size:32px;line-height:40px;font-weight:400;color:var(--g100)}
h3{margin:32px 0 12px;font-size:20px;line-height:28px;font-weight:400;color:var(--g100)}
p,ul,ol{max-width:720px;margin:0 0 16px}li{margin-bottom:8px}.lead{font-size:20px;line-height:28px;font-weight:300}
strong,b{font-weight:600}
a{color:var(--navy);text-decoration:underline;text-underline-offset:2px}a:hover{color:var(--navy-h)}a:active{color:var(--navy-a)}
code,kbd{font:14px/20px var(--mono);letter-spacing:.32px;background:var(--g10);padding:0 4px;color:var(--g100)}
kbd{border:1px solid var(--g30)}
/* code snippet */
.snippet{position:relative;max-width:840px;margin:16px 0;background:var(--g10);border-left:3px solid var(--navy)}
.snippet pre{margin:0;padding:16px 88px 16px 16px;overflow:auto}.snippet pre code{background:none;padding:0;font-size:14px;line-height:20px;white-space:pre}.snippet--wrap pre code{white-space:pre-wrap;font-family:"IBM Plex Sans",sans-serif;font-size:15px;line-height:24px;letter-spacing:0}
.copy{position:absolute;top:8px;right:8px;height:32px;padding:0 12px;border:0;background:var(--g10);box-shadow:-12px 0 12px var(--g10);color:var(--navy);font:600 14px/18px "IBM Plex Sans",sans-serif;letter-spacing:.16px;cursor:pointer}
.copy:hover{background:var(--g20)}
/* data table */
.tbl{overflow:auto;margin:24px 0;max-width:100%}.tbl--kv thead{display:none}.tbl--kv td:first-child{width:180px;font-weight:600;color:var(--g100)}.tbl--long{max-height:560px;border-bottom:1px solid var(--g20)}
table{border-collapse:collapse;width:100%;font-size:14px;line-height:20px;letter-spacing:.16px}
th{position:sticky;top:0;z-index:1;background:var(--g20);text-align:left;font-weight:600;color:var(--g100);padding:15px 16px;white-space:nowrap}
td{padding:15px 16px;border-top:1px solid var(--g20);vertical-align:top;color:var(--g70)}
tr:hover td{background:#E8E8E8;color:var(--g100)}td strong,td b{color:var(--g100)}td code{white-space:normal;word-break:break-word}
/* inline notification */
.note{display:flex;gap:12px;max-width:840px;margin:24px 0;padding:15px 16px;border-left:3px solid;font-size:14px;line-height:20px;letter-spacing:.16px;color:var(--g100)}
.note svg{flex:none;width:20px;height:20px}.note strong{margin-right:4px}
.note--rule{background:var(--g10);border-color:var(--navy)}.note--rule svg{fill:var(--navy)}
.note--warn{background:var(--warn-s);border-color:var(--warn-b)}.note--warn svg{fill:var(--warn)}
.note--tip{background:var(--prog);border-color:var(--green)}.note--tip svg{fill:var(--ok-t)}
/* ordered steps: Carbon vertical progress */
.steps{list-style:none;padding:0;counter-reset:s;max-width:760px}
.steps li{counter-increment:s;position:relative;padding:0 0 24px 48px;margin:0}
.steps li::before{content:counter(s);position:absolute;left:0;top:0;width:24px;height:24px;border:1px solid var(--navy);border-radius:50%;font:600 12px/22px "IBM Plex Sans",sans-serif;text-align:center;color:var(--navy);background:#fff;z-index:1}
.steps li:not(:last-child)::after{content:"";position:absolute;left:11.5px;top:24px;bottom:0;width:1px;background:var(--g30)}
/* flow: tags with arrows */
.flow{display:flex;flex-wrap:wrap;align-items:center;gap:8px 4px;margin:8px 0 24px}
.flow span{display:inline-flex;align-items:center;height:32px;padding:0 12px;background:var(--g10);border:1px solid var(--g20);font-size:14px;letter-spacing:.16px;color:var(--g100)}
.flow span:not(:last-child)::after{content:"";width:8px;height:8px;margin:0 -24px 0 20px;border-top:2px solid var(--green);border-right:2px solid var(--green);transform:rotate(45deg)}
.flow span:not(:last-child){margin-right:20px}
/* swatch tiles */
.swatches{display:grid;grid-template-columns:repeat(auto-fill,minmax(176px,1fr));gap:1px;margin:24px 0;background:var(--g20);border:1px solid var(--g20)}
.sw{display:flex;flex-direction:column;background:#fff;font-size:12px;line-height:16px;letter-spacing:.32px}
.sw span{height:64px;border-bottom:1px solid var(--g20)}.sw b{padding:8px 12px 0;font-size:14px;line-height:18px;font-weight:600;color:var(--g100);letter-spacing:.16px}
.sw code{background:none;padding:2px 12px 0;font-size:12px;line-height:16px;color:var(--g70)}.sw em{padding:0 12px 10px;font-style:normal;color:var(--g70);font-family:var(--mono)}
mark{background:#FFF1A8;color:inherit}.health{margin:24px 0}.health__empty{padding:16px;background:var(--g10);border-left:3px solid var(--g30);max-width:840px;font-size:14px;color:var(--g70)}.health__meta{font-size:12px;letter-spacing:.32px;color:var(--g70);margin:0 0 12px}.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:1px;background:var(--g20);border:1px solid var(--g20);margin:0 0 24px}.tile{background:#fff;padding:16px}.tile b{display:block;font-size:28px;line-height:36px;font-weight:300;color:var(--g100)}.tile span{font-size:12px;letter-spacing:.32px;color:var(--g70)}.st{display:inline-flex;align-items:center;height:24px;padding:0 8px;border-radius:24px;font-size:12px;letter-spacing:.32px;background:var(--g20);color:var(--g100);white-space:nowrap}.st--ok{background:var(--ok-s);color:var(--ok-t)}.st--bad{background:#FFD7D9;color:#A2191F}td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}.ctl{margin:24px 0;border:1px solid var(--g20)}.ctl__head,.ctl__row{display:grid;grid-template-columns:minmax(0,42%) minmax(0,1fr)}.ctl__head{background:var(--g20);font-size:12px;font-weight:600;letter-spacing:.32px}.ctl__head>div{padding:10px 16px}.ctl__axis{position:relative;height:36px}.ctl__axis span{position:absolute;top:10px;transform:translateX(-50%);white-space:nowrap;font-weight:400;color:var(--g70)}.ctl__row{border-top:1px solid var(--g20);min-height:40px}.ctl__row--c{background:var(--g10)}.ctl__lab{padding:9px 16px;font-size:14px;line-height:20px}.ctl__lab small{display:block;font-size:12px;letter-spacing:.32px;color:var(--g70)}.ctl__lab--i{padding-left:40px;position:relative;color:var(--g70)}.ctl__lab--i::before{content:'';position:absolute;left:24px;top:0;bottom:0;border-left:1px solid var(--g30)}.ctl__lab--i::after{content:'';position:absolute;left:24px;top:19px;width:10px;border-top:1px solid var(--g30)}.ctl__row:last-child .ctl__lab--i::before,.ctl__row--last .ctl__lab--i::before{bottom:50%}.ctl__lab b{color:var(--g100);font-weight:600}.ctl__track{position:relative;border-left:1px solid var(--g20)}.ctl__bar{position:absolute;top:12px;height:16px;background:var(--navy)}.ctl__bar--open{background:repeating-linear-gradient(90deg,var(--navy) 0 8px,transparent 8px 12px)}.ctl__dot{position:absolute;top:13px;width:12px;height:12px;transform:translateX(-50%) rotate(45deg);background:var(--green)}.ctl__dot--past{background:var(--g50)}.ctl__today{position:absolute;top:0;bottom:0;border-left:2px solid #0F62FE;z-index:1}.ctl__meta{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}.ctl__kpi{font-size:12px;color:var(--g70);letter-spacing:.32px}.st--active{background:var(--ok-s);color:var(--ok-t)}.st--planned{background:#D0E2FF;color:#0043CE}.st--ended{background:var(--g20);color:var(--g70)}.st--none{background:#FFF4E6;color:#A44A00}@media (max-width:760px){.ctl__head,.ctl__row{grid-template-columns:1fr}.ctl__track,.ctl__head>div+div{display:none}}
@media (max-width:1056px){.wrap{grid-template-columns:1fr}nav{display:none}.content{padding:8px 16px 96px}.pagehead{padding:32px 16px}.pagehead h1{font-size:32px;line-height:40px}.meta{display:none}
html{scroll-padding-top:56px}h2{font-size:28px;line-height:36px}.brand span{display:none}.tbl table{min-width:560px}th,td{padding:12px}}
@media print{header,nav,.copy{display:none}.wrap{display:block}.content{padding:0}section{break-inside:avoid-page}}
'''

JS = r'''
(function(){
  var q=document.getElementById('q'),out=document.getElementById('res'),secs=[].slice.call(document.querySelectorAll('main section'));
  var idx=secs.map(function(s){var parts=[].slice.call(s.children,2).map(function(el){return el.innerText||el.textContent;});return {id:s.id,title:s.querySelector('h2').textContent,group:s.dataset.group,text:(s.querySelector('h2').textContent+' \n '+parts.join(' \n ')).replace(/\s+/g,' ')};});
  var cur=-1;
  function esc(s){return s.replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function clearMarks(){document.querySelectorAll('main mark').forEach(function(m){m.replaceWith(m.textContent);m.parentNode&&m.parentNode.normalize&&0;});}
  function mark(sec,term){
    var w=document.createTreeWalker(sec,NodeFilter.SHOW_TEXT,null),n,hits=[],re=new RegExp(term.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'gi');
    while((n=w.nextNode())) if(re.test(n.nodeValue)) hits.push(n), re.lastIndex=0;
    hits.slice(0,40).forEach(function(t){var span=document.createElement('span');span.innerHTML=esc(t.nodeValue).replace(new RegExp(esc(term).replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'gi'),function(m){return '<mark>'+m+'</mark>';});t.replaceWith.apply(t,[].slice.call(span.childNodes));});
  }
  function search(){
    var v=q.value.trim(),terms=v.toLowerCase().split(/\s+/).filter(Boolean);cur=-1;
    if(!terms.length){out.classList.remove('open');return;}
    var r=idx.map(function(s){var t=s.text.toLowerCase(),ti=s.title.toLowerCase(),sc=0;
      for(var i=0;i<terms.length;i++){var k=terms[i];if(t.indexOf(k)<0)return null;sc+=(ti.indexOf(k)>=0?10:0)+Math.min(5,t.split(k).length-1);}
      var b=t.indexOf(terms[0],s.title.length),p=b<0?t.indexOf(terms[0]):b,sn=s.text.slice(Math.max(0,p-50),p+90);return {s:s,sc:sc,sn:sn};}).filter(Boolean).sort(function(a,b){return b.sc-a.sc;});
    out.innerHTML=r.length?r.slice(0,12).map(function(x){return '<a href="#'+x.s.id+'"><b>'+esc(x.s.title)+'</b><small>'+esc(x.s.group)+' · …'+esc(x.sn)+'…</small></a>';}).join(''):'<p>No matches for “'+esc(v)+'”.</p>';
    out.classList.add('open');
  }
  q.addEventListener('input',search);
  q.addEventListener('keydown',function(e){var a=out.querySelectorAll('a');
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(!a.length)return;cur=(cur+(e.key==='ArrowDown'?1:-1)+a.length)%a.length;a.forEach(function(x,i){x.classList.toggle('on',i===cur);});}
    if(e.key==='Enter'){var t=a[cur>=0?cur:0];if(t){t.click();}}
    if(e.key==='Escape'){q.value='';out.classList.remove('open');clearMarks();}
  });
  out.addEventListener('click',function(e){var a=e.target.closest('a');if(!a)return;clearMarks();var s=document.getElementById(a.getAttribute('href').slice(1)),term=q.value.trim().split(/\s+/)[0];if(term&&term.length>1)mark(s,term);out.classList.remove('open');});
  document.addEventListener('keydown',function(e){if(e.key==='/'&&document.activeElement!==q){e.preventDefault();q.focus();q.select();}});
  document.addEventListener('click',function(e){if(!e.target.closest('.search'))out.classList.remove('open');});
  document.addEventListener('click',function(e){var b=e.target.closest('.copy');if(!b)return;var t=b.parentNode.querySelector('code').textContent;
    var done=function(){b.textContent='Copied';setTimeout(function(){b.textContent='Copy';},1600);};
    try{navigator.clipboard.writeText(t).then(done,function(){b.textContent='Select and copy';});}catch(x){b.textContent='Select and copy';}});


  (function(){var box=document.getElementById('kal-campaigns'),src=document.getElementById('kal-campaigns-data');if(!box||!src)return;
    var C=JSON.parse(src.textContent),DAY=864e5;
    var esc=function(v){return String(v==null?'':v).replace(/[&<>"']/g,function(ch){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch];});};
    var d0=new Date();var today=new Date(d0.getFullYear(),d0.getMonth(),d0.getDate());
    var parse=function(s){if(!s)return null;var p=s.split('-');return new Date(+p[0],p[1]-1,+p[2]);};
    var fmt=function(d){return d?d.toLocaleDateString('en-US',{month:'short',day:'numeric',year:d.getFullYear()!==today.getFullYear()?'numeric':undefined}):'To schedule';};
    var start=new Date(today-14*DAY),end=new Date(+today+90*DAY),span=end-start;
    var pos=function(d){return Math.max(0,Math.min(100,(d-start)/span*100));};
    var status=function(c){var s=parse(c.start),e=parse(c.end);if(!s)return['Not scheduled','none'];if(s>today)return['Planned','planned'];if(e&&e<today)return['Ended','ended'];return['Active','active'];};
    var axis='';for(var t=new Date(start.getFullYear(),start.getMonth()+1,1);t<end;t=new Date(t.getFullYear(),t.getMonth()+1,1))axis+='<span style="left:'+pos(t)+'%">'+t.toLocaleDateString('en-US',{month:'short'})+'</span>';
    var todayLine='<i class="ctl__today" style="left:'+pos(today)+'%" title="Today"></i>';
    var h='<div class="ctl__head"><div>Campaign and items</div><div class="ctl__axis">'+axis+'</div></div>';
    var order={active:0,planned:1,none:2,ended:3};
    C.slice().sort(function(a,b){return order[status(a)[1]]-order[status(b)[1]];}).forEach(function(c){
      var st=status(c),s=parse(c.start),e=parse(c.end);
      var bar='';if(s&&s<end&&(!e||e>start)){var l=pos(s),r=e?pos(e):100;bar='<i class="ctl__bar'+(e?'':' ctl__bar--open')+'" style="left:'+l+'%;width:'+Math.max(r-l,.6)+'%"></i>';}
      var tags='<span class="st st--'+st[1]+'">'+st[0]+'</span>'+(c.sfdc_campaign_id?'<span class="st">SF '+esc(c.sfdc_campaign_id)+'</span>':'<span class="st st--none">SF campaign: to create</span>')+(c.utm_campaign?'<span class="st">utm '+esc(c.utm_campaign)+'</span>':'');
      h+='<div class="ctl__row ctl__row--c" data-utm="'+esc(c.utm_campaign)+'"><div class="ctl__lab"><b>'+esc(c.name)+'</b><small>'+esc(c.owner)+' · '+fmt(s)+(e?' – '+fmt(e):'')+'</small><div class="ctl__meta">'+tags+'<span class="ctl__kpi"></span></div></div><div class="ctl__track">'+todayLine+bar+'</div></div>';
      (c.items||[]).forEach(function(it,i){
        var d=it.date?parse(it.date):(s&&it.offset!=null?new Date(+s+it.offset*DAY):null);
        var when=d?fmt(d):(it.offset!=null?'Launch + '+it.offset+' d':'To schedule');
        var dot=d&&d>=start&&d<=end?'<i class="ctl__dot'+(d<today?' ctl__dot--past':'')+'" style="left:'+pos(d)+'%" title="'+esc(fmt(d))+'"></i>':'';
        h+='<div class="ctl__row'+(i===c.items.length-1?' ctl__row--last':'')+'"><div class="ctl__lab ctl__lab--i">'+esc(it.name)+'<small>'+esc(it.type)+' · '+esc(it.owner)+' · '+when+'</small></div><div class="ctl__track">'+todayLine+dot+'</div></div>';
      });
      if(c.notes)h+='<div class="ctl__row ctl__row--last"><div class="ctl__lab ctl__lab--i"><small>'+esc(c.notes)+'</small></div><div class="ctl__track">'+todayLine+'</div></div>';
    });
    box.innerHTML=h;
    if(window.fetch)fetch('metrics.json',{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(m){
      (m.campaigns||[]).forEach(function(k){[].forEach.call(box.querySelectorAll('.ctl__row--c'),function(row){if(row.dataset.utm&&row.dataset.utm===k.utm_campaign){row.querySelector('.ctl__kpi').textContent='Last 8 days: '+Number(k.sessions).toLocaleString('en-US')+' visits · '+k.submits+' forms · '+k.meetings+' meetings';}});});
    }).catch(function(){});
  })();
  (function(){var box=document.getElementById('kal-health');if(!box||!window.fetch)return;
    var esc=function(v){return String(v).replace(/[&<>"']/g,function(ch){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch];});};
    var n=function(v){return Number(v||0).toLocaleString('en-US');};
    var tag=function(st){var k=st==='OK'?' st--ok':(st==='Zero'||st==='Dropped'?' st--bad':'');return '<span class="st'+k+'">'+esc(st)+'</span>';};
    var tbl=function(head,rows,numCols){return '<div class="tbl"><table><thead><tr>'+head.map(function(h,i){return '<th'+(numCols.indexOf(i)>-1?' class="num"':'')+'>'+esc(h)+'</th>';}).join('')+'</tr></thead><tbody>'+rows.map(function(r){return '<tr>'+r.map(function(c,i){return '<td'+(numCols.indexOf(i)>-1?' class="num"':'')+'>'+c+'</td>';}).join('')+'</tr>';}).join('')+'</tbody></table></div>';};
    fetch('metrics.json',{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(m){
      var ev=m.events||[],bad=ev.filter(function(e){return e.status==='Zero'||e.status==='Dropped';});
      var pv=(ev.filter(function(e){return e.name==='page_view';})[0]||{}).yesterday||0;
      var conv=ev.filter(function(e){return e.name==='form_submit'||e.name==='meeting_booked'||e.name==='calculator_lead';}).reduce(function(t,e){return t+e.yesterday;},0);
      var h='<p class="health__meta">Yesterday: '+esc(m.ranges.yesterday)+' · compared with '+esc(m.ranges.prev7)+' · updated '+esc(m.generated_at.replace('T',' ').replace('Z',' UTC'))+'</p>';
      h+='<div class="tiles"><div class="tile"><b>'+n(pv)+'</b><span>Page views yesterday</span></div><div class="tile"><b>'+n(conv)+'</b><span>Forms + meetings yesterday</span></div><div class="tile"><b>'+bad.length+'</b><span>Events needing attention</span></div></div>';
      h+='<h3>Events</h3>'+tbl(['Event','Tier','Yesterday','7-day average','Status'],ev.map(function(e){return [esc(e.name),esc(e.tier),n(e.yesterday),n(e.avg7),tag(e.status)];}),[2,3]);
      if((m.unlisted_events||[]).length)h+='<p class="health__meta">Events seen in GA4 but not in the watch list: '+m.unlisted_events.map(esc).join(', ')+'. Add them to the tracking plan or remove the tag.</p>';
      if((m.conversions||[]).length)h+='<h3>Conversions by page</h3>'+tbl(['Event','Page','Yesterday','Previous 7 days'],m.conversions.map(function(c){return [esc(c.event),esc(c.path),n(c.yesterday),n(c.prev7)];}),[2,3]);
      if((m.offers||[]).length)h+='<h3>Exit offer (last 8 days)</h3>'+tbl(['Offer','Shown','Hold-out','Submitted','Meetings'],m.offers.map(function(o){return [esc(o.offer),n(o.views),n(o.holdout),n(o.submits),n(o.meetings)];}),[1,2,3,4]);
      if((m.pages||[]).length)h+='<h3>Top pages</h3>'+tbl(['Page','Yesterday','Previous 7 days'],m.pages.map(function(p){return [esc(p.path),n(p.yesterday),n(p.prev7)];}),[1,2]);
      (m.errors||[]).forEach(function(e){h+='<p class="health__meta">'+esc(e)+'</p>';});
      box.innerHTML=h;
    }).catch(function(){});
  })();
  var links=[].slice.call(document.querySelectorAll('nav a'));
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){links.forEach(function(l){l.classList.toggle('cur',l.getAttribute('href')==='#'+en.target.id);});}});},{rootMargin:'-60px 0px -70% 0px'});secs.forEach(function(s){io.observe(s);});}
})();
'''

PAGE = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Kaleris Website / MarComm Documentation</title>
<meta name="claude:search" content="Internal documentation for a B2B software company's website and marketing communications team, styled in an IBM Carbon based design system: design tokens, page templates, block patterns, shortcodes, landing page steps, forms and lead flow, Google Tag Manager tracking and RevOps processes. Navy UI shell header with search, a grey side navigation and Carbon data tables. Also called a marketing ops wiki, playbook or runbook.">
<style>{CSS}</style></head>
<body>
<header><a class="brand" href="#about"><b>Kaleris</b><span>Website / MarComm Documentation</span></a>
<div class="search" role="search"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="m29 27.6-7.6-7.6a11 11 0 1 0-1.4 1.4l7.6 7.6ZM4 13a9 9 0 1 1 9 9 9 9 0 0 1-9-9Z"/></svg>
<input id="q" type="search" placeholder="Search templates, events, forms, processes" aria-label="Search the documentation" autocomplete="off"><kbd>/</kbd>
<div class="results" id="res" role="listbox"></div></div><div class="meta">Updated {UPDATED}</div></header>
<div class="wrap"><nav aria-label="Documentation sections">{nav}</nav><main>
<div class="pagehead"><p class="crumbs">Kaleris / Web Marketing / <b>Documentation</b></p>
<h1>Kaleris Website / MarComm Documentation</h1>
<p>Design system, page templates, landing pages, forms, Google Tag Manager and RevOps for Marketing: how kaleris.com is built, measured and run.</p>
<div class="tags"><span class="tag">Kaleris Design System · IBM Carbon</span><span class="tag tag--dark">Theme 1.5.13</span><span class="tag tag--dark">kaleris-core 1.1</span><span class="tag tag--dark">Launch Dec 18</span></div></div>
<div class="content">{body}</div></main></div>
<script>{JS}</script></body></html>'''
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(PAGE)
md = '# Change log\n\nKaleris Website / MarComm Documentation. Newest first. Generated from build/build.py (CHANGES).\n\n| Date | What changed | Details | By |\n|---|---|---|---|\n' + ''.join(f'| {d} | {w} | {t.replace("|", "/")} | {b} |\n' for d, w, t, b in CHANGES)
open(os.path.join(ROOT, 'CHANGELOG.md'), 'w', encoding='utf-8').write(md)
def plain(h): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()
json.dump({'title': 'Kaleris Website / MarComm Documentation', 'updated': UPDATED,
           'sections': [{'id': sid, 'group': g, 'title': t, 'url': 'index.html#' + sid, 'text': plain(h)} for g, sid, t, h in SECTIONS]},
          open(os.path.join(ROOT, 'content.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('sections', len(SECTIONS), 'bytes', len(PAGE))
