"""Validated inputs for a numbered Prashna calculation."""
from dataclasses import dataclass
from datetime import datetime, timezone
from math import isfinite
from conventions import CalculationConvention

@dataclass(frozen=True)
class PrashnaRequest:
    number: int
    at: datetime
    lat: float
    lon: float
    mode: str = 'kp'
    override: float | None = None
    node: str = 'mean'
    ephemeris: str = 'swiss'
    ephe_path: str | None = None
    year_days: float = 365.25
    cusp_latitude_model: str = 'geographic'
    cusp_obliquity_model: str = 'true'
    time_scale_model: str = 'legacy-ut'
    house_frame_model: str = 'native'
    dasha_at: datetime | None = None
    include_auxiliary: bool = False

    def __post_init__(self):
        if type(self.number) is not int or not 1 <= self.number <= 249:
            raise ValueError('horary number must be an integer from 1 through 249')
        if not isinstance(self.at, datetime) or self.at.utcoffset() is None:
            raise ValueError('judgment time must include UTC offset')
        if not isfinite(self.lat) or abs(self.lat) >= 66 or not isfinite(self.lon) or abs(self.lon) > 180:
            raise ValueError('latitude must be between -66 and 66, longitude between -180 and 180')
        self.convention  # validate the entire convention at construction
        if self.mode == 'stellar-fit-v1':
            # Limit extrapolation to the observed angular epoch span.
            lo=datetime(1980,4,15,tzinfo=timezone.utc)
            hi=datetime(2045,4,15,tzinfo=timezone.utc)
            if not lo <= self.utc <= hi:
                raise ValueError('stellar-fit-v1 is experimental and limited to the observed epoch span 1980-04-15 through 2045-04-15 UTC')
            if self.override is not None:
                raise ValueError('stellar-fit-v1 cannot be combined with a fixed ayanamsa override')
        if self.override is not None and (not isfinite(self.override) or not 0 <= self.override < 360):
            raise ValueError('ayanamsa must be finite in [0,360)')
        if self.node not in ('mean', 'true'):
            raise ValueError('node must be mean or true')
        if self.ephemeris != 'swiss':
            raise ValueError('only official file-backed Swiss Ephemeris is supported')
        if not isfinite(self.year_days) or not 300 <= self.year_days <= 400:
            raise ValueError('dasha year length must be 300 through 400 days')
        if self.dasha_at is not None:
            if not isinstance(self.dasha_at,datetime) or self.dasha_at.utcoffset() is None:
                raise ValueError('dasha query time must include UTC offset')
            self.dasha_at.astimezone(timezone.utc)
        if type(self.include_auxiliary) is not bool:
            raise ValueError('include_auxiliary must be boolean')
        # Check UTC conversion while still validating, before any native call.
        self.at.astimezone(timezone.utc)

    @property
    def convention(self):
        return CalculationConvention(self.mode,self.cusp_latitude_model,self.cusp_obliquity_model,self.time_scale_model,self.house_frame_model)

    @property
    def utc(self):
        return self.at.astimezone(timezone.utc)

