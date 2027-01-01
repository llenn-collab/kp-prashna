"""Run the engine's kernel against the playbook's own test cases: every vector, every chart_id, the three schemas, every invariant.

    python3 02_verification/conformance.py            exit 0 only when everything passes
    python3 02_verification/conformance.py --json     the same as JSON

The vectors pin every position, so no ephemeris and no extra library is needed. Nothing here edits an expected value or treats a
vector by name.
"""
import argparse
import copy
import json
from pathlib import Path
import random
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
from kernel import DEFAULT_BOUNDARY_PARAMS, chart_id, chart_state, derivation_trace, schema
from kernel.dasha import serial
from kernel.positions import ayanamsa, lords_at
from kernel.tables import CIRCLE, GRAHAS, HORARY, NODES, PORT_GRAHAS, RELATIONS, TOPICS, TRANSIT_BODY, WEEKDAYS

VECTORS=ROOT/'tests/golden_vectors.json'
SCHEMAS=ROOT/'specs/schemas'
MISSING=object()
RANDOM_CHARTS=300

def at(value,pointer):
    """RFC 6901."""
    for part in pointer.split('/')[1:]:
        part=part.replace('~1','/').replace('~0','~')
        try:
            value=value[int(part)] if isinstance(value,list) else value[part]
        except (KeyError,IndexError,TypeError,ValueError):
            return MISSING
    return value

def same(a,b):
    """Equality that keeps true apart from 1."""
    return json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)

def has_members(whole,part):
    return isinstance(whole,dict) and all(k in whole and same(whole[k],v) for k,v in part.items())

def matches(got,expected):
    """match_semantics of golden_vectors.json."""
    how,want=expected.get('match'),expected.get('value')
    if how=='absent':
        return got is MISSING
    if got is MISSING:
        return False
    if how is None:
        return same(got,want)
    if not isinstance(got,list):
        return False
    if how=='contains':
        return all(any(same(g,w) for g in got) for w in want)
    if how=='excludes':
        return not any(same(g,w) for g in got for w in want)
    if how=='contains_objects':
        return all(any(has_members(g,w) for g in got) for w in want)
    if how=='excludes_objects':
        return not any(has_members(g,w) for g in got for w in want)
    raise ValueError(f'unknown match: {how}')

def sections_due(state,inputs):
    """K0.3, written out again here so that it checks the kernel and does not repeat it."""
    ports=inputs['input_ports']
    number,sky,day=ports['cast'],ports['astronomical'] or {},ports['calendrical']
    placed=sky.get('grahas',{})
    cusps=bool(number and day and 'cusps_tropical_arcsec' in sky)
    full=all(g in placed for g in PORT_GRAHAS)
    moon=bool(day and 'moon' in placed)
    asc='actual_ascendant_tropical_arcsec' in sky
    question=inputs.get('question')
    base=(question or {}).get('base_house') or RELATIONS.get((question or {}).get('person'),1)
    row=TOPICS[question['topic']] if question else None
    significators=cusps and full
    due={
        '/sub_lord_tables':bool(number),
        '/rasi_bhava_core':bool(day),
        '/rasi_bhava_core/ascendant':bool(number and day),
        '/rasi_bhava_core/cusps':cusps,
        '/rasi_bhava_core/grahas':bool(day and placed),
        '/vimshottari_dasha':bool(day and (moon or 'stated_balance' in inputs)),
        '/ruling_planets/roles':moon and asc,
        '/ruling_planets/members':moon and asc and full,
        '/significators':significators,
        '/significators/judgment':significators and 'judgment_houses' in inputs,
        '/badhaka_maraka':bool(number) and (base==1 or cusps),
        '/badhaka_maraka/badhaka_significators':bool(number) and significators,
        '/topic_judgment':bool(significators and question),
        '/event_timing':bool(significators and question and (
            asc if row['timing_source']=='ruling_planets' else row['timing_houses'] is not None)),
    }
    return [f'{p} {"missing" if want else "should be absent"}' for p,want in due.items() if (at(state,p) is not MISSING)!=want]

def check_chart(boundary_params,inputs,profile):
    """Schemas and sections for one chart. Returns the state and what is wrong with it."""
    state=chart_state(boundary_params,inputs,profile)
    trace=derivation_trace(state,inputs)
    wrong=[f'ChartInputs {e}' for e in schema.errors(inputs,schema.load(SCHEMAS/'chart_inputs.schema.json'))]
    wrong+=[f'ChartState {e}' for e in schema.errors(state,schema.load(SCHEMAS/'chart_state.schema.json'))]
    wrong+=[f'DerivationTrace {e}' for e in schema.errors(trace,schema.load(SCHEMAS/'derivation_trace.schema.json'))]
    if trace['chart_id']!=state['chart_id']:
        wrong.append('trace has another chart_id')
    if 'error' not in state:
        wrong+=sections_due(state,inputs)
    return state,wrong

def run_vectors(vectors,kernel=check_chart):
    report=dict(vectors=len(vectors),vectors_passing=0,values=0,values_passing=0,chart_ids_matching=0,schemas_clean=0,failures=[])
    states=[]
    for v in vectors:
        state,wrong=kernel(v['boundary_params'],v['inputs'],v['lineage_profile'])
        states.append(state)
        good=state['chart_id']==v['chart_id']
        report['chart_ids_matching']+=good
        report['schemas_clean']+=not wrong
        problems=list(wrong) if good else ['chart_id differs',*wrong]
        for pointer,expected in v['expected'].items():
            report['values']+=1
            got=at(state,pointer)
            if matches(got,expected):
                report['values_passing']+=1
            else:
                shown='nothing' if got is MISSING else json.dumps(got)[:300]
                problems.append(f'{pointer}: expected {expected.get("match","")} {json.dumps(expected.get("value"))[:300]}, got {shown}')
        if problems:
            report['failures'].append({'vector_id':v['vector_id'],'problems':problems})
        else:
            report['vectors_passing']+=1
    return report,states

def random_chart(rng):
    """A full chart with every input, so that the invariants see more than the printed ones."""
    year=rng.choice([rng.randint(1840,2001),rng.randint(2002,2100)])
    number=rng.randint(1,249)
    first=HORARY[number]['start_arcsec']
    cuts=sorted(rng.sample(range(1,CIRCLE//2),5))
    cusps={h:(first+ayanamsa(year)+c)%CIRCLE for h,c in zip((2,3,4,5,6),cuts)}
    port={f'house_{h}':x for h,x in ((2,cusps[2]),(3,cusps[3]),(10,(cusps[4]+CIRCLE//2)%CIRCLE),
                                     (11,(cusps[5]+CIRCLE//2)%CIRCLE),(12,(cusps[6]+CIRCLE//2)%CIRCLE))}
    spot=lambda: rng.choice([rng.randrange(CIRCLE),(HORARY[rng.randint(1,249)]['start_arcsec']+ayanamsa(year))%CIRCLE])
    date=lambda y: {'year':y,'month':rng.randint(1,12),'day':rng.randint(1,28)}
    question={'topic':rng.choice(list(TOPICS)),'event_date':date(year+rng.randint(0,30))}
    if rng.random()<.5: question['horizon']=rng.choice(list(TRANSIT_BODY))
    who=rng.random()
    if who<.3: question['person']=rng.choice(list(RELATIONS))
    elif who<.6: question['base_house']=rng.randint(1,12)
    transits=[]
    for _ in range(12):
        start=date(year+rng.randint(0,40))
        transits.append({'body':rng.choice(list(TRANSIT_BODY.values())),'number':rng.randint(1,249),'start':start,
                         'end':{**start,'day':min(28,start['day']+rng.randint(0,9))}})
    inputs={'input_ports':{
        'cast':{'horary_number':number},
        'calendrical':{'civil_date':date(year),'weekday':rng.choice(WEEKDAYS),'before_sunrise':rng.random()<.5},
        'astronomical':{'node_model':'mean','cusps_tropical_arcsec':port,'actual_ascendant_tropical_arcsec':spot(),'transits':transits,
                        'grahas':{g:{'tropical_longitude_arcsec':spot(),'is_retrograde':rng.random()<.4} for g in PORT_GRAHAS}}},
        'judgment_houses':rng.sample(range(1,13),rng.randint(1,4)),'question':question}
    return {**DEFAULT_BOUNDARY_PARAMS,'ruling_planet_roles':rng.choice(('five','four'))},inputs,'ksk_reader_vi'

# Invariants. Each takes (state, inputs, boundary_params) and returns True, or is about the tables and takes nothing.
def shifted(inputs,by):
    """Move every tropical port value by the same number of arcseconds."""
    moved=copy.deepcopy(inputs)
    sky=moved['input_ports']['astronomical']
    for h in sky.get('cusps_tropical_arcsec',{}):
        sky['cusps_tropical_arcsec'][h]=(sky['cusps_tropical_arcsec'][h]+by)%CIRCLE
    for g in sky.get('grahas',{}).values():
        g['tropical_longitude_arcsec']=(g['tropical_longitude_arcsec']+by)%CIRCLE
    if 'actual_ascendant_tropical_arcsec' in sky:
        sky['actual_ascendant_tropical_arcsec']=(sky['actual_ascendant_tropical_arcsec']+by)%CIRCLE
    return moved

def inv_09(s,inputs,params):
    """The ayanamsa itself is moved with the port, for this check only."""
    import kernel.positions as positions
    if not inputs['input_ports']['astronomical'] or 'rasi_bhava_core' not in s:
        return True
    by,real=1234,positions.ayanamsa
    positions.ayanamsa=lambda year: real(year)+by
    try:
        t=chart_state(params,shifted(inputs,by),'ksk_reader_vi')
    finally:
        positions.ayanamsa=real
    def rest(x):
        core={k:v for k,v in x['rasi_bhava_core'].items() if k!='ayanamsa_arcsec'}
        if 'ascendant' in core:
            core['ascendant']=core['ascendant']['sidereal_arcsec']
        return {**{k:v for k,v in x.items() if k!='chart_id'},'rasi_bhava_core':core}
    return rest(s)==rest(t)

def inv_10(s,*_):
    v=s.get('vimshottari_dasha')
    if not v: return True
    edge=lambda p,k: serial(p[k])
    chain=lambda ps: all(edge(a,'end')==edge(b,'start') for a,b in zip(ps,ps[1:]))
    spans=lambda p,parts: edge(parts[0],'start')==edge(p,'start') and edge(parts[-1],'end')==edge(p,'end') and chain(parts)
    d=v['dashas']
    return (edge(d[-1],'end')-edge(d[0],'start')==43200 and chain(d) and all(spans(x,x['bhuktis']) for x in d)
            and all(spans(b,b['antaras']) for x in d for b in x['bhuktis']))

def inv_11(s,inputs,_):
    v=s.get('vimshottari_dasha')
    if not v: return True
    b,j=v['balance'],serial(inputs['input_ports']['calendrical']['civil_date'])
    days=b['years']*360+b['months']*30+b['days']
    held=lambda ps: [p for p in ps if serial(p['start'])<=j<serial(p['end'])]
    d,=held(v['dashas']); u,=held(d['bhuktis']); a,=held(u['antaras'])
    first=v['dashas'][0]
    return 0<=days<=serial(first['end'])-serial(first['start']) and v['running']=={'dasha':d['lord'],'bhukti':u['lord'],'antara':a['lord']}

def of_significators(check):
    return lambda s,*_: 'significators' not in s or check(s['significators'],s)

def inv_13(g,_):
    return all(set(h['all'])=={*h['tier_a'],*h['tier_b'],*h['tier_c'],*h['tier_d'],*h['node_agency']}
               and not set(h['node_agency'])&{*h['tier_a'],*h['tier_b'],*h['tier_c'],*h['tier_d']}
               and not set(h['tier_e'])&set(h['all']) for h in g['by_house'])

def inv_16(s,*_):
    r=s.get('ruling_planets',{})
    if 'members' not in r: return True
    fruitful=[m for m in r['members'] if not m['rejected']]
    ranks=[m['strength_rank'] for m in fruitful if m['strength_rank'] is not None]
    best=next((m['graha'] for m in fruitful if ranks and m['strength_rank']==min(ranks)),None)
    return r['fruitful']==[m['graha'] for m in fruitful] and len(set(ranks))==len(ranks) and r['strongest']==best

def inv_17(s,*_):
    j=s.get('significators',{}).get('judgment',{})
    common=set(j.get('common_with_ruling_planets',()))
    return not common or common<=set(j['fruitful'])&set(s['ruling_planets']['fruitful'])

def inv_18(s,inputs,params):
    turned=lambda v: {k:turned(v[k]) for k in reversed(v)} if isinstance(v,dict) else v
    others=[chart_id({**params,'rounding':'x'},inputs,'ksk_reader_vi'),chart_id(params,{**inputs,'judgment_houses':[1,2,3,4,5]},'ksk_reader_vi'),
            chart_id(params,inputs,'another')]
    return chart_id(turned(params),turned(inputs),'ksk_reader_vi')==s['chart_id'] and s['chart_id'] not in others

def keys(v):
    if isinstance(v,dict): return set(v).union(*map(keys,v.values())) if v else set()
    return set().union(*map(keys,v)) if isinstance(v,list) and v else set()

TRACE_KEYS={'steps',*schema.load(SCHEMAS/'derivation_trace.schema.json')['properties']['steps']['items']['properties']}

def inv_20(s,*_):
    lists=[a[k] for a in s.get('significators',{}).get('node_agents',{}).values() for k in ('conjoined','aspecting')]
    lists+=[m['represents'][k] for m in s.get('ruling_planets',{}).get('members',()) for k in ('conjoined','aspecting')]
    return not any(n in found for found in lists for n in NODES)

def inv_21(s,*_):
    b=s.get('badhaka_maraka')
    if not b: return True
    count=lambda h: (h-b['base_house'])%12+1
    return count(b['badhaka_house'])=={'movable':11,'fixed':9,'common':7}[b['sign_class']] and list(map(count,b['maraka_houses']))==[2,7]

def inv_22(s,inputs,_):
    e=s.get('event_timing',{})
    if 'joint_periods' not in e: return True
    j,chosen=serial(inputs['input_ports']['calendrical']['civil_date']),set(e['selected'])
    due=[(d['lord'],b['lord'],a['lord'],a['start'],a['end']) for d in s['vimshottari_dasha']['dashas'] for b in d['bhuktis'] for a in b['antaras']
         if {d['lord'],b['lord'],a['lord']}<=chosen and serial(a['end'])>j]
    return [(p['dasha'],p['bhukti'],p['antara'],p['start'],p['end']) for p in e['joint_periods']]==due==sorted(due,key=lambda p:serial(p[3]))

def inv_23(s,*_):
    e=s.get('event_timing')
    if not e: return True
    full,part=set(e['transit_rows']),set(e['transit_rows_without_sign'])
    return not full&part and full|part=={n for n,r in HORARY.items() if {r['star_lord'],r['sub_lord']}<=set(e['selected'])}

def inv_24(s,*_):
    e=s.get('event_timing')
    if not e: return True
    chosen,ruling=set(e['selected']),set(s.get('ruling_planets',{}).get('fruitful',()))
    return (not chosen&{*e.get('rejected',()),*e.get('dropped',())}
            and (e['basis']!='common' or chosen<=ruling&set(e['significators'])) and (e['basis']!='ruling_planets' or chosen==ruling))

def inv_25(s,*_):
    q=s.get('topic_judgment')
    if not q: return True
    good=[d['outcome']=='PROMISED' for d in q['deciders']]
    want={'all':all,'any':any}[TOPICS[q['topic']]['combine']](good) if good else None
    return (not q['delayed'] or q['outcome']=='PROMISED') and (want is None or (q['outcome']=='PROMISED')==want)

def inv_26(s,inputs,params):
    if 'question' not in inputs: return True
    bare=chart_state(params,{k:v for k,v in inputs.items() if k!='question'},'ksk_reader_vi')
    return all(s.get(k)==bare.get(k) for k in ('sub_lord_tables','rasi_bhava_core','vimshottari_dasha','ruling_planets','significators'))

ROWS=list(HORARY.values())
EDGES=[x%CIRCLE for r in ROWS for x in (r['start_arcsec'],r['end_arcsec']-1)]
subs=lambda star: [(lords_at(x)['sub_lord'],x) for x in range(star*48000,(star+1)*48000,400)]
def sub_edges(star):
    runs=[]
    for lord,x in subs(star):
        if not runs or runs[-1]!=lord: runs.append(lord)
    return runs

TABLE_INVARIANTS={
    'INV-01':lambda: ROWS[0]['start_arcsec']==0 and ROWS[-1]['end_arcsec']==CIRCLE and len(ROWS)==249
        and all(a['end_arcsec']==b['start_arcsec'] for a,b in zip(ROWS,ROWS[1:])),
    'INV-02':lambda: all(len(sub_edges(s))==9 for s in range(27)) and sum(len(sub_edges(s)) for s in range(27))==243
        and sum(a['sub_lord']==b['sub_lord'] and a['star']==b['star'] for a,b in zip(ROWS,ROWS[1:]))==6,
    'INV-03':lambda: all(lords_at(x)[k]==lords_at((x+432000)%CIRCLE)[k] for x in EDGES for k in ('star_lord','sub_lord')),
    'INV-04':lambda: all(all(lords_at(x)[k]==r[k] for k in ('sign','sign_lord','star','star_lord','sub_lord'))
                         for r in ROWS for x in (*range(r['start_arcsec'],r['end_arcsec'],97),r['end_arcsec']-1)),
    'INV-08':lambda: all(ayanamsa(y+1)-ayanamsa(y) in ((0,60) if y<2001 else (50,51)) for y in range(1840,3000)),
}
CHART_INVARIANTS={
    'INV-05':lambda s,*_: all((c[h+6]['longitude_arcsec']-c[h]['longitude_arcsec'])%CIRCLE==CIRCLE//2
                              for c in [s.get('rasi_bhava_core',{}).get('cusps')] if c for h in range(6)),
    'INV-06':lambda s,*_: all(sum((c[(i+1)%12]['longitude_arcsec']-c[i]['longitude_arcsec'])%CIRCLE for i in range(12))==CIRCLE
                              and all(sum((x-c[i]['longitude_arcsec'])%CIRCLE<(c[(i+1)%12]['longitude_arcsec']-c[i]['longitude_arcsec'])%CIRCLE
                                          for i in range(12))==1 for x in range(0,CIRCLE,9973))
                              for c in [s.get('rasi_bhava_core',{}).get('cusps')] if c),
    'INV-07':lambda s,*_: all((g['ketu']['longitude_arcsec']-g['rahu']['longitude_arcsec'])%CIRCLE==CIRCLE//2
                              for g in [s.get('rasi_bhava_core',{}).get('grahas',{})] if 'rahu' in g),
    'INV-09':inv_09,'INV-10':inv_10,'INV-11':inv_11,
    'INV-12':of_significators(lambda g,_: all((p in g['by_house'][h-1]['all'])==(h in g['by_graha'][p]) for p in GRAHAS for h in range(1,13))),
    'INV-13':of_significators(inv_13),
    'INV-14':of_significators(lambda g,s: all({s['rasi_bhava_core']['grahas'][p]['house'],*(c['house'] for c in s['rasi_bhava_core']['cusps'] if c['owner']==p)}
                                              <=set(g['by_graha'][p]) for p in GRAHAS)),
    'INV-15':lambda s,*_: not any(s.get('rasi_bhava_core',{}).get('grahas',{}).get(g,{}).get('retrograde') for g in ('sun','moon','rahu','ketu')),
    'INV-16':inv_16,'INV-17':inv_17,'INV-18':inv_18,
    'INV-19':lambda s,*_: not keys(s)&TRACE_KEYS,
    'INV-20':inv_20,'INV-21':inv_21,'INV-22':inv_22,'INV-23':inv_23,'INV-24':inv_24,'INV-25':inv_25,'INV-26':inv_26,
}

def run_invariants(names,charts):
    """charts: (state, inputs, boundary_params). Errors carry no sections and are left out."""
    report=dict(invariants=len(names),invariants_passing=0,charts=len(charts),failures=[])
    for name in names:
        if name in TABLE_INVARIANTS:
            broken=[] if TABLE_INVARIANTS[name]() else ['the tables']
        elif name in CHART_INVARIANTS:
            broken=[s['chart_id'] for s,i,p in charts if not CHART_INVARIANTS[name](s,i,p)]
        else:
            broken=['no check is written for it']
        if broken:
            report['failures'].append({'invariant':name,'charts':broken[:5],'count':len(broken)})
        else:
            report['invariants_passing']+=1
    return report

def run(random_charts=RANDOM_CHARTS):
    suite=json.loads(VECTORS.read_text(encoding='utf-8'))
    vectors,states=run_vectors(suite['vectors'])
    charts=[(s,v['inputs'],v['boundary_params']) for s,v in zip(states,suite['vectors']) if 'error' not in s]
    rng=random.Random(249)
    wrong=[]
    for _ in range(random_charts):
        params,inputs,profile=random_chart(rng)
        state,problems=check_chart(params,inputs,profile)
        if problems or 'error' in state:
            wrong.append({'chart_id':state['chart_id'],'problems':problems or [state['error']['code']]})
        charts.append((state,inputs,params))
    invariants=run_invariants([i['id'] for i in suite['invariants']],charts)
    return {'passed':not (vectors['failures'] or invariants['failures'] or wrong),'vectors':vectors,'invariants':invariants,
            'random_charts':{'charts':random_charts,'failures':wrong}}

def main():
    p=argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--json',action='store_true')
    args=p.parse_args()
    r=run()
    if args.json:
        print(json.dumps(r,indent=1))
    else:
        v,i=r['vectors'],r['invariants']
        print(f"vectors      {v['vectors_passing']}/{v['vectors']}")
        print(f"values       {v['values_passing']}/{v['values']}")
        print(f"chart_id     {v['chart_ids_matching']}/{v['vectors']}")
        print(f"schemas      {v['schemas_clean']}/{v['vectors']} (ChartInputs, ChartState, DerivationTrace, sections of K0.3)")
        print(f"invariants   {i['invariants_passing']}/{i['invariants']} on {i['charts']} charts, {r['random_charts']['charts']} of them random")
        for f in (v['failures']+i['failures']+r['random_charts']['failures'])[:20]:
            print('FAIL',json.dumps(f)[:900])
    return 0 if r['passed'] else 1

if __name__=='__main__':
    sys.exit(main())
