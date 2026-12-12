"""Source data for the docs build. Refresh the files in build/source/ from the theme and plugin repos when they change."""
import json, os
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'source')
def _j(n): return json.load(open(os.path.join(SRC, n), encoding='utf-8'))
t = _j('theme.json'); S = t['settings']
palette = [(c['slug'], c['color'], c['name']) for c in S['color']['palette']]
fonts = [(f['slug'], f['fontFamily']) for f in S['typography']['fontFamilies']]
sizes = [(f['slug'], f['size'], f['name']) for f in S['typography']['fontSizes']]
spacing = [(x['slug'], x['size']) for x in S['spacing']['spacingSizes']]
patterns = [tuple(p) for p in _j('patterns.json')]
manifest = _j('manifest.json')
forms = _j('forms.json')
campaigns = _j('campaigns.json')['campaigns']
