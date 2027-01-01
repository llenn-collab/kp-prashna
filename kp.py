#!/usr/bin/env python3
"""KP Prashna: CLI only; JSON stdout, diagnostics stderr."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'01_calculation'))
from divisions import table,entry
from engine import calculate_chart
from request import PrashnaRequest
from conventions import AYANAMSA_MODELS,LATITUDE_MODELS,OBLIQUITY_MODELS,TIME_SCALE_MODELS,HOUSE_FRAME_MODELS
import swisseph as swe

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='command',required=True)
    sub.add_parser('table',help='all 249 subdivisions')
    n=sub.add_parser('number',help='one numbered interval')
    n.add_argument('number',type=int)
    c=sub.add_parser('chart',help='numbered chart at judgment place and time')
    c.add_argument('--number',required=True,type=int)
    c.add_argument('--at',required=True,type=datetime.fromisoformat,help='ISO-8601 timestamp with offset')
    c.add_argument('--lat',required=True,type=float)
    c.add_argument('--lon',required=True,type=float)
    c.add_argument('--ayanamsa',choices=AYANAMSA_MODELS,default='kp')
    c.add_argument('--ayanamsa-deg',type=float,help='fixed override in the selected model equinox')
    c.add_argument('--cusp-latitude',choices=LATITUDE_MODELS,default='geographic')
    c.add_argument('--cusp-obliquity',choices=OBLIQUITY_MODELS,default='true')
    c.add_argument('--time-scale',choices=TIME_SCALE_MODELS,default='legacy-ut',help='civil UTC conversion or original UT approximation')
    c.add_argument('--house-frame',choices=HOUSE_FRAME_MODELS,default='native')
    q=c.add_mutually_exclusive_group()
    q.add_argument('--dasha-at',type=datetime.fromisoformat,help='explicit independent as-of instant with offset')
    q.add_argument('--dasha-now',action='store_true',help='snapshot the current UTC clock once for current periods; neither flag means chart epoch')
    c.add_argument('--include-auxiliary',action='store_true',help='separate outer planets and Fortune, excluded from classical significators')
    c.add_argument('--node',choices=['mean','true'],default='mean')
    c.add_argument('--ephemeris',choices=['swiss'],default='swiss',help='official Swiss Ephemeris data files only')
    c.add_argument('--ephe-path')
    c.add_argument('--dasha-year-days',type=float,default=365.25)
    a=p.parse_args()
    try:
        if a.command=='table':
            result=table()
        elif a.command=='number':
            result=entry(a.number)
        else:
            result=calculate_chart(PrashnaRequest(number=a.number,at=a.at,lat=a.lat,lon=a.lon,
                    mode=a.ayanamsa,override=a.ayanamsa_deg,node=a.node,ephemeris=a.ephemeris,
                    ephe_path=a.ephe_path,year_days=a.dasha_year_days,
                    cusp_latitude_model=a.cusp_latitude,cusp_obliquity_model=a.cusp_obliquity,time_scale_model=a.time_scale,
                    house_frame_model=a.house_frame,dasha_at=datetime.now(timezone.utc) if a.dasha_now else a.dasha_at,include_auxiliary=a.include_auxiliary))
        print(json.dumps(result,indent=2,allow_nan=False))
    except (ValueError,RuntimeError,ArithmeticError,OSError,swe.Error) as e:
        p.error(str(e))
if __name__=='__main__':
    main()

