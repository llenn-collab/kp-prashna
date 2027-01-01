"""From a number, a moment and a place to a finished chart: the port in two or three steps around the playbook's kernel (K0.2)."""
import calendar
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from fractions import Fraction

from divisions import chain
from kernel import chart_state, derivation_trace
from kernel.contract import half_up
from kernel.dasha import serial
from kernel.positions import ayanamsa, house_of
from kernel.tables import CIRCLE, HORARY, WEEKDAYS
from request import PrashnaRequest, civil

PORT_HOUSES=(2,3,10,11,12)

@dataclass(frozen=True)
class Calculation:
    """ChartState and DerivationTrace stay apart (K0.7); everything about files, clocks and settings is in provenance."""
    chart_state: dict
    inputs: dict
    boundary_params: dict
    provenance: dict

    @property
    def derivation_trace(self):
        return derivation_trace(self.chart_state,self.inputs)

    @property
    def pinned(self):
        """All that the kernel needs to give the same ChartState again, without an ephemeris."""
        return {'boundary_params':self.boundary_params,'inputs':self.inputs,'lineage_profile':self.chart_state['lineage_profile']}

def arcsec(degrees):
    """The port rounds its own results half-up to the arcsecond (K0.8)."""
    return half_up(Fraction(degrees)*3600)%CIRCLE

def calculate_chart(request):
    if not isinstance(request,PrashnaRequest):
        raise TypeError('calculate_chart requires a PrashnaRequest')
    params=request.boundary_params
    inputs={'input_ports':{'cast':{'horary_number':request.number},'astronomical':None,'calendrical':None},**request.caller_inputs}
    state=chart_state(params,inputs)
    if 'error' in state:
        return Calculation(state,inputs,params,_provenance(request))

    import ephemeris                                     # the one place that needs Swiss Ephemeris
    from geometry import numbered_cusps
    sky=ephemeris.judgment_sky(request)
    inputs['input_ports']['calendrical']={
        'civil_date':civil(request.at),
        'weekday':WEEKDAYS[(request.at.weekday()+1)%7],
        # the last sunrise before the judgment was on an earlier day
        'before_sunrise':sky.sunrise['local'].date()<request.at.date()}
    state=chart_state(params,inputs)                     # the number and the year give the tropical ascendant (B2.1)
    if 'error' in state:
        return Calculation(state,inputs,params,_provenance(request,sky))
    ascendant=state['rasi_bhava_core']['ascendant']['tropical_arcsec']
    cusps,armc=numbered_cusps(ascendant/3600,request.lat,sky.cusp_obliquity_deg)
    inputs['input_ports']['astronomical']={
        'node_model':'mean',
        'cusps_tropical_arcsec':{f'house_{h}':arcsec(cusps[h-1]) for h in PORT_HOUSES},
        'actual_ascendant_tropical_arcsec':arcsec(sky.actual_ascendant),
        'grahas':{g.name.lower():{'tropical_longitude_arcsec':arcsec(g.tropical_longitude),'is_retrograde':g.speed_deg_per_day<0}
                  for g in sky.grahas}}
    state=chart_state(params,inputs)
    crossings=[]
    timing=state.get('event_timing',{})
    if request.horizon and 'error' not in state and timing:
        crossings=_crossings(request,timing,ephemeris)
        inputs['input_ports']['astronomical']['transits']=[
            {'body':t.body,'number':t.number,'start':civil(t.start),'end':civil(t.end)} for t in crossings]
        state=chart_state(params,inputs)
    return Calculation(state,inputs,params,_provenance(request,sky,armc,crossings,state))

def real_day(day):
    """A 30-day-month label as a date on the wall: 30 February becomes the last of February."""
    return date(day['year'],day['month'],min(day['day'],calendar.monthrange(day['year'],day['month'])[1]))

def horizon_end(request,joint):
    """How far ahead the port looks. The playbook names the horizons and gives them no length."""
    at=request.at
    midnight=at.replace(hour=0,minute=0,second=0,microsecond=0)
    if request.horizon=='same_day':
        return midnight+timedelta(days=1)
    if request.horizon=='years':
        if not joint:
            return at
        return datetime.combine(max(real_day(p['end']) for p in joint)+timedelta(days=1),midnight.timetz())
    year,month=(at.year,at.month+1) if request.horizon=='within_month' else (at.year+1,at.month)
    if month>12:
        year,month=year+1,1
    return at.replace(year=year,month=month,day=min(at.day,calendar.monthrange(year,month)[1]))

def _crossings(request,timing,ephemeris):
    joint=timing.get('joint_periods')
    found=ephemeris.transits(request,timing['transit_body'],set(timing['transit_rows']),list(HORARY.values()),ayanamsa,
                             horizon_end(request,joint))
    if joint is None:
        return found
    spans=[(serial(p['start']),serial(p['end'])) for p in joint]
    return [t for t in found if any(serial(civil(t.start))<=end and start<=serial(civil(t.end)) for start,end in spans)]

def _provenance(request,sky=None,armc=None,crossings=(),state=None):
    """What the port did. Nothing here is part of ChartState."""
    record={'judgment_local':request.at.isoformat(),'judgment_utc':request.utc.isoformat(),
            'latitude':request.lat,'longitude':request.lon,
            'settings':{'time_scale':request.time_scale_model,'cusp_obliquity':request.cusp_obliquity_model}}
    if sky is None:
        return record
    record.update(
        julian_day_ut=sky.julian_day_ut,julian_day_utc=sky.julian_day_utc,julian_day_tt=sky.julian_day_tt,
        true_obliquity_deg=sky.true_obliquity,cusp_obliquity_deg=sky.cusp_obliquity_deg,
        preceding_sunrise=sky.sunrise['local'].isoformat(),
        ephemeris='swiss',ephemeris_revision=sky.revision,ephemeris_files=list(sky.files),swisseph_version=sky.library_version,
        graha_sources={g.name.lower():g.source for g in sky.grahas}|{'ketu':'opposite_rahu'})
    if armc is not None:
        record['numbered_armc_deg']=armc
    if crossings:
        record['transits']=[{'body':t.body,'number':t.number,'enters':t.start.isoformat(timespec='seconds'),
                             'leaves':t.end.isoformat(timespec='seconds')} for t in crossings]
    if sky.auxiliary and state:
        record['auxiliary_points']=_auxiliary(sky,state)
    return record

def _auxiliary(sky,state):
    """Uranus, Neptune, Pluto and Fortune: not in the playbook, so shown apart and used by no rule."""
    core=state['rasi_bhava_core']
    grahas,cusps=core['grahas'],core['cusps']
    points={g.name:(arcsec(g.tropical_longitude)-core['ayanamsa_arcsec'])%CIRCLE for g in sky.auxiliary}
    points['Fortune']=(state['ruling_planets']['actual_ascendant']['longitude_arcsec']
                       +grahas['moon']['longitude_arcsec']-grahas['sun']['longitude_arcsec'])%CIRCLE
    motion={g.name:g.speed_deg_per_day<0 for g in sky.auxiliary}
    return {name:{'longitude_arcsec':x,'house':house_of(x,cusps),'retrograde':motion.get(name,False),**chain(x/3600)}
            for name,x in points.items()}
