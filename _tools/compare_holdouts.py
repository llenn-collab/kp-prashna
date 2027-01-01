#!/usr/bin/env python3
"""Offline H01-H04 conformance, with query-window evidence rather than invented app query times."""
from datetime import datetime,timedelta,timezone
from fractions import Fraction
from pathlib import Path
import argparse,json,math,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
from engine import chart
from vimshottari import YEARS,rotation,lunar_partition
SIGNS='ARI TAU GEM CAN LEO VIR LIB SCO SAG CAP AQU PIS'.split()
NAMES=dict(zip('SUN MOO MAR MER JUP VEN SAT RAH KET URA NEP PLU FOR'.split(),
              'Sun Moon Mars Mercury Jupiter Venus Saturn Rahu Ketu Uranus Neptune Pluto Fortune'.split()))
LEVELS=('mahadasha','antardasha','pratyantardasha','sookshma','prana')
LORD_FIELDS=('sign_lord','star_lord','sub_lord','sub_sub_lord')
GROUPS=('A_star_of_occupant','B_occupant','C_star_of_owner','D_owner')
RP_FIELDS=('actual_asc_sign','actual_asc_star','moon_sign','moon_star','civil_weekday_lord')
FIXTURE=ROOT/'02_verification/fixtures/stellar-H01-H04-reference.txt'
def degree(s,d):
    a,b,c=map(int,d.split(':'))
    if not 0<=a<30 or not 0<=b<60 or not 0<=c<60:
        raise ValueError('invalid reference angle')
    return SIGNS.index(s)*30+a+b/60+c/3600
def lords(s):
    return [NAMES[x] for x in s.split('/')]
def load(path=FIXTURE):
    cases=[]
    for block in Path(path).read_text().strip().split('\n\n'):
        lines=block.splitlines()
        label,number,at,lat,lon,place,zone,aya,digest=lines[0].split('|')
        f=dict(id=label,number=int(number),at=at,lat=float(lat),lon=float(lon),place=place,
               chart_timezone=zone,displayed_ayanamsa=aya,upload_sha256=digest,
               dasha_display_timezone='Asia/Kolkata',planets={},cusps=[],dasha={})
        for row in lines[1:]:
            x=row.split()
            k=x[0]
            if k in NAMES:
                f['planets'][NAMES[k]]=dict(longitude=degree(x[1],x[2]),house=int(x[3]),lords=lords(x[4]))
            elif k.isdigit():
                f['cusps'].append(dict(house=int(k),longitude=degree(x[1],x[2]),lords=lords(x[3]),
                    significators={key:[NAMES[a] for a in group.split(',') if a] for key,group in zip(GROUPS,x[4].split(';'))}))
            elif k=='TAs':
                f['actual_ascendant']=dict(longitude=degree(x[1],x[2]),lords=lords(x[3]))
            elif k=='RP':
                f['ruling']=dict(zip(RP_FIELDS,map(NAMES.get,x[1:])))
            elif k=='D':
                if len(x)>1:
                    f['dasha']={key:dict(lord=NAMES[x[i]],end=x[i+1]) for key,i in zip(LEVELS,range(1,11,2))}
            else: raise ValueError('unrecognized fixture line '+row)
        if set(f['planets'])!=set(NAMES.values()) or [r['house'] for r in f['cusps']]!=list(range(1,13)):
            raise ValueError('incomplete chart '+label)
        if f['dasha'] and set(f['dasha'])!=set(LEVELS):
            raise ValueError('incomplete dasha '+label)
        cases.append(f)
    return cases
def dt(s):
    return datetime.fromisoformat(s)
def query_window(f):
    """Prana interval from reported path duration and its endpoint; exact capture not known."""
    if not f['dasha']:return None
    duration=Fraction(36525,100)
    for i,key in enumerate(LEVELS):
        duration*=Fraction(YEARS[f['dasha'][key]['lord']],120 if i else 1)
    end=dt(f['dasha']['prana']['end'])
    start=end-timedelta(days=float(duration))
    return max(start,dt(f['at'])),end
def delta(a,b):
    return ((a-b+180)%360-180)*3600
def row(a,b):
    ac=a['longitude']; ref=b['longitude']
    return dict(actual_deg=ac,reference_deg=ref,error_arcsec=delta(ac,ref),
                display_error_arcsec=(round(ac*3600)-round(ref*3600)+648000)%1296000-648000,
                lords_match=sum(a[k]==v for k,v in zip(LORD_FIELDS,b['lords'])),
                actual_lords=[a[k] for k in LORD_FIELDS],reference_lords=b['lords'],
                house_match=a.get('house')==b.get('house'))
def maxabs(rows,key='error_arcsec'):
    return max(abs(x[key]) for x in rows)
def inferred_moon(f):
    """Invert first MD end from reference current MD, removing intervening full periods."""
    if not f['dasha']:return None
    at=dt(f['at'])
    n,first,_=lunar_partition(f['planets']['Moon']['longitude'])
    order=rotation(first)
    md=f['dasha']['mahadasha']
    before=sum(YEARS[x] for x in order[1:order.index(md['lord'])+1])
    first_end=dt(md['end'])-timedelta(days=before*365.25)
    cycle=timedelta(days=120*365.25)
    while first_end-at>cycle:first_end-=cycle
    while first_end<=at:first_end+=cycle
    remain=(first_end-at).total_seconds()/86400
    if not 0<remain<=YEARS[first]*365.25:
        raise ValueError(f"{f['id']} MD cannot be reconciled with chart Moon")
    width=360/27
    moon=(n+1)*width-remain/(YEARS[first]*365.25)*width
    return dict(moon_deg=moon,first_md_lord=first,first_md_end=first_end.isoformat())
def evaluate(f,d):
    p={k:row(d['planets'].get(k,d['auxiliary_points'].get(k)),v) for k,v in f['planets'].items()}
    c=[dict(house=b['house'],**row(a,b)) for a,b in zip(d['cusps'],f['cusps'])]
    asc=row(d['actual_ascendant'],f['actual_ascendant'])
    sig=sum(set(d['significators'][str(b['house'])][g])==set(b['significators'][g]) for b in f['cusps'] for g in GROUPS)
    rp=sum(d['ruling_factors'][k]==v for k,v in f['ruling'].items())
    v=d['vimshottari']
    dashas=[]
    if f['dasha']:
        for key in LEVELS:
            r=f['dasha'][key]
            a=v[key]
            if a is None:
                dashas.append(dict(level=key,actual_lord=None,reference_lord=r['lord'],error_seconds=None,reference_end=r['end']))
                continue
            end=dt(f['at'])+timedelta(days=a['end_jd']-d['julian_day_ut'])
            ref=dt(r['end'])
            dashas.append(dict(level=key,actual_lord=a['lord'],reference_lord=r['lord'],
                 actual_end=end.astimezone(ref.tzinfo).isoformat(),reference_end=r['end'],error_seconds=(end-ref).total_seconds()))
    inf=inferred_moon(f)
    phase=None
    if inf:
        phase=delta(d['planets']['Moon']['longitude'],inf['moon_deg'])
        inf['phase_residual_arcsec']=phase
        inf['effective_ayanamsa_deg']=(d['ayanamsa_deg']+phase/3600)%360
    physical=[x for k,x in p.items() if k!='Fortune']
    core=[x for k,x in p.items() if k in d['planets']]
    aux=[x for k,x in p.items() if k not in d['planets'] and k!='Fortune']
    complete=bool(dashas) and all(x['error_seconds'] is not None for x in dashas)
    maxd=max(abs(x['error_seconds']) for x in dashas) if complete else None
    lmatches=sum(x['actual_lord']==x['reference_lord'] for x in dashas)
    w=query_window(f)
    return dict(id=f['id'],input={k:f[k] for k in ('number','at','lat','lon','place','chart_timezone','upload_sha256')},
        query_window=[x.isoformat() for x in w] if w else None,query_capture_time_known=False,
        dasha_query_witness=d['dasha_query_local'],dasha_status=v.get('query_status'),
        source_ephemeris_revision=d['ephemeris_revision'],conventions=d['conventions'],
        maximum_core_planet_arcsec=maxabs(core),maximum_outer_planet_arcsec=maxabs(aux),
        maximum_planet_arcsec=maxabs(physical),maximum_cusp_arcsec=maxabs(c),
        maximum_planet_display_arcsec=maxabs(physical,'display_error_arcsec'),
        maximum_cusp_display_arcsec=maxabs(c,'display_error_arcsec'),
        actual_ascendant_error_arcsec=asc['error_arcsec'],fortune_error_arcsec=p['Fortune']['error_arcsec'],
        classical_lord_chain_matches=sum(x['lords_match'] for x in core+c),
        all_lord_chain_matches=sum(x['lords_match'] for x in list(p.values())+c+[asc]),
        core_occupancy_matches=sum(x['house_match'] for x in core),all_occupancy_matches=sum(x['house_match'] for x in p.values()),
        significator_groups_match=sig,ruling_factors_match=rp,maximum_dasha_error_seconds=maxd,
        dasha_lords_match=lmatches,phase_diagnostic=inf,planets=p,cusps=c,actual_ascendant=asc,dashas=dashas,
        angular_pass=maxabs(physical)<=1 and maxabs(c)<=1 and abs(asc['error_arcsec'])<=1,
        display_angular_pass=maxabs(physical,'display_error_arcsec')<=1 and maxabs(c,'display_error_arcsec')<=1 and abs(asc['display_error_arcsec'])<=1,
        dasha_pass=(maxd<=60 and lmatches==5) if complete else None)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fixture',type=Path,default=FIXTURE)
    p.add_argument('--output',type=Path,default=ROOT/'02_verification/stellar-holdouts.json')
    p.add_argument('--chart-dir',type=Path,default=ROOT/'02_verification/chart-catalogue/accuracy-lab/revised-H01-H04')
    p.add_argument('--no-gate',action='store_true')
    a=p.parse_args()
    cases=load(a.fixture)
    windows=[w for f in cases if (w:=query_window(f))]
    lower=max(w[0] for w in windows);upper=min(w[1] for w in windows)
    common=lower+(upper-lower)/2 if lower<upper else None
    if common is None:raise ValueError('no common query-window witness; compare separately')
    a.chart_dir.mkdir(parents=True,exist_ok=True)
    reports=[]
    experimental=[]
    for f in cases:
        d=chart(f['number'],dt(f['at']),f['lat'],f['lon'],mode='kp-new',node='mean',
                cusp_latitude_model='geocentric',time_scale_model='utc-tt',
                house_frame_model='apparent-civil',dasha_at=common,include_auxiliary=True)
        r=evaluate(f,d)
        # A reference-derived correction is diagnostic only. Fit the MD endpoint,
        # predict the remaining four endpoints without using their dates as fit targets.
        if r['phase_diagnostic']:
            fit=chart(f['number'],dt(f['at']),f['lat'],f['lon'],mode='kp-new',node='mean',
                cusp_latitude_model='geocentric',time_scale_model='utc-tt',
                house_frame_model='apparent-civil',dasha_at=common,include_auxiliary=True,
                override=r['phase_diagnostic']['effective_ayanamsa_deg'])
            fr=evaluate(f,fit)
            r['md_anchor_diagnostic']=dict(fit_field='mahadasha.end',independent_confirmation=False,
                maximum_heldout_dasha_error_seconds=max(abs(x['error_seconds']) for x in fr['dashas'][1:]),
                dasha_lords_match=fr['dasha_lords_match'],dashas=fr['dashas'],
                maximum_planet_arcsec=fr['maximum_planet_arcsec'],maximum_cusp_arcsec=fr['maximum_cusp_arcsec'])
        else:r['md_anchor_diagnostic']=None
        reports.append(r)
        fitted=chart(f['number'],dt(f['at']),f['lat'],f['lon'],mode='stellar-fit-v1',node='mean',
                cusp_latitude_model='geocentric',time_scale_model='legacy-ut',
                house_frame_model='apparent-civil',dasha_at=common,include_auxiliary=True)
        fr=evaluate(f,fitted)
        fr['planets_numbered_cusps_pass']=fr['maximum_planet_arcsec']<=1 and fr['maximum_cusp_arcsec']<=1
        experimental.append(fr)
        (a.chart_dir/(f['id']+'-experimental-fit.json')).write_text(json.dumps(fitted,indent=2,allow_nan=False)+'\n')
        (a.chart_dir/(f['id']+'-revised.json')).write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
        print(f"{f['id']} core={r['maximum_core_planet_arcsec']:.6f}\" all={r['maximum_planet_arcsec']:.6f}\" cusps={r['maximum_cusp_arcsec']:.6f}\" asc={r['actual_ascendant_error_arcsec']:.6f}\" fortune={r['fortune_error_arcsec']:.6f}\" lord chains={r['classical_lord_chain_matches']}/84 sig={r['significator_groups_match']}/48 dasha seconds={r['maximum_dasha_error_seconds']} lords={r['dasha_lords_match']}/5")
        print('  query window:',r['query_window'],'status:',r['dasha_status'])
        if r['md_anchor_diagnostic']:
            print('  MD-fitted diagnostic, other four max seconds:',r['md_anchor_diagnostic']['maximum_heldout_dasha_error_seconds'])
        print(f"  experimental fit: planets={fr['maximum_planet_arcsec']:.6f} arcsec; cusps={fr['maximum_cusp_arcsec']:.6f} arcsec; actual asc={fr['actual_ascendant_error_arcsec']:.6f} arcsec; dasha={fr['maximum_dasha_error_seconds']} sec")
    observed=all(r['angular_pass'] and r['classical_lord_chain_matches']==84 and
                 r['core_occupancy_matches']==9 and r['significator_groups_match']==48 and
                 r['ruling_factors_match']==5 and r['dasha_pass'] is not False for r in reports)
    strict=observed and all(r['dasha_pass'] is not None for r in reports)
    result=dict(tolerances=dict(arcsec=1,seconds=60),strict_full_pass=strict,observed_acceptance_pass=observed,reference_captures_known=False,
                reference_query_note='KP Stellar current query is not configurable. Witness selected from intersection of inferred Prana intervals, not a claimed capture timestamp. H01 dasha timestamps interpreted as IST because they exactly repeat Nashik reference at same UTC chart epoch.',
                common_query_interval=[lower.isoformat(),upper.isoformat()],common_query_witness=common.isoformat(),
                profiles='New KP mean planets, UTC-TT, WGS84 geocentric, apparent-civil house frame; no fitted correction',
                cases=reports,experimental_linear_fit=dict(
                  training=['H01','H02'],independent_conformance=False,
                  note='H03 was already examined; retrospective, not blind. H04 no dasha reference. Fit not default.',
                  observed_planets_numbered_cusps_and_available_dasha_pass=all(x['planets_numbered_cusps_pass'] and x['dasha_pass'] is not False for x in experimental),
                  cases=experimental))
    a.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    (a.chart_dir/'comparison.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print('Strict acceptance:', 'PASS' if strict else 'NOT MET / INCOMPLETE')
    print('Query witness',common.isoformat(),'is diagnostic only')
    return 0 if a.no_gate or strict else 1
if __name__=='__main__':
    sys.exit(main())
