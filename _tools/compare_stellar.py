#!/usr/bin/env python3
"""Offline differential validation against user-transcribed KP Stellar outputs.

The source-based model is never fitted. An explicitly labeled diagnostic fits
only the reference MD end; its four deeper periods are same-chart holdouts.
"""
import argparse
from datetime import datetime,timedelta
import json
from math import isfinite
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'01_calculation'))
from engine import chart
from vimshottari import YEARS,rotation

SIGNS=('Aries','Taurus','Gemini','Cancer','Leo','Virgo','Libra','Scorpio','Sagittarius','Capricorn','Aquarius','Pisces')
GRAHAS=('Sun','Moon','Mars','Mercury','Jupiter','Venus','Saturn','Rahu','Ketu')
LEVELS=('mahadasha','antardasha','pratyantardasha','sookshma','prana')
LORD_FIELDS=('sign_lord','star_lord','sub_lord','sub_sub_lord')
ANGLE_LIMIT=1.0
TIME_LIMIT=60.0

def parse_longitude(row):
    d,m,s=map(int,row['dms'].split(':'))
    if not (0<=d<30 and 0<=m<60 and 0<=s<60):
        raise ValueError('invalid sign-relative DMS')
    return SIGNS.index(row['sign'])*30+d+m/60+s/3600

def parse_time(value):
    dt=datetime.fromisoformat(value)
    if dt.utcoffset() is None:
        raise ValueError('reference timestamps require UTC offsets')
    return dt

def angle_delta(actual,reference):
    return ((actual-reference+180)%360-180)*3600

def display_delta(actual,reference):
    return (round(actual*3600)-round(reference*3600)+648000)%1296000-648000

def load_fixture(path):
    f=json.loads(Path(path).read_text())
    a=f['input']
    parse_time(a['at'])
    if a['node'] not in ('mean','true') or a['house_system']!='Placidus':
        raise ValueError('unsupported reference node/house convention')
    if a['reference_ayanamsa']!='KP New':
        raise ValueError('comparison requires KP New reference')
    if set(f['planets'])!=set(GRAHAS):
        raise ValueError('reference must include all nine grahas')
    if [c['house'] for c in f['cusps']]!=list(range(1,13)):
        raise ValueError('reference must include ordered cusps 1 through 12')
    for row in [*f['planets'].values(),*f['cusps']]:
        parse_longitude(row)
        if len(row['lords'])!=4 or any(x not in YEARS for x in row['lords']):
            raise ValueError('reference lord chain must have four valid lords')
        if type(row['house']) is not int or not 1<=row['house']<=12:
            raise ValueError('invalid reference house')
    if set(f['dasha'])!=set(LEVELS):
        raise ValueError('reference must include all five dasha levels')
    at=parse_time(a['at'])
    for k in LEVELS:
        d=f['dasha'][k]
        if d['lord'] not in YEARS or parse_time(d['end'])<=at:
            raise ValueError('invalid active reference dasha')
    if any(parse_time(f['dasha'][b]['end'])>parse_time(f['dasha'][a]['end']) for a,b in zip(LEVELS,LEVELS[1:])):
        raise ValueError('reference active dasha endpoints must be nested')
    required=('actual_asc_sign','actual_asc_star','moon_sign','moon_star','sunrise_weekday_lord')
    if set(f['ruling'])!=set(required) or any(v not in YEARS for v in f['ruling'].values()):
        raise ValueError('reference ruling factor set incomplete')
    return f

def evaluate(d,f):
    at=parse_time(f['input']['at'])
    jd=d['julian_day_ut']
    def position(actual,ref,name):
        expected=parse_longitude(ref)
        return dict(name=name,actual_deg=actual['longitude'],reference_deg=expected,
                    error_arcsec=angle_delta(actual['longitude'],expected),
                    display_error_arcsec=display_delta(actual['longitude'],expected),
                    actual_lords=[actual[k] for k in LORD_FIELDS],reference_lords=ref['lords'],
                    actual_house=actual['house'],reference_house=ref['house'])
    planets=[position(d['planets'][name],f['planets'][name],name) for name in GRAHAS]
    cusps=[position(a,b,str(b['house'])) for a,b in zip(d['cusps'],f['cusps'])]
    dashas=[]
    for key in LEVELS:
        a=d['vimshottari'][key]; b=f['dasha'][key]
        actual=at+timedelta(days=a['end_jd']-jd)
        reference=parse_time(b['end'])
        dashas.append(dict(level=key,actual_lord=a['lord'],reference_lord=b['lord'],
                          actual_end=actual.isoformat(),reference_end=b['end'],
                          error_seconds=(actual-reference).total_seconds()))
    pl=max(abs(x['error_arcsec']) for x in planets)
    cu=max(abs(x['error_arcsec']) for x in cusps)
    dt=max(abs(x['error_seconds']) for x in dashas)
    chains=sum(a==b for row in planets+cusps for a,b in zip(row['actual_lords'],row['reference_lords']))
    houses=sum(x['actual_house']==x['reference_house'] for x in planets)
    rulings=sum(d['ruling_factors'][k]==v for k,v in f['ruling'].items())
    lord_matches=sum(x['actual_lord']==x['reference_lord'] for x in dashas)
    return dict(ayanamsa_deg=d['ayanamsa_deg'],conventions=d['conventions'],
                ephemeris_revision=d['ephemeris_revision'],
                max_planet_error_arcsec=pl,max_cusp_error_arcsec=cu,
                max_planet_display_error_arcsec=max(abs(x['display_error_arcsec']) for x in planets),
                max_cusp_display_error_arcsec=max(abs(x['display_error_arcsec']) for x in cusps),
                max_dasha_error_seconds=dt,dasha_lord_matches=lord_matches,
                lord_chain_matches=chains,house_occupancy_matches=houses,ruling_factor_matches=rulings,
                angular_pass=pl<=ANGLE_LIMIT and cu<=ANGLE_LIMIT,
                dasha_pass=dt<=TIME_LIMIT and lord_matches==5,
                strict_pass=pl<=ANGLE_LIMIT and cu<=ANGLE_LIMIT and dt<=TIME_LIMIT and lord_matches==5 and chains==84 and houses==9 and rulings==5,
                planets=planets,cusps=cusps,dashas=dashas)

def infer_md_phase(f,source_chart):
    """Invert only the observed MD end. Do not fit other periods or geometry."""
    at=parse_time(f['input']['at'])
    ref=f['dasha']['mahadasha']
    lord=ref['lord']
    width=360/27
    printed=parse_longitude(f['planets']['Moon'])
    star=int(printed/width)
    # The reference Moon at a rounded boundary is ambiguous. Refuse rather than guess.
    if rotation('Ketu')[star%9]!=lord or f['planets']['Moon']['lords'][1]!=lord:
        raise ValueError('reference Moon and Mahadasha do not identify the same nakshatra')
    remaining_days=(parse_time(ref['end'])-at).total_seconds()/86400
    year=source_chart['vimshottari']['year_days']
    if not 0<remaining_days<=YEARS[lord]*year:
        raise ValueError('reference Mahadasha balance outside its duration')
    moon=(star+1)*width-remaining_days/(YEARS[lord]*year)*width
    if abs(angle_delta(moon,printed))>2:
        raise ValueError('reference MD inversion incompatible with displayed Moon or year length')
    effective=(source_chart['ayanamsa_deg']+angle_delta(source_chart['planets']['Moon']['longitude'],moon)/3600)%360
    return moon,effective

def compare(f):
    a=f['input']
    args=(a['number'],parse_time(a['at']),a['lat'],a['lon'])
    default=chart(*args,node=a['node'])
    options=dict(mode='kp-new',node=a['node'],cusp_latitude_model='geocentric')
    source_legacy_ut=chart(*args,**options)
    options['time_scale_model']='utc-tt'
    candidate=chart(*args,**options)
    moon,effective=infer_md_phase(f,candidate)
    fitted=chart(*args,override=effective,**options)
    legacy,source_ut,source,calibrated=(evaluate(d,f) for d in (default,source_legacy_ut,candidate,fitted))
    calibrated.update(fit_field='mahadasha.end',independent_confirmation=False,
                      inferred_moon_deg=moon,effective_mean_ayanamsa_deg=effective,
                      max_heldout_dasha_error_seconds=max(abs(x['error_seconds']) for x in calibrated['dashas'][1:]))
    # MD-end minus AD-end is independent of the initial lunar phase.
    md=f['dasha']['mahadasha']; ad=f['dasha']['antardasha']
    order=rotation(md['lord']); remaining=sum(YEARS[x] for x in order[order.index(ad['lord'])+1:])
    implied_year_days=None if not remaining else (
        (parse_time(md['end'])-parse_time(ad['end'])).total_seconds()/86400
        / (YEARS[md['lord']]*remaining/120))
    report=dict(reference=f['input'],reference_source=f['source'],
                tolerance=dict(angle_arcsec=ANGLE_LIMIT,dasha_seconds=TIME_LIMIT),
                strict_source_pass=source['strict_pass'],legacy=legacy,source_legacy_ut=source_ut,source=source,calibrated=calibrated,
                implied_dasha_year_days=implied_year_days,
                source_lunar_phase_error_arcsec=angle_delta(candidate['planets']['Moon']['longitude'],moon),
                note='Raw angular errors are relative to integer-arcsecond displayed values; the reference rounding policy is unknown. MD fit is a same-chart diagnostic, not independent conformance.')
    return report,dict(legacy=default,source_legacy_ut=source_legacy_ut,source=candidate,calibrated=fitted)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fixture',type=Path,default=ROOT/'02_verification/fixtures/kp-stellar-117.json')
    p.add_argument('--output',type=Path,default=ROOT/'02_verification/stellar-conformance.json')
    p.add_argument('--chart-dir',type=Path,help='optionally save all three complete chart JSON results')
    p.add_argument('--no-gate',action='store_true',help='diagnostic execution only; do not certify the source model')
    a=p.parse_args()
    try:
        f=load_fixture(a.fixture)
        report,charts=compare(f)
        a.output.parent.mkdir(parents=True,exist_ok=True)
        a.output.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
        if a.chart_dir:
            a.chart_dir.mkdir(parents=True,exist_ok=True)
            for label,d in charts.items():
                (a.chart_dir/f"KP-{f['input']['number']}-{label}.json").write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
        for label in ('legacy','source_legacy_ut','source','calibrated'):
            r=report[label]
            print(f"{label:16s} planets={r['max_planet_error_arcsec']:.6f} arcsec; cusps={r['max_cusp_error_arcsec']:.6f} arcsec; dasha={r['max_dasha_error_seconds']:.6f} sec; lords={r['lord_chain_matches']}/84")
        print('Source strict acceptance:', 'PASS' if report['strict_source_pass'] else 'NOT MET')
        print('Reference-calibrated diagnostic is not independent acceptance.')
        print('Report:',a.output)
        return 0 if a.no_gate or report['strict_source_pass'] else 1
    except (OSError,ValueError,RuntimeError,KeyError,TypeError,ArithmeticError) as e:
        p.error(str(e))
if __name__=='__main__':
    sys.exit(main())

