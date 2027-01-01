"""Compose a coherent numbered Prashna chart; no direct native library state."""
from datetime import timezone
from divisions import chain,entry
from vimshottari import dasha_balance,vimshottari
from request import PrashnaRequest
from ephemeris import judgment_sky
from geometry import numbered_cusps,house_of

def _significators(cusps,planets):
    result={}
    for item in cusps:
        h=item['house']
        occupants=[p for p,v in planets.items() if v['house']==h]
        owner=item['sign_lord']
        result[str(h)]={'A_star_of_occupant':[p for p,v in planets.items() if v['star_lord'] in occupants],
                       'B_occupant':occupants,
                       'C_star_of_owner':[p for p,v in planets.items() if v['star_lord']==owner],
                       'D_owner':[owner]}
    return result

def calculate_chart(request: PrashnaRequest):
    """One validated request, one verified sky, one JSON-compatible result."""
    if not isinstance(request,PrashnaRequest):
        raise TypeError('calculate_chart requires a PrashnaRequest')
    row=entry(request.number)
    sky=judgment_sky(request)
    cusps,armc=numbered_cusps(row['start_arcsec']/3600,sky.cusp_latitude_deg,sky.cusp_ayanamsa_deg,sky.cusp_obliquity_deg)
    planets={}
    for graha in sky.grahas:
        x=graha.longitude
        planets[graha.name]=dict(longitude=x,speed_deg_per_day=graha.speed_deg_per_day,
                                 retrograde=graha.speed_deg_per_day<0,ephemeris_source=graha.source,
                                 house=house_of(x,cusps),**chain(x))
    c=[dict(house=i+1,longitude=x,**chain(x)) for i,x in enumerate(cusps)]
    asc=chain(sky.actual_ascendant)
    moon=planets['Moon']
    query_jd = None
    if request.dasha_at is not None:
        elapsed = (request.dasha_at.astimezone(timezone.utc)-request.utc).total_seconds()/86400
        query_jd = sky.julian_day_ut + elapsed
    result = dict(schema_version=1,number=request.number,division=row,
                judgment_local=request.at.isoformat(),judgment_utc=request.utc.isoformat(),
                julian_day_ut=sky.julian_day_ut,julian_day_utc=sky.julian_day_utc,julian_day_tt=sky.julian_day_tt,
                latitude=request.lat,longitude=request.lon,
                ayanamsa_deg=sky.ayanamsa_deg,ayanamsa_mode='override' if request.override is not None else request.mode,
                conventions={'ayanamsa_model':request.mode,'zodiac_equinox':request.convention.zodiac_equinox,
                             'cusp_latitude_model':request.cusp_latitude_model,'cusp_latitude_deg':sky.cusp_latitude_deg,
                             'cusp_obliquity_model':request.cusp_obliquity_model,'cusp_obliquity_deg':sky.cusp_obliquity_deg,
                             'time_scale_model':request.time_scale_model},
                ephemeris=request.ephemeris,ephemeris_files=list(sky.files),ephemeris_revision=sky.revision,
                swisseph_version=sky.library_version,node=request.node,house_system='Placidus',numbered_armc_deg=armc,
                actual_ascendant=dict(longitude=sky.actual_ascendant,**asc),cusps=c,planets=planets,
                significators=_significators(c,planets),
                ruling_factors={'actual_asc_star':asc['star_lord'],'actual_asc_sign':asc['sign_lord'],
                                'moon_star':moon['star_lord'],'moon_sign':moon['sign_lord'],
                                'civil_weekday_lord':sky.civil_weekday_lord,**sky.sunrise},
                dasha_balance=dasha_balance(moon['longitude']),
                vimshottari=vimshottari(moon['longitude'],sky.julian_day_ut,request.year_days,query_jd=query_jd))
    if request.mode == 'stellar-fit-v1':
        result['conventions'].update(calibration_status='experimental-two-epoch-fit',
            calibration_training=['H01','H02'],independent_conformance=False,
            calibration_epoch_span_utc=['1980-04-15T00:00:00+00:00','2045-04-15T00:00:00+00:00'],
            calibration_warning='H03 retrospective only; H04 has no reference dasha dates; not a confirmed Stellar algorithm')
    if request.house_frame_model != 'native':
        result['conventions'].update(house_frame_model=request.house_frame_model,
             cusp_ayanamsa_deg=sky.cusp_ayanamsa_deg,house_julian_day_ut=sky.house_julian_day_ut)
    if request.dasha_at is not None:
        result.update(dasha_query_local=request.dasha_at.isoformat(),
                      dasha_query_utc=request.dasha_at.astimezone(timezone.utc).isoformat())
    if request.include_auxiliary:
        aux = {}
        for graha in sky.auxiliary:
            x = graha.longitude
            aux[graha.name] = dict(longitude=x,house=house_of(x,cusps),
                speed_deg_per_day=graha.speed_deg_per_day,retrograde=graha.speed_deg_per_day<0,
                ephemeris_source=graha.source,**chain(x))
        fortune=(sky.actual_ascendant+moon['longitude']-planets['Sun']['longitude'])%360
        aux['Fortune']=dict(longitude=fortune,house=house_of(fortune,cusps),
                formula='actual_ascendant+moon-sun',ephemeris_source='derived',**chain(fortune))
        result['auxiliary_points']=aux
    return result

def chart(number,at,lat,lon,mode='kp',override=None,node='mean',ephemeris='swiss',ephe_path=None,year_days=365.25,
          cusp_latitude_model='geographic',cusp_obliquity_model='true',time_scale_model='legacy-ut',
          house_frame_model='native',dasha_at=None,include_auxiliary=False):
    """Compatibility entry for existing local callers; all invariants are centralized."""
    return calculate_chart(PrashnaRequest(number=number,at=at,lat=lat,lon=lon,mode=mode,override=override,
                                          node=node,ephemeris=ephemeris,ephe_path=ephe_path,year_days=year_days,
                                          cusp_latitude_model=cusp_latitude_model,cusp_obliquity_model=cusp_obliquity_model,
                                          time_scale_model=time_scale_model,house_frame_model=house_frame_model,
                                          dasha_at=dasha_at,include_auxiliary=include_auxiliary))

