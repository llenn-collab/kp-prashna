"""The playbook's tables, read from the JSON copy that _tools/build_tables.py makes."""
import json
from pathlib import Path

DATA=json.loads((Path(__file__).with_name('playbook_tables.json')).read_text(encoding='utf-8'))

CIRCLE=1296000
SIGN_ARC=108000
STAR_ARC=48000

SIGNS=tuple(r['sign'] for r in DATA['signs'])
SIGN_LORDS=tuple(r['sign_lord'] for r in DATA['signs'])
STARS=tuple(r['star'] for r in DATA['stars'])
STAR_LORDS=tuple(r['star_lord'] for r in DATA['stars'])
DASHA_ORDER=tuple(r['graha'] for r in DATA['dasha_years'])
YEARS={r['graha']:r['years'] for r in DATA['dasha_years']}
SUB_ARC={r['graha']:r['sub_arcsec'] for r in DATA['dasha_years']}
GRAHAS=tuple(r['graha'] for r in DATA['graha_order'])
NODES=('rahu','ketu')
PLANETS=tuple(g for g in GRAHAS if g not in NODES)
PORT_GRAHAS=tuple(g for g in GRAHAS if g!='ketu')
CAN_RETROGRADE=('mars','mercury','jupiter','venus','saturn')          # K5.1
WEEKDAYS=tuple(r['weekday'] for r in DATA['weekday_lords'])
WEEKDAY_LORDS={r['weekday']:r['graha'] for r in DATA['weekday_lords']}
SIGN_CLASS={r['sign']:r['sign_class'] for r in DATA['sign_class']}
BADHAKA={r['sign_class']:r['badhaka_house'] for r in DATA['badhaka']}
TRANSIT_BODY={r['horizon']:r['body'] for r in DATA['transit_body']}
AYANAMSA={r['year']:r['ayanamsa_arcsec'] for r in DATA['ayanamsa_rows']}
AYANAMSA_AFTER=DATA['ayanamsa_after_table']
HORARY={r['number']:r for r in DATA['horary_rows']}
RELATIONS={r['person']:r['base_house'] for r in DATA['relations']}
TOPICS={r['topic']:r for r in DATA['topics']}
CLAUSE_SOURCES=DATA['clause_sources']
ASPECTS={g:frozenset(r['aspect'] for r in DATA['aspects'] if r['graha']==g) for g in GRAHAS}

def in_order(grahas):
    """Every list of grahas runs in TBL-GRAHA-ORDER (K0.6)."""
    wanted=set(grahas)
    return [g for g in GRAHAS if g in wanted]
