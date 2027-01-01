"""Cast Krishnamurti's printed charts from number, time and place, and compare with what he prints.

    python3 02_verification/whole_charts.py [--output report.json]

Needs pyswisseph and the data files. The printed values come from the playbook's vectors and annex (positions, cusps) and from
fixtures/reader-vi-moments.json (time and place). Nothing is fitted. This measures; it is not a pass-or-fail gate.
"""
import argparse
from datetime import datetime
import json
from pathlib import Path
import statistics
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'01_calculation'),str(ROOT/'02_verification')]
from engine import calculate_chart
from kernel import chart_state
from request import PrashnaRequest

CIRCLE=1296000
PARTS=('sign_lord','star_lord','sub_lord')

def minutes(a,b):
    """a - b in minutes of arc."""
    return ((a-b+CIRCLE//2)%CIRCLE-CIRCLE//2)/60

def printed_charts():
    """number and date -> vectors that hold that chart with its printed positions. Two charts stand only in the annex, whose vectors
    also name a question; that part is left out, since only the positions are read here."""
    found={}
    vectors=[v for name in ('tests/golden_vectors.json','annex/questions-and-dates/vectors.json')
             for v in json.loads((ROOT/name).read_text())['vectors']]
    for v in vectors:
        v['inputs'].pop('question',None)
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
    first=vectors[0]
    printed=chart_state(first['boundary_params'],first['inputs'])
    ours=calculate_chart(PrashnaRequest(moment['number'],when,moment['lat'],moment['lon'],
                                        roles=first['boundary_params']['ruling_planet_roles'])).chart_state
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
    roles=next((chart_state(v['boundary_params'],v['inputs'])['ruling_planets']['roles'] for v in vectors
                if 'actual_ascendant_tropical_arcsec' in v['inputs']['input_ports']['astronomical']),None)
    if roles:
        result['ruling_roles_differ']=[k for k,v in roles.items() if ours['ruling_planets']['roles'][k]!=v]
    if 'slip' in moment:
        result['slip_in_the_book']=moment['slip']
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
    return {'charts':charts,'summary':{
        'charts':len(done),
        'grahas_minutes':spread([v for c in done for v in c['graha_minutes'].values()]),
        'grahas_within_2_minutes':f"{sum(abs(v)<=2 for c in done for v in c['graha_minutes'].values())}/{9*len(done)}",
        'grahas_over_5_minutes':[f"No. {c['chart']} {g}: {v}" for c in done for g,v in c['graha_minutes'].items() if abs(v)>5],
        'cusps_over_45_minutes':[f"No. {c['chart']} house {h}: {v}" for c in done for h,v in c['cusp_minutes'].items() if abs(v)>45],
        'cusp_minutes':{h:spread([c['cusp_minutes'][h] for c in done]) for h in range(2,7)},
        'graha_sub_lords_same':f"{sum(9-sum(x.endswith('.sub_lord') for x in c['graha_lords_differ']) for c in done)}/{9*len(done)}",
        'cusp_sub_lords_same':f"{sum(12-len(c['cusp_sub_lords_differ']) for c in done)}/{12*len(done)}",
        'graha_houses_same':f"{sum(9-len(c['graha_houses_differ']) for c in done)}/{9*len(done)}"}}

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
