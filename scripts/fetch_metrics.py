"""Daily event-health snapshot for the docs: asks GA4 for yesterday's and the previous 7 days' counts
(events, pages, form submits by page and offer) and writes metrics.json next to index.html.
Counts only: no personal data. Needs two GitHub secrets:
  GA4_PROPERTY_ID   numeric GA4 property ID (Admin → Property details), not the G- measurement ID
  GA4_CREDENTIALS   the service account key JSON (service account added as Viewer on the property)
Run by .github/workflows/metrics.yml every day; also runnable by hand."""
import datetime as dt, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = 'https://analyticsdata.googleapis.com/v1beta/properties/{}:runReport'

def token(info):
    from google.oauth2 import service_account
    from google.auth.transport.requests import Request
    c = service_account.Credentials.from_service_account_info(info, scopes=['https://www.googleapis.com/auth/analytics.readonly'])
    c.refresh(Request())
    return c.token

def report(post, dims, metric, extra=None, limit=250):
    body = {'dateRanges': [{'startDate': 'yesterday', 'endDate': 'yesterday', 'name': 'y'},
                           {'startDate': '8daysAgo', 'endDate': '2daysAgo', 'name': 'p7'}],
            'dimensions': [{'name': d} for d in dims], 'metrics': [{'name': metric}], 'limit': limit}
    if extra: body.update(extra)
    rows = post(body).get('rows', [])
    out = {}
    for r in rows:
        dv = [v['value'] for v in r['dimensionValues']]
        key, rng = tuple(dv[:len(dims)]), dv[len(dims)] if len(dv) > len(dims) else 'y'
        n = int(float(r['metricValues'][0]['value']))
        slot = out.setdefault(key, {'y': 0, 'p7': 0})
        slot['y' if rng in ('y', 'date_range_0') else 'p7'] += n
    return out

def status(e, y, avg, today):
    if not e['watch_from']: return 'Not switched on'
    if today < dt.date.fromisoformat(e['watch_from']): return 'Waiting for launch'
    if y == 0 and e['alert_on_zero']: return 'Zero'
    if avg >= 5 and y < 0.5 * avg: return 'Dropped'
    return 'OK'

def build(post, today=None):
    today = today or dt.date.today()
    watch = json.load(open(os.path.join(ROOT, 'build', 'source', 'events.json')))['events']
    errors = []
    ev = report(post, ['eventName'], 'eventCount')
    events = []
    for e in watch:
        c = ev.get((e['name'],), {'y': 0, 'p7': 0})
        avg = round(c['p7'] / 7, 1)
        events.append({'name': e['name'], 'tier': e['tier'], 'yesterday': c['y'], 'avg7': avg, 'status': status(e, c['y'], avg, today)})
    known = {e['name'] for e in watch}
    unknown = sorted(k[0] for k, v in ev.items() if k[0] not in known and v['y'] > 0 and not k[0].startswith(('gtm.', 'session_', 'first_', 'user_')))
    pages = report(post, ['pagePath'], 'screenPageViews', {'orderBys': [{'metric': {'metricName': 'screenPageViews'}, 'desc': True}]}, 25)
    pages = sorted(({'path': k[0], 'yesterday': v['y'], 'prev7': v['p7']} for k, v in pages.items()), key=lambda x: -(x['yesterday'] + x['prev7']))[:25]
    flt = {'dimensionFilter': {'filter': {'fieldName': 'eventName', 'inListFilter': {'values': ['form_submit', 'meeting_booked', 'calculator_lead']}}}}
    conv = report(post, ['eventName', 'pagePath'], 'eventCount', flt, 50)
    conversions = sorted(({'event': k[0], 'path': k[1], 'yesterday': v['y'], 'prev7': v['p7']} for k, v in conv.items()), key=lambda x: -(x['yesterday'] + x['prev7']))
    offers = []
    try:
        o = report(post, ['eventName', 'customEvent:offer_id'], 'eventCount',
                   {'dimensionFilter': {'filter': {'fieldName': 'eventName', 'stringFilter': {'matchType': 'BEGINS_WITH', 'value': 'exit_offer'}}}}, 100)
        o2 = report(post, ['eventName', 'customEvent:offer_id'], 'eventCount',
                    {'dimensionFilter': {'filter': {'fieldName': 'eventName', 'inListFilter': {'values': ['form_submit', 'meeting_booked']}}}}, 100)
        o.update(o2)
        by = {}
        for (name, offer), v in o.items():
            if offer in ('(not set)', ''): continue
            by.setdefault(offer, {})[name] = v['y'] + v['p7']
        offers = [{'offer': k, 'views': d.get('exit_offer_view', 0), 'holdout': d.get('exit_offer_holdout', 0),
                   'submits': d.get('form_submit', 0), 'meetings': d.get('meeting_booked', 0)} for k, d in sorted(by.items())]
    except Exception as x:  # offer_id not registered as a custom dimension yet
        errors.append('Offer table skipped: register offer_id as an event-scoped custom dimension in GA4 (' + str(x)[:120] + ')')
    camps = [c for c in json.load(open(os.path.join(ROOT, 'build', 'source', 'campaigns.json')))['campaigns'] if c.get('utm_campaign')]
    campaigns = []
    if camps:
        try:
            sess = report(post, ['sessionCampaignName'], 'sessions', None, 250)
            cv = report(post, ['eventName', 'sessionCampaignName'], 'eventCount',
                        {'dimensionFilter': {'filter': {'fieldName': 'eventName', 'inListFilter': {'values': ['form_submit', 'meeting_booked', 'calculator_lead']}}}}, 250)
            for c in camps:
                u = c['utm_campaign']; t = lambda d: d.get('y', 0) + d.get('p7', 0)
                campaigns.append({'id': c['id'], 'utm_campaign': u, 'sessions': t(sess.get((u,), {})),
                                  'submits': t(cv.get(('form_submit', u), {})) + t(cv.get(('calculator_lead', u), {})),
                                  'meetings': t(cv.get(('meeting_booked', u), {}))})
        except Exception as x:
            errors.append('Campaign numbers skipped (' + str(x)[:120] + ')')
    return {'generated_at': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'ranges': {'yesterday': str(today - dt.timedelta(days=1)),
            'prev7': f'{today - dt.timedelta(days=8)} to {today - dt.timedelta(days=2)}'},
            'events': events, 'unlisted_events': unknown, 'pages': pages, 'conversions': conversions, 'offers': offers, 'campaigns': campaigns, 'errors': errors}

def main():
    pid, cred = os.environ.get('GA4_PROPERTY_ID', '').strip(), os.environ.get('GA4_CREDENTIALS', '').strip()
    if not pid.isdigit() or not cred:
        print('GA4_PROPERTY_ID / GA4_CREDENTIALS not set: skipping (metrics.json unchanged).'); return 0
    import requests
    tok = token(json.loads(cred))
    def post(body):
        r = requests.post(API.format(pid), json=body, headers={'Authorization': 'Bearer ' + tok}, timeout=60)
        if r.status_code != 200: raise RuntimeError(f'GA4 {r.status_code}: {r.text[:300]}')
        return r.json()
    data = build(post)
    json.dump(data, open(os.path.join(ROOT, 'metrics.json'), 'w', encoding='utf-8'), indent=1)
    bad = [e['name'] for e in data['events'] if e['status'] in ('Zero', 'Dropped')]
    print('metrics.json written.', 'Needs attention: ' + ', '.join(bad) if bad else 'All watched events OK.')
    return 0

if __name__ == '__main__':
    sys.exit(main())
