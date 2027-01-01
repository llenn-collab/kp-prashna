"""K0: what goes in, the order of the checks, chart_id, and rounding."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path

from . import schema
from .tables import RELATIONS, TOPICS

LINEAGE_PROFILE='ksk_reader_vi'
DEFAULT_BOUNDARY_PARAMS={
    'ascendant_point':'sub_commencement',
    'ayanamsa_model':'kp_reader1_year_table',
    'dasha_year_basis':'civil_30_day_month',
    'day_rollover':'sunrise',
    'house_system':'placidus_geographic',
    'node_model':'mean',
    'rounding':'half_up',
    'ruling_planet_roles':'five',
}
SUPPORTED={k:(v,) for k,v in DEFAULT_BOUNDARY_PARAMS.items()}
SUPPORTED['ruling_planet_roles']=('five','four')
SCHEMAS=Path(__file__).resolve().parents[2]/'specs/schemas'

class PlaybookError(Exception):
    """One of the error codes of K0.5."""
    def __init__(self,code):
        super().__init__(code)
        self.code=code

def half_up(x):
    """floor(x + 1/2) on exact numbers (K0.9)."""
    x=Fraction(x)
    return (2*x.numerator+x.denominator)//(2*x.denominator)

def _plain(value):
    """Integers, strings, booleans, null, lists and objects only, so JCS has no number formats to settle (ADR-0008)."""
    if value is None or isinstance(value,(bool,str)):
        return value
    if isinstance(value,int):
        if abs(value)>2**53-1:
            raise ValueError('integer outside the range JCS can carry')
        return value
    if isinstance(value,(list,tuple)):
        return [_plain(v) for v in value]
    if isinstance(value,dict):
        if not all(isinstance(k,str) for k in value):
            raise ValueError('object keys must be strings')
        return {k:_plain(value[k]) for k in sorted(value,key=lambda k:k.encode('utf-16-be'))}
    raise ValueError(f'not allowed in a pinned input: {type(value).__name__}')

def jcs(value):
    """RFC 8785 bytes."""
    return json.dumps(_plain(value),ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')

def chart_id(boundary_params,inputs,lineage_profile):
    content={'boundary_params':boundary_params,'inputs':inputs,'lineage_profile':lineage_profile}
    return 'sha256:'+hashlib.sha256(jcs(content)).hexdigest()

def check_shape(inputs,lineage_profile):
    """Inputs that are not a ChartInputs object at all. K0.5 has no code for these, so they are a ValueError, not a ChartState."""
    if lineage_profile!=LINEAGE_PROFILE:
        raise ValueError(f'unknown lineage_profile: {lineage_profile!r}')
    problems=schema.errors(inputs,schema.load(SCHEMAS/'chart_inputs.schema.json'))
    if problems:
        raise ValueError('inputs do not fit chart_inputs.schema.json: '+'; '.join(problems[:5]))

def check_boundary(boundary_params):
    """K0.4: all eight keys, supported values, nothing else."""
    if not isinstance(boundary_params,dict) or set(boundary_params)!=set(SUPPORTED) or any(
            boundary_params[k] not in allowed for k,allowed in SUPPORTED.items()):
        raise PlaybookError('UNSUPPORTED_BOUNDARY_PARAM')

def check_inputs(inputs):
    """K0.5, checks 2 to 7 in their order. Check 8 needs the cusps and is in positions.py."""
    ports=inputs['input_ports']
    cast,calendar=ports['cast'],ports['calendrical']
    if cast and not 1<=cast['horary_number']<=249:
        raise PlaybookError('HORARY_NUMBER_OUT_OF_RANGE')
    houses=inputs.get('judgment_houses')
    if houses is not None and (not houses or len(set(houses))!=len(houses) or not all(1<=h<=12 for h in houses)):
        raise PlaybookError('JUDGMENT_HOUSES_INVALID')
    question=inputs.get('question')
    if question is not None:
        if question['topic'] not in TOPICS:
            raise PlaybookError('TOPIC_UNKNOWN')
        person=question.get('person')
        if person is not None and person not in RELATIONS:
            raise PlaybookError('PERSON_UNKNOWN')
        house=question.get('base_house')
        if house is not None and (not 1<=house<=12 or (person is not None and house!=RELATIONS[person])):
            raise PlaybookError('BASE_HOUSE_INVALID')
    if calendar and calendar['civil_date']['year']<1840:
        raise PlaybookError('AYANAMSA_OUT_OF_RANGE')

def base_house(inputs):
    """Q1.2: the house given, or the person's, or 1."""
    question=inputs.get('question') or {}
    if question.get('base_house') is not None:
        return question['base_house']
    return RELATIONS[question['person']] if question.get('person') is not None else 1
