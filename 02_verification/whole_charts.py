"""Cast Krishnamurti's printed charts from number, time and place, and compare with what he prints.

    python3 02_verification/whole_charts.py [--output report.json]

Needs pyswisseph and the data files. The printed values come from the playbook's vectors (positions, cusps, answers, periods) and from
fixtures/reader-vi-moments.json (time and place). Nothing is fitted. This measures; it is not a pass-or-fail gate.
"""
import argparse
from datetime import date, datetime
import json
from pathlib import Path
import statistics
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'01_calculation'),str(ROOT/'02_verification')]
from conformance import at, matches
from engine import calculate_chart
from kernel import chart_state
from request import PrashnaRequest

CIRCLE=1296000
PARTS=('sign_lord','star_lord','sub_lord')

def minutes(a,b):
    """a - b in minutes of arc."""
    return ((a-b+CIRCLE//2)%CIRCLE-CIRCLE//2)/60

def printed_charts():
    """number and date -> vectors that hold that chart with its printed positions."""
    found={}
    for v in json.loads((ROOT/'tests/golden_vectors.json').read_text())['vectors']:
        ports=v['inputs']['input_ports']
        if 'changed on purpose' in v.get('inputs_note',''):
            continue
        if ports['cast'] and ports['calendrical'] and ports['astronomical'] and len(ports['astronomical'].get('grahas',{}))==8 \
                and 'cusps_tropical_arcsec' in ports['astronomical']:
            d=ports['calendrical']['civil_date']
            found.setdefault((ports['cast']['horary_number'],d['year'],d['month'],d['day']),[]).append(v)
    return found

def compare(moment,vectors):
    when=datetime.fromisoformat(moment['at'])
    cast=lambda params,question=None: calculate_chart(PrashnaRequest(moment['number'],when,moment['lat'],moment['lon'],
        roles=params['ruling_planet_roles'],**(question or {})))
    first=vectors[0]
    printed=chart_state(first['boundary_params'],first['inputs'])
    ours=cast(first['boundary_params']).chart_state
    a,b=ours['rasi_bhava_core'],printed['rasi_bhava_core']
    grahas={g:round(minutes(a['grahas'][g]['longitude_arcsec'],p['longitude_arcsec']),1) for g,p in b['grahas'].items()}
    cusps={c['house']:round(minutes(a['cusps'][c['house']-1]['longitude_arcsec'],c['longitude_arcsec']),1) for c in b['cusps'][:6]}
    days=lambda s: sum(s['vimshottari_dasha']['balance'][k]*n for k,n in (('years',360),('months',30),('days',1)))
    result={'chart':moment['number'],'at':moment['at'],'place':moment['place'],'locus':moment['locus'],
            'graha_minutes':grahas,'cusp_minutes':cusps,
            'graha_lords_differ':[f'{g}.{k}' for g,p in b['grahas'].items() for k in PARTS if a['grahas'][g][k]!=p[k]],
            'graha_houses_differ':[g for g,p in b['grahas'].items() if a['grahas'][g]['house']!=p['house']],
            'retrograde_differ':[g for g,p in b['grahas'].items() if a['grahas'][g]['retrograde']!=p['retrograde']],
            'cusp_sub_lords_differ':[c['house'] for c,d in zip(a['cusps'],b['cusps']) if c['sub_lord']!=d['sub_lord']],
            'balance_days':days(ours)-days(printed)}
    weekday=first['inputs']['input_ports']['calendrical']
    roles=next((chart_state(v['boundary_params'],v['inputs'])['ruling_planets']['roles'] for v in vectors
                if 'actual_ascendant_tropical_arcsec' in v['inputs']['input_ports']['astronomical']),None)
    if roles:
        result['ruling_roles_differ']=[k for k,v in roles.items() if ours['ruling_planets']['roles'][k]!=v]
    if 'slip' in moment:
        result['slip_in_the_book']=moment['slip']
    # Questions he answers on this chart: the same expected values, put to the chart cast from the sky
    questions={}
    for v in vectors:
        q=v['inputs'].get('question')
        # NOT_JUDGED is the playbook's word for a page without a rule, not an answer of his
        printed_only={p:e for p,e in v['expected'].items() if e['expected_origin']=='primary_text' and e['value']!='NOT_JUDGED'
                      and p.startswith(('/topic_judgment/outcome','/event_timing/joint_periods'))}
        if not q or not printed_only:
            continue
        given={k:q[k] for k in ('topic','person','base_house') if k in q}
        if 'event_date' in q:
            given['event_date']=date(**q['event_date'])
        state=cast(v['boundary_params'],given).chart_state
        for pointer,e in printed_only.items():
            what='answer' if 'outcome' in pointer else 'period'
            questions.setdefault(f"{q['topic']}/{q.get('base_house') or q.get('person') or 1}",{})[what]={
                'he_prints':e['value'],'agrees':matches(at(state,pointer),e),**({'engine':at(state,pointer)} if what=='answer' else {})}
    result['questions']=questions
    return result

def spread(values):
    values=[abs(v) for v in values]
    return {'median':round(statistics.median(values),1),'largest':max(values),'count':len(values)}

def run():
    printed=printed_charts()
    charts=[]
    for m in json.loads((ROOT/'02_verification/fixtures/reader-vi-moments.json').read_text())['charts']:
        d=datetime.fromisoformat(m['at'])
        vectors=printed.get((m['number'],d.year,d.month,d.day))
        charts.append(compare(m,vectors) if vectors else {'chart':m['number'],'at':m['at'],'skipped':'no vector with this number and date'})
    done=[c for c in charts if 'skipped' not in c]
    answers=[q[k]['agrees'] for c in done for q in c['questions'].values() for k in ('answer',) if k in q]
    periods=[q[k]['agrees'] for c in done for q in c['questions'].values() for k in ('period',) if k in q]
    return {'charts':charts,'summary':{
        'charts':len(done),
        'grahas_minutes':spread([v for c in done for v in c['graha_minutes'].values()]),
        'grahas_within_2_minutes':f"{sum(abs(v)<=2 for c in done for v in c['graha_minutes'].values())}/{9*len(done)}",
        'grahas_over_5_minutes':[f"No. {c['chart']} {g}: {v}" for c in done for g,v in c['graha_minutes'].items() if abs(v)>5],
        'cusps_over_45_minutes':[f"No. {c['chart']} house {h}: {v}" for c in done for h,v in c['cusp_minutes'].items() if abs(v)>45],
        'cusp_minutes':{h:spread([c['cusp_minutes'][h] for c in done]) for h in range(2,7)},
        'graha_sub_lords_same':f"{sum(9-sum(x.endswith('.sub_lord') for x in c['graha_lords_differ']) for c in done)}/{9*len(done)}",
        'cusp_sub_lords_same':f"{sum(12-len(c['cusp_sub_lords_differ']) for c in done)}/{12*len(done)}",
        'graha_houses_same':f"{sum(9-len(c['graha_houses_differ']) for c in done)}/{9*len(done)}",
        'printed_answers_reached':f'{sum(answers)}/{len(answers)}','printed_periods_listed':f'{sum(periods)}/{len(periods)}'}}

def main():
    p=argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    report=run()
    if args.output:
        args.output.write_text(json.dumps(report,indent=1)+'\n')
    for c in report['charts']:
        print(json.dumps(c))
    print(json.dumps(report['summary'],indent=1))

if __name__=='__main__':
    main()
