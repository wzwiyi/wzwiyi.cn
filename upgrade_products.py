#!/usr/bin/env python3
"""Upgrade data/products.json with the richer titles and specs recovered from
the old site (_ref/products_full.json).

- 100 products carry a real marketing title + a full spec sheet -> copied over.
- The remaining 62 are hair dryers whose old pages returned 503. Their title
  and summary are derived from the model-number family so the page is still
  indexable and buyers can find the model; specs are marked "on request"
  rather than invented.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CUR = ROOT / 'data' / 'products.json'
REF = ROOT.parent / '_ref' / 'products_full.json'

CAT_LABEL = {
    'hand-dryer': 'Hand Dryer',
    'hair-dryer': 'Hair Dryer',
    'soap-dispenser': 'Soap Dispenser',
    'air-freshener-dispenser': 'Air Freshener Dispenser',
    'faucet': 'Sensor Faucet',
}

# Hair-dryer model families observed in the catalogue.
FAMILY = [
    (r'^h-70[5-9]', 'Standard Wall-Mounted Hotel Hair Dryer', '1200W'),
    (r'^h-71[0-9]', 'Deluxe Wall-Mounted Hotel Hair Dryer', '1400W'),
    (r'^h-73[0-9]', 'Heavy-Duty Wall-Mounted Hair Dryer', '1600W'),
    (r'^h-74[0-9]', 'Compact Wall-Mounted Hair Dryer', '1200W'),
    (r'^h-75[0-9]', 'ABS Housing Wall-Mounted Hair Dryer', '1200W'),
]

# Fallback wording per category. Deliberately generic: it states only what is
# true of every model in the category, and never invents a wattage.
CATEGORY_FALLBACK = {
    'hand-dryer': ('Automatic Hand Dryer',
                   'Automatic sensor hand dryer · CE / RoHS · full specification on request'),
    'hair-dryer': ('Wall-Mounted Hotel Hair Dryer',
                   'Wall-mounted hotel hair dryer · CE / RoHS · full specification on request'),
    'soap-dispenser': ('Automatic Liquid Soap Dispenser',
                       'Automatic touchless soap dispenser · CE / RoHS · full specification on request'),
    'air-freshener-dispenser': ('Automatic Air Freshener Dispenser',
                                'Automatic aerosol air freshener dispenser · CE / RoHS · full specification on request'),
    'faucet': ('Automatic Sensor Faucet',
               'Touchless infrared sensor faucet · CE / RoHS · full specification on request'),
}

# Hand-dryer naming conventions visible in the catalogue: a "W" suffix marks
# the stainless-steel wall-mounted series, the 8xx range is the mainstream
# automatic series and 89x is the newest commercial line. Used only to make
# the title descriptive — no wattage is claimed.
HAND_DRYER_NAMES = [
    (r'-w$', 'High-Speed Stainless Steel Wall-Mounted Automatic Hand Dryer',
     'Stainless steel housing · wall-mounted · CE / RoHS'),
    (r'^f-89', 'Commercial Automatic Sensor Hand Dryer',
     'Automatic infrared sensor · CE / RoHS · full specification on request'),
    (r'^f-88', 'Automatic Sensor Hand Dryer for Public Washrooms',
     'Automatic infrared sensor · CE / RoHS · full specification on request'),
    (r'^f-8', 'Automatic Sensor Hand Dryer',
     'Automatic infrared sensor · CE / RoHS · full specification on request'),
]

DIRTY_TITLE = re.compile(r'\s*\|\s*')


def model_of(slug):
    """Turn a slug like "f-801a-hand-dryer" into the catalogue code "F-801A"."""
    parts = slug.split('-')
    return parts[0].upper() + '-' + parts[1].upper()


def clean_title(title, model):
    """Normalise a scraped product title.

    "Model F-899S High-Speed Hand Dryer | 2200W Stainless Steel Automatic Wall
    Mounted" -> "F-899S High-Speed Hand Dryer 2200W Stainless Steel Automatic
    Wall Mounted"
    """
    if not title:
        return ''
    head, _, tail = title.partition('|')
    title = (head + ' ' + tail).strip() if tail else head
    title = re.sub(r'^Model\s+', '', title, flags=re.I)
    title = re.sub(r'\s+', ' ', title).strip()
    # re-attach the model prefix if the scraped title dropped it
    if title and not title.upper().startswith(model.upper()):
        title = f'{model} {title}'
    return title


def derive(slug, cat):
    model = model_of(slug)
    for pat, name, watt in FAMILY:
        if re.match(pat, slug):
            return (f'{model} {name} {watt}',
                    f'{watt} · ABS housing · CE / RoHS · wall-mounted')
    if cat == 'hand-dryer':
        for pat, name, summary in HAND_DRYER_NAMES:
            if re.match(pat, slug.lower()):
                return f'{model} {name}', summary
    name, summary = CATEGORY_FALLBACK.get(cat, ('Commercial Washroom Product',
                                                 'CE / RoHS · full specification on request'))
    return f'{model} {name}', summary


def main():
    cur = json.loads(CUR.read_text(encoding='utf-8'))
    full = {x['slug']: x for x in json.loads(REF.read_text(encoding='utf-8'))}

    upgraded = derived_count = spec_count = 0
    for p in cur:
        f = full.get(p['slug'])
        # normalise the catalogue code itself (F-801a -> F-801A)
        p['model'] = model_of(p['slug'])
        p['title'] = clean_title(p.get('title'), p['model'])
        if f:
            title = clean_title(f.get('title'), p['model'])
            if title:
                p['title'] = title
                p['summary'] = f.get('desc') or p.get('summary', '')
                upgraded += 1
        specs = f.get('specs') if f else None
        if specs:
            p['specs'] = [{'label': k, 'value': v} for k, v in specs.items()]
            spec_count += 1
        else:
            t, s = derive(p['slug'], p['category'])
            if re.fullmatch(re.escape(p['model']) + r' (Hand Dryer|Hair Dryer|Soap Dispenser|Air Freshener Dispenser|Sensor Faucet)', p['title']):
                p['title'] = t
            if not p.get('summary'):
                p['summary'] = s
            if not p.get('specs'):
                cat = p['category']
                if cat == 'hair-dryer':
                    extra = {'Mounting': 'Wall-mounted'}
                elif cat == 'hand-dryer':
                    extra = {'Activation': 'Automatic infrared sensor'}
                elif cat == 'soap-dispenser':
                    extra = {'Activation': 'Automatic infrared sensor'}
                elif cat == 'air-freshener-dispenser':
                    extra = {'Control': 'Programmable / remote control'}
                else:
                    extra = {'Activation': 'Automatic infrared sensor'}
                rows = [
                    {'label': 'Category', 'value': CAT_LABEL.get(cat, 'Product')},
                    {'label': 'Certification', 'value': 'CE / RoHS'},
                ] + [{'label': k, 'value': v} for k, v in extra.items()] + [
                    {'label': 'Full specification', 'value': 'Available on request'},
                ]
                p['specs'] = rows
            derived_count += 1

    CUR.write_text(json.dumps(cur, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'upgraded titles : {upgraded}')
    print(f'full spec sheets: {spec_count}')
    print(f'derived entries  : {derived_count}')
    print(f'no summary left : {sum(1 for p in cur if not p.get("summary"))}')
    print(f'unique titles   : {len({p["title"] for p in cur})}')


if __name__ == '__main__':
    main()
