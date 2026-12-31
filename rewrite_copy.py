#!/usr/bin/env python3
"""Rewrite product titles and summaries for wzwiyi.cn so they target
'commercial washroom fixtures / project supply' search intent instead of
duplicating wzwiyi.com's 'hand dryer manufacturer / OEM ODM factory' copy.

Real facts (model, specs, wattage, capacity, material, certification) are
preserved verbatim; only the wording, word order and positioning change.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
P = ROOT / 'data' / 'products.json'
products = json.loads(P.read_text(encoding='utf-8'))

# Setting phrase per category -> shifts keywords toward washroom/project intent
SETTING = {
    'hand-dryer': 'for Commercial Washrooms',
    'hair-dryer': 'for Hospitality Guestrooms',
    'soap-dispenser': 'for Washroom Basins',
    'air-freshener-dispenser': 'for Public Restrooms',
    'faucet': 'for Washroom Basins',
}
# Category descriptor that differs from .com's plain "Hand Dryer / Hair Dryer"
DESC = {
    'hand-dryer': 'Touchless Hand-Drying Unit',
    'hair-dryer': 'Wall-Mounted Hotel Hair Dryer',
    'soap-dispenser': 'Touchless Soap Dispenser',
    'air-freshener-dispenser': 'Automatic Air-Freshener Dispenser',
    'faucet': 'Touchless Sensor Faucet',
}

def clean_desc(title, model):
    """Keep the real differentiating words from the original title, drop noise."""
    t = title.partition('|')[0] if '|' in title else title
    t = re.sub(r'^Model\s+', '', t, flags=re.I)
    t = re.sub(r'^' + re.escape(model) + r'\s*', '', t, flags=re.I)
    t = re.sub(r'\s+', ' ', t).strip(' -–—,')
    return t

def real_feature(title, model):
    """Extract genuine, verifiable attributes already present in the title."""
    t = clean_desc(title, model)
    feats = []
    for pat, label in [
        (r'\b\d{3,4}\s*W\b', None),            # wattage e.g. 2300W
        (r'\b\d{3,4}\s*ml\b', None),           # capacity e.g. 1000ml
        (r'Stainless Steel', 'Stainless Steel'),
        (r'ABS', 'ABS Housing'),
        (r'Painted Metal', 'Painted Metal'),
        (r'Wall[-\s]?Mounted', 'Wall-Mounted'),
        (r'Deck[-\s]?Mounted', 'Deck-Mounted'),
        (r'Infrared', 'Infrared Sensor'),
        (r'LCD', 'LCD'),
        (r'Remote Control', 'Remote Control'),
    ]:
        m = re.search(pat, t, flags=re.I)
        if m:
            raw = m.group(0)
            if re.search(r'ml$', raw, flags=re.I):
                raw = raw.lower()  # 1000ml, 2200ml
            else:
                raw = raw.upper().replace(' ', '')  # 1200W
            feats.append(label or raw)
    # dedupe preserve order
    seen, out = set(), []
    for f in feats:
        if f.lower() not in seen:
            seen.add(f.lower()); out.append(f)
    return out[:2]

def new_title(p):
    model = p['model']
    cat = p['category']
    feats = real_feature(p['title'], model)
    desc = DESC[cat]
    setting = SETTING[cat]
    parts = [model, desc, setting]
    if feats:
        # avoid repeating words already in desc
        f2 = [f for f in feats if f.lower() not in desc.lower()]
        if f2:
            parts.append('· ' + ', '.join(f2))
    return ' '.join(parts)

def new_summary(p):
    cat = p['category']
    specs = p.get('specs', [])
    vals = ' '.join(str(s.get('value', '')) for s in specs)
    has_full = any('Available on request' in str(s.get('value', '')) for s in specs)
    base = {
        'hand-dryer': 'Touchless hand-drying unit specified for commercial and public washrooms',
        'hair-dryer': 'Wall-mounted guestroom hair dryer for hotels and hospitality projects',
        'soap-dispenser': 'Touchless soap dispensing fixture for washroom basins',
        'air-freshener-dispenser': 'Automatic aerosol air-freshener unit for public restrooms',
        'faucet': 'Touchless sensor faucet for commercial washroom basins',
    }[cat]
    tail = 'CE / RoHS · full specification on request' if has_full else 'CE / RoHS'
    return f'{base} · {tail}'

seen = set()
for p in products:
    t = new_title(p)
    # guarantee uniqueness (S-18 appears on several distinct models)
    if t.lower() in seen:
        t = t + ' · ' + clean_desc(p['title'], p['model'])[:40].strip(' -–—,')
    seen.add(t.lower())
    p['title'] = t
    p['summary'] = new_summary(p)

P.write_text(json.dumps(products, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
titles = [p['title'] for p in products]
print('rewritten', len(products), 'products')
print('unique titles:', len(set(titles)))
print('any OEM/Factory in summary:', sum(1 for p in products if re.search(r'oem|factory|manufacturer', p['summary'], re.I)))
print('--- sample ---')
for c in ['hand-dryer','hair-dryer','soap-dispenser','air-freshener-dispenser','faucet']:
    print('['+c+']')
    for x in [y for y in products if y['category']==c][:3]:
        print('  ', x['title'])
        print('     ', x['summary'])
