"""The verified Judgment Sky: all native astronomical work and provenance."""
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import timedelta
import os
from pathlib import Path
from threading import RLock
import swisseph as swe
from corpus import Corpus
from conventions import kp_new_ayanamsa, kp_new_rate, stellar_fit_ayanamsa, stellar_fit_rate

_LOCK = RLock()
_FLAGS = swe.FLG_SWIEPH
_MASK = swe.FLG_JPLEPH | swe.FLG_SWIEPH | swe.FLG_MOSEPH
_GRAHAS = {'Sun':swe.SUN,'Moon':swe.MOON,'Mars':swe.MARS,'Mercury':swe.MERCURY,
           'Jupiter':swe.JUPITER,'Venus':swe.VENUS,'Saturn':swe.SATURN}
_OUTER = {'Uranus':swe.URANUS,'Neptune':swe.NEPTUNE,'Pluto':swe.PLUTO}
_MODES = {'kp':swe.SIDM_KRISHNAMURTI, 'vp291':swe.SIDM_KRISHNAMURTI_VP291}
_WEEKDAY = ('Moon','Mars','Mercury','Jupiter','Venus','Saturn','Sun')

def _require_swiss(used, label):
    if used & _MASK != _FLAGS:
        raise RuntimeError(f'{label}: Swiss Ephemeris files unavailable; refusing fallback (flags={used})')

@contextmanager
def _native(corpus, mode='kp'):
    """Serialize our own native calls and own configuration for the whole operation."""
    if not corpus.path.is_dir():
        raise ValueError(f'ephemeris directory missing: {corpus.path}')
    with _LOCK:
        previous = os.environ.get('SE_EPHE_PATH')
        try:
            swe.close()
            os.environ['SE_EPHE_PATH'] = str(corpus.path)
            swe.set_ephe_path(str(corpus.path))
            swe.set_sid_mode(_MODES[mode])
            yield _Session(corpus)
        finally:
            try:
                swe.close()
            finally:
                if previous is None:
                    os.environ.pop('SE_EPHE_PATH',None)
                else:
                    os.environ['SE_EPHE_PATH'] = previous

class _Session:
    """Internal implementation; callers cannot split preflight from calculation."""
    def __init__(self, corpus):
        self.corpus = corpus
        self.files = {}

    def _record_files(self, jd):
        for i in (0,1):
            name, start, end, de = swe.get_current_file_data(i)
            if not name:
                raise RuntimeError('Swiss Ephemeris file metadata unavailable')
            p = Path(name)
            if p.parent.resolve() != self.corpus.path or not start <= jd <= end:
                raise RuntimeError(f'ephemeris file outside approved path or coverage: {p}')
            if de != self.corpus.de_number:
                raise RuntimeError(f'unapproved JPL DE number in {p}: {de}')
            key = str(p)
            if key not in self.files:
                self.files[key] = dict(**self.corpus.verify_file(p), start_jd=start,
                                       end_jd=end, de_number=de)

    def calc(self, jd, body, flags=0, record=True):
        x, used = swe.calc_ut(jd, body, _FLAGS | flags)
        _require_swiss(used, f'body {body}')
        if record:
            self._record_files(jd)
        return x

    def calc_tt(self, jd_tt, body, flags=0):
        x, used = swe.calc(jd_tt,body,_FLAGS | flags)
        _require_swiss(used,f'body {body} (TT)')
        self._record_files(jd_tt)
        return x

    def check_epoch(self, jd):
        self.calc(jd, swe.SUN, swe.FLG_SPEED, record=False)
        self.calc(jd, swe.MOON, swe.FLG_SPEED, record=False)
        self._record_files(jd)

    def cover(self, jd):
        # The bounded sunrise search, numerical derivatives and light-time
        # corrections can cross a 600-year file transition.
        for t in (jd-3, jd+4, jd):
            self.check_epoch(t)

    def ayanamsa(self, jd):
        used, aya = swe.get_ayanamsa_ex_ut(jd, _FLAGS)
        _require_swiss(used, 'ayanamsa')
        self._record_files(jd)
        return aya

    def ayanamsa_tt(self, jd_tt):
        used, aya = swe.get_ayanamsa_ex(jd_tt,_FLAGS)
        _require_swiss(used,'ayanamsa (TT)')
        self._record_files(jd_tt)
        return aya

    def sunrise(self, jd, at, lat, lon):
        cursor, latest = jd - 1.5, None
        for _ in range(4):
            self.check_epoch(cursor)
            status, tret = swe.rise_trans(cursor, swe.SUN, swe.CALC_RISE,
                                         (lon,lat,0),0,15,_FLAGS)
            if status != 0:
                raise ValueError('sunrise not available at judgment location')
            event = tret[0]
            if not cursor <= event <= jd+4:
                raise RuntimeError('sunrise search exceeded verified time interval')
            # rise_trans exposes no ephemeris return flags. Verify the
            # physical Sun/Moon at both search endpoints and record the data.
            self.check_epoch(event)
            if event > jd:
                break
            latest, cursor = event, event + 1/86400
        if latest is None:
            raise ValueError('preceding sunrise not found')
        local = at + timedelta(days=latest-jd)
        return dict(sunrise_weekday_lord=_WEEKDAY[local.weekday()],
                    preceding_sunrise_jd=latest, preceding_sunrise_local=local.isoformat())

@dataclass(frozen=True)
class GrahaPosition:
    name: str
    longitude: float
    speed_deg_per_day: float
    source: str

@dataclass(frozen=True)
class JudgmentSky:
    julian_day_ut: float
    ayanamsa_deg: float
    true_obliquity: float
    actual_ascendant: float
    grahas: tuple
    civil_weekday_lord: str
    sunrise: dict
    files: tuple
    revision: str
    library_version: str
    cusp_latitude_deg: float
    cusp_obliquity_deg: float
    julian_day_utc: float
    julian_day_tt: float
    cusp_ayanamsa_deg: float
    house_julian_day_ut: float
    auxiliary: tuple

def judgment_sky(request):
    """Return one coherent verified sky at the actual judgment epoch."""
    corpus = Corpus.active(data_path=request.ephe_path)
    utc = request.utc
    hour = utc.hour + utc.minute/60 + (utc.second + utc.microsecond/1e6)/3600
    convention = request.convention
    # The New KP polynomial is applied explicitly to the tropical mean
    # equinox. No Swiss sidereal-mode substitution or hidden correction.
    native_mode = 'kp' if convention.zodiac_equinox == 'mean' else request.mode
    with _native(corpus, native_mode) as native:
        civil_jd = swe.julday(utc.year, utc.month, utc.day, hour, swe.GREG_CAL)
        native.cover(civil_jd)
        precise = convention.time_scale_model == 'utc-tt'
        if precise:
            jd_tt,jd = swe.utc_to_jd(utc.year,utc.month,utc.day,utc.hour,utc.minute,
                                     utc.second+utc.microsecond/1e6,swe.GREG_CAL)
            native.cover(jd)
        else:
            jd = civil_jd
            jd_tt = jd + swe.deltat_ex(jd,_FLAGS)
        mean = convention.zodiac_equinox == 'mean'
        # TT is the physical integration epoch; UT1 remains the house/rise epoch.
        def position(body, flags=0):
            return native.calc_tt(jd_tt,body,flags) if precise else native.calc(jd,body,flags)
        if request.override is not None:
            aya = request.override
        elif request.mode == 'stellar-fit-v1':
            aya = stellar_fit_ayanamsa(jd_tt)
        elif mean:
            aya = kp_new_ayanamsa(jd_tt)
        else:
            aya = native.ayanamsa_tt(jd_tt) if precise else native.ayanamsa(jd)
        nut = position(swe.ECL_NUT)
        eps = nut[0]
        cusp_eps = nut[1] if convention.cusp_obliquity_model == 'mean' else eps
        house_lat = convention.latitude(request.lat)
        house_jd = jd
        cusp_aya = aya
        house_flags = swe.FLG_NONUT if mean else 0
        if convention.house_frame_model == 'apparent-civil':
            # Observed Stellar house frame: civil UT, apparent equinox.
            # An apparent rotation is used consistently for numbered and actual houses.
            house_jd = civil_jd
            house_nut = native.calc(house_jd,swe.ECL_NUT)
            cusp_eps = house_nut[1] if convention.cusp_obliquity_model == 'mean' else house_nut[0]
            cusp_aya = (aya + house_nut[2]) % 360 if mean else aya
            house_flags = 0
        actual_asc = (swe.houses_ex(house_jd,house_lat,request.lon,b'P',house_flags)[1][0] - cusp_aya) % 360
        explicit = mean or request.override is not None
        flags = swe.FLG_SPEED | (swe.FLG_NONUT if mean else 0) | (0 if explicit else swe.FLG_SIDEREAL)
        # The explicit polynomial is time-dependent; a numerical override is fixed.
        aya_rate = stellar_fit_rate() if request.mode == 'stellar-fit-v1' else (kp_new_rate(jd_tt) if mean and request.override is None else 0.0)
        grahas = []
        for name, body in {**_GRAHAS,'Rahu':swe.MEAN_NODE if request.node=='mean' else swe.TRUE_NODE}.items():
            xx = position(body, flags)
            x = (xx[0] - aya) % 360 if explicit else xx[0]
            source = 'mean_node_model' if name=='Rahu' and request.node=='mean' else 'swiss'
            grahas.append(GrahaPosition(name,x,xx[3]-aya_rate,source))
        rahu = grahas[-1]
        grahas.append(GrahaPosition('Ketu',(rahu.longitude+180)%360,rahu.speed_deg_per_day,'opposite_rahu'))
        auxiliary = []
        if request.include_auxiliary:
            for name,body in _OUTER.items():
                xx = position(body,flags)
                x = (xx[0]-aya)%360 if explicit else xx[0]
                auxiliary.append(GrahaPosition(name,x,xx[3]-aya_rate,'swiss'))
        sunrise = native.sunrise(jd, request.at, request.lat, request.lon)
        return JudgmentSky(jd,aya,eps,actual_asc,tuple(grahas),_WEEKDAY[request.at.weekday()],
                           sunrise,tuple(native.files.values()),corpus.revision,swe.version,house_lat,cusp_eps,civil_jd,jd_tt,cusp_aya,house_jd,tuple(auxiliary))

def placidus_armc(armc, lat, eps):
    """Geometrical house calculation; no ephemeris or sidereal mode is required."""
    with _LOCK:
        return swe.houses_armc(armc,lat,eps,b'P')[0]

def audit_corpus(corpus):
    """Verify every file and exercise every available pair through the native adapter."""
    present, failures = corpus.verify_all()
    available = set(present)
    samples = []
    with _native(corpus) as native:
        for name in sorted(n for n in present if n.startswith('sepl')):
            moon = 'semo' + name[4:]
            if moon not in available:
                continue
            suffix = name[4:-4]
            year = (-1 if suffix.startswith('m') else 1) * int(suffix[1:]) * 100
            sample_year = max(-12900,min(16900,year+300))
            jd = swe.julday(sample_year,7,1,12)
            try:
                native.check_epoch(jd)
                for body in _GRAHAS.values():
                    native.calc(jd,body,swe.FLG_SPEED)
                paths, denums = [], []
                for i, expected in enumerate((name,moon)):
                    path,start,end,de = swe.get_current_file_data(i)
                    if Path(path).name != expected or not start <= jd <= end:
                        raise RuntimeError(f'wrong file {path}, expected {expected}')
                    paths.append(Path(path).name); denums.append(de)
                samples.append(dict(sample_year=sample_year,files=paths,de_numbers=denums))
            except Exception as e:
                failures.append(f'{name}: {e}')
    return dict(revision=corpus.revision,expected=len(corpus.files),verified_files=len(present),
                verified_bytes=sum(corpus.files[n].size for n in present),
                readable_pairs=len(samples),samples=samples,failures=failures)

