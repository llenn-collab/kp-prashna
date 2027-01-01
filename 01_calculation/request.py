"""Validated inputs for one numbered prashna. The playbook's own checks (K0.5) are in the kernel; these are about the request itself."""
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from math import isfinite
from conventions import OBLIQUITY_MODELS, TIME_SCALE_MODELS
from kernel import DEFAULT_BOUNDARY_PARAMS
from kernel.tables import TRANSIT_BODY

@dataclass(frozen=True)
class PrashnaRequest:
    number: int
    at: datetime
    lat: float
    lon: float
    topic: str | None = None
    person: str | None = None
    base_house: int | None = None
    horizon: str | None = None
    event_date: date | None = None
    judgment_houses: tuple | None = None
    roles: str = 'five'
    time_scale_model: str = 'legacy-ut'
    cusp_obliquity_model: str = 'true'
    ephemeris: str = 'swiss'
    ephe_path: str | None = None
    include_auxiliary: bool = False
    boundary_overrides: dict = field(default_factory=dict)

    def __post_init__(self):
        if type(self.number) is not int:
            raise ValueError('horary number must be an integer from 1 through 249')
        if not isinstance(self.at,datetime) or self.at.utcoffset() is None:
            raise ValueError('judgment time must include UTC offset')
        if not isfinite(self.lat) or abs(self.lat)>=66 or not isfinite(self.lon) or abs(self.lon)>180:
            raise ValueError('latitude must be between -66 and 66, longitude between -180 and 180')
        if self.topic is None and any(v is not None for v in (self.person,self.base_house,self.horizon,self.event_date)):
            raise ValueError('person, base house, horizon and event date belong to a question: give a topic')
        if self.horizon is not None and self.horizon not in TRANSIT_BODY:
            raise ValueError('horizon must be '+', '.join(TRANSIT_BODY))
        if self.time_scale_model not in TIME_SCALE_MODELS:
            raise ValueError('time scale must be legacy-ut or utc-tt')
        if self.cusp_obliquity_model not in OBLIQUITY_MODELS:
            raise ValueError('cusp obliquity must be true or mean')
        if self.ephemeris!='swiss':
            raise ValueError('only official file-backed Swiss Ephemeris is supported')
        if type(self.include_auxiliary) is not bool:
            raise ValueError('include_auxiliary must be boolean')
        self.at.astimezone(timezone.utc)        # fails here, not inside a native call

    @property
    def utc(self):
        return self.at.astimezone(timezone.utc)

    @property
    def boundary_params(self):
        return {**DEFAULT_BOUNDARY_PARAMS,'ruling_planet_roles':self.roles,**self.boundary_overrides}

    @property
    def caller_inputs(self):
        """The part of ChartInputs that is the caller's own: question and judgment_houses."""
        found={}
        if self.topic is not None:
            q={'topic':self.topic,'person':self.person,'base_house':self.base_house,'horizon':self.horizon,
               'event_date':civil(self.event_date) if self.event_date else None}
            found['question']={k:v for k,v in q.items() if v is not None}
        if self.judgment_houses is not None:
            found['judgment_houses']=list(self.judgment_houses)
        return found

def civil(day):
    return {'year':day.year,'month':day.month,'day':day.day}
