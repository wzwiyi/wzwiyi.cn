#!/usr/bin/env python3
"""Rewrite blog frontmatter (title / category / description) toward the
washroom-specification / facility-planning angle and clean factory/OEM wording.
"""
import re
from pathlib import Path

POSTS = Path(__file__).resolve().parent / 'content' / 'posts'

META = {
    'automatic-sensor-faucet-commercial-guide.md': (
        'Specifying Touchless Basin Faucets for Commercial Restrooms',
        'Washroom Specification',
        'Water savings, sensor range and power options to check when selecting faucets for an office, healthcare or airport fit-out.'),
    'commercial-hand-dryers-vs-paper-towels-cost-hygiene-and-maintenance-compared.md': (
        'Hand Dryers vs Paper Towels in Public Washrooms: Running Cost & Hygiene',
        'Facility Planning',
        "A facility manager's comparison of running cost, restocking labour and hygiene across high-traffic restrooms."),
    'hand-dryer-noise-vs-speed.md': (
        'Balancing Drying Speed and Acoustic Comfort in Shared Washrooms',
        'Washroom Engineering',
        'Why the fastest hand dryer is not always the right fit for hotels, lounges and quiet office restrooms.'),
    'how-to-choose-a-wall-mounted-hotel-hair-dryer-for-guestrooms-and-gyms.md': (
        'Guestroom Hair Dryers: A Specification Checklist for Hospitality Projects',
        'Hospitality Fixtures',
        'Mounting, wattage, cord management and durability points for hotel and gym washroom fit-outs.'),
    'how-to-keep-touchless-soap-dispensers-running-smoothly-in-high-traffic-washrooms.md': (
        'Keeping Touchless Soap Dispensers Reliable in Busy Restrooms',
        'Maintenance',
        'Matching soap viscosity, battery life and refill routines to high-traffic washroom demand.'),
    'soap-dispenser-hand-dryer-set-hotel.md': (
        'Coordinating Soap Dispensers and Hand Dryers in Hotel Washrooms',
        'Hospitality Fixtures',
        'How to match finish, placement and refill capacity so a washroom works as one coordinated set.'),
}

for name, (title, cat, desc) in META.items():
    p = POSTS / name
    raw = p.read_text(encoding='utf-8')
    parts = raw.split('---', 2)
    fm, body = parts[1], parts[2]
    fm = re.sub(r'(?m)^title:.*$', f'title: "{title}"', fm)
    fm = re.sub(r'(?m)^category:.*$', f'category: {cat}', fm)
    fm = re.sub(r'(?m)^description:.*$', f'description: "{desc}"', fm)
    # soften factory/OEM phrasing in body without changing technical facts
    body = body.replace('from one factory', 'from one supplier')
    body = body.replace('the Wiyi factory team', 'the Wiyi washroom team')
    body = body.replace('our factory', 'our supply team')
    p.write_text('---' + fm + '---' + body, encoding='utf-8')
    print('updated', name)
