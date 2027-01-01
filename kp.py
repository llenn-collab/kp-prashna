#!/usr/bin/env python3
"""KP Prashna. Results on stdout, messages on stderr. The rules are those of PLAYBOOK.md."""
import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'01_calculation'))
from conventions import OBLIQUITY_MODELS, TIME_SCALE_MODELS, boundary_overrides
from divisions import entry, table
from kernel import chart_state, derivation_trace
from kernel.dasha import lords_on, periods, serial
from kernel.tables import RELATIONS, TOPICS, TRANSIT_BODY

MESSAGES={
    'UNSUPPORTED_BOUNDARY_PARAM':'the playbook has no witness for this option (K0.4); leave it out',
    'HORARY_NUMBER_OUT_OF_RANGE':'the number must be 1 to 249',
    'JUDGMENT_HOUSES_INVALID':'--houses needs different houses from 1 to 12',
    'TOPIC_UNKNOWN':'no such question; see: kp.py topics',
    'PERSON_UNKNOWN':'no such person; see: kp.py topics --persons',
    'BASE_HOUSE_INVALID':'the base house must be 1 to 12 and agree with the person',
    'AYANAMSA_OUT_OF_RANGE':"the founder's ayanamsa table starts in 1840",
    'CUSP_ORDER_INVALID':'the cusps do not run once round the circle',
}

def show(value):
    print(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False))

def number_list(text):
    return tuple(int(x) for x in text.split(','))

def chart_options(c):
    c.add_argument('--number',required=True,type=int,help='the number the querent gives, 1 to 249')
    c.add_argument('--at',required=True,type=datetime.fromisoformat,help='moment of judgment, ISO-8601 with offset')
    c.add_argument('--lat',required=True,type=float,help='place of judgment, north positive')
    c.add_argument('--lon',required=True,type=float,help='east positive')
    c.add_argument('--person',help='who the question is about; see: kp.py topics --persons')
    c.add_argument('--base-house',type=int,help='the same as a house, 1 to 12')
    c.add_argument('--horizon',choices=list(TRANSIT_BODY),help='how soon it is expected; adds the transit days')
    c.add_argument('--event-date',type=date.fromisoformat,help='day of the examination, for competitive_examination')
    c.add_argument('--houses',type=number_list,metavar='2,7,11',help='a group of houses of your own choice')
    c.add_argument('--roles',choices=('five','four'),default='five',help='how many ruling planets count (default five)')
    c.add_argument('--record',metavar='DIR',help='also write chart_state, derivation_trace, inputs and provenance into this folder')
    c.add_argument('--include-auxiliary',action='store_true',help='outer planets and Fortune, in provenance only')
    when=c.add_mutually_exclusive_group()
    when.add_argument('--dasha-at',type=datetime.fromisoformat,help='also give the lords that run on this day, in provenance')
    when.add_argument('--dasha-now',action='store_true',help='the same for today')
    c.add_argument('--time-scale',choices=TIME_SCALE_MODELS,default='legacy-ut')
    c.add_argument('--cusp-obliquity',choices=OBLIQUITY_MODELS,default='true')
    c.add_argument('--ephemeris',choices=['swiss'],default='swiss',help='official Swiss Ephemeris data files only')
    c.add_argument('--ephe-path')
    old=c.add_argument_group('no longer supported','answered with UNSUPPORTED_BOUNDARY_PARAM unless the value is the playbook\'s own')
    for name in ('--ayanamsa','--ayanamsa-deg','--cusp-latitude','--house-frame','--node','--dasha-year-days'):
        old.add_argument(name)

def calculate(a):
    from engine import calculate_chart
    from request import PrashnaRequest
    return calculate_chart(PrashnaRequest(
        number=a.number,at=a.at,lat=a.lat,lon=a.lon,topic=a.topic,person=a.person,base_house=a.base_house,horizon=a.horizon,
        event_date=a.event_date,judgment_houses=a.houses,roles=a.roles,time_scale_model=a.time_scale,
        cusp_obliquity_model=a.cusp_obliquity,ephemeris=a.ephemeris,ephe_path=a.ephe_path,include_auxiliary=a.include_auxiliary,
        boundary_overrides=boundary_overrides(vars(a))))

def provenance(a,calculation):
    """Provenance, with the lords of another day when one was asked for."""
    found=dict(calculation.provenance)
    when=datetime.now(timezone.utc).astimezone(a.at.tzinfo) if a.dasha_now else a.dasha_at
    dashas=calculation.chart_state.get('vimshottari_dasha')
    if when and dashas:
        if when.utcoffset() is None:
            raise ValueError('dasha query time must include UTC offset')
        day={'year':when.year,'month':when.month,'day':when.day}
        judged=calculation.inputs['input_ports']['calendrical']['civil_date']
        lords=lords_on(periods(dashas['balance'],serial(judged)),serial(day))
        found['lords_on_day']={'date':day,'lords':dict(zip(('dasha','bhukti','antara'),lords)) if lords else None}
    return found

def write_record(folder,calculation,facts):
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    for name,value in (('chart_state',calculation.chart_state),('derivation_trace',calculation.derivation_trace),
                       ('inputs',calculation.pinned),('provenance',facts)):
        (folder/f'{name}.json').write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
    print('written to',folder,file=sys.stderr)

def refused(state):
    """K0.5: the answer is a ChartState that holds only the error."""
    code=state['error']['code']
    print(f'kp.py: {code}: {MESSAGES[code]}',file=sys.stderr)
    return 2

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='command',required=True)
    ask=sub.add_parser('ask',help='a question, answered in plain text')
    ask.add_argument('--topic',required=True,help='the question; see: kp.py topics')
    ask.add_argument('--sensitive',action='store_true',help='needed for the two questions about death')
    chart_options(ask)
    chart=sub.add_parser('chart',help='ChartState as JSON, with or without a question')
    chart.add_argument('--topic',help='the question; see: kp.py topics')
    chart_options(chart)
    topics=sub.add_parser('topics',help='the questions the playbook knows')
    topics.add_argument('word',nargs='?',default='',help='show only those that contain this')
    topics.add_argument('--persons',action='store_true',help='list the persons instead')
    replay=sub.add_parser('replay',help='ChartState again from a saved inputs.json, without an ephemeris')
    replay.add_argument('file')
    replay.add_argument('--trace',action='store_true',help='the DerivationTrace instead')
    sub.add_parser('table',help='all 249 subdivisions')
    n=sub.add_parser('number',help='one numbered interval')
    n.add_argument('number',type=int)
    a=p.parse_args()
    try:
        if a.command=='table':
            show(table())
        elif a.command=='number':
            show(entry(a.number))
        elif a.command=='topics':
            if a.persons:
                for person,house in RELATIONS.items():
                    print(f'{person:24}{house}')
            else:
                for t in TOPICS.values():
                    if a.word.lower() in (t['topic']+' '+t['question']).lower():
                        print(f"{t['topic']:28}{t['question']}"+('' if t['deciders'] or t['kind']!='cusp' else '  [no yes-or-no rule]'))
        elif a.command=='replay':
            pinned=json.loads(Path(a.file).read_text(encoding='utf-8'))
            if not isinstance(pinned,dict) or set(pinned)!={'boundary_params','inputs','lineage_profile'}:
                raise ValueError('not an inputs.json written by --record')
            state=chart_state(**pinned)
            show(derivation_trace(state,pinned['inputs']) if a.trace else state)
            if 'error' in state:
                return refused(state)
        else:
            if a.command=='ask' and TOPICS.get(a.topic,{}).get('sensitive')=='death' and not a.sensitive:
                raise ValueError('this question is about death; the answer is a rule in a book and not evidence. Add --sensitive to see it')
            try:
                calculation=calculate(a)
            except ModuleNotFoundError as e:
                if e.name!='swisseph':
                    raise
                raise RuntimeError('whole charts need pyswisseph: python3 -m pip install -r requirements.txt') from None
            state=calculation.chart_state
            facts=provenance(a,calculation)
            if a.record:
                write_record(a.record,calculation,facts)
            if 'error' in state:
                show(state)
                return refused(state)
            if a.command=='ask':
                from reading import reading
                print(reading(calculation))
            else:
                show(state)
            if 'lords_on_day' in facts:
                print('lords on that day:',json.dumps(facts['lords_on_day']),file=sys.stderr)
    except (ValueError,RuntimeError,ArithmeticError,OSError) as e:
        p.error(str(e))
    except Exception as e:
        if type(e).__module__!='swisseph':
            raise
        p.error(str(e))
    return 0

if __name__=='__main__':
    sys.exit(main())
