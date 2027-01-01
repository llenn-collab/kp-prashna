"""Explicit zodiac and cusp conventions; no chart-specific calibration constants."""
from dataclasses import dataclass
from math import atan, tan, radians, degrees, isfinite

AYANAMSA_MODELS = ('kp','vp291','kp-new','stellar-fit-v1')
LATITUDE_MODELS = ('geographic','geocentric')
OBLIQUITY_MODELS = ('true','mean')
TIME_SCALE_MODELS = ('legacy-ut','utc-tt')
HOUSE_FRAME_MODELS = ('native','apparent-civil')
# Balachandran, KP & Astrology Year Book (2003); continuous TT interpretation.
# Mean equinox, 1900-04-15 00:00 TT, Julian years from the anchor.
NEW_KP_EPOCH_TT = 2415124.5
NEW_KP_BASE_ARCSEC = 80550.0
NEW_KP_RATE_ARCSEC_PER_YEAR = 50.2388475
NEW_KP_QUADRATIC = 0.000111
WGS84_INVERSE_FLATTENING = 298.257223563
# Experimental two-epoch linear calibration, not a documented Stellar formula.
# H01 and H02 MD anchors only; H03 already inspected, retrospective validation.
STELLAR_FIT_BASE_DEG = 22.374612145027225
STELLAR_FIT_ANNUAL_RATE_ARCSEC = 50.26084724471191

def stellar_fit_ayanamsa(jd_tt):
    if not isfinite(jd_tt):
        raise ValueError('Julian day must be finite')
    return STELLAR_FIT_BASE_DEG + (jd_tt-NEW_KP_EPOCH_TT)/365.25 * STELLAR_FIT_ANNUAL_RATE_ARCSEC/3600

def stellar_fit_rate():
    return STELLAR_FIT_ANNUAL_RATE_ARCSEC/(365.25*3600)

def kp_new_ayanamsa(jd_tt):
    if not isfinite(jd_tt):
        raise ValueError('Julian day must be finite')
    t = (jd_tt - NEW_KP_EPOCH_TT) / 365.25
    return (NEW_KP_BASE_ARCSEC + t * (NEW_KP_RATE_ARCSEC_PER_YEAR + NEW_KP_QUADRATIC*t))/3600

def kp_new_rate(jd_tt):
    """Time derivative of the mean ayanamsa, degrees per Julian day."""
    t = (jd_tt - NEW_KP_EPOCH_TT) / 365.25
    return (NEW_KP_RATE_ARCSEC_PER_YEAR + 2*NEW_KP_QUADRATIC*t)/(3600*365.25)

def cusp_latitude(latitude, model):
    if model == 'geographic':
        return latitude
    if model != 'geocentric':
        raise ValueError('cusp latitude must be geographic or geocentric')
    f = 1/WGS84_INVERSE_FLATTENING
    return degrees(atan((1-f)**2*tan(radians(latitude))))

@dataclass(frozen=True)
class CalculationConvention:
    ayanamsa_model: str = 'kp'
    cusp_latitude_model: str = 'geographic'
    cusp_obliquity_model: str = 'true'
    time_scale_model: str = 'legacy-ut'
    house_frame_model: str = 'native'

    def __post_init__(self):
        if self.ayanamsa_model not in AYANAMSA_MODELS:
            raise ValueError('ayanamsa mode must be kp, vp291, kp-new or stellar-fit-v1')
        if self.cusp_latitude_model not in LATITUDE_MODELS:
            raise ValueError('cusp latitude must be geographic or geocentric')
        if self.cusp_obliquity_model not in OBLIQUITY_MODELS:
            raise ValueError('cusp obliquity must be true or mean')
        if self.time_scale_model not in TIME_SCALE_MODELS:
            raise ValueError('time scale must be legacy-ut or utc-tt')
        if self.house_frame_model not in HOUSE_FRAME_MODELS:
            raise ValueError('house frame must be native or apparent-civil')
        if self.ayanamsa_model == 'stellar-fit-v1' and self.time_scale_model != 'legacy-ut':
            raise ValueError('stellar-fit-v1 is calibrated only for legacy-ut')

    @property
    def zodiac_equinox(self):
        return 'mean' if self.ayanamsa_model in ('kp-new','stellar-fit-v1') else 'apparent'

    def latitude(self, geographic):
        return cusp_latitude(geographic,self.cusp_latitude_model)

