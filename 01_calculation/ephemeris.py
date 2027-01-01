"""The astronomical port: all native Swiss Ephemeris work, in tropical longitudes, with its provenance. No KP rule is here."""
from bisect import bisect_right
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta
import os
from pathlib import Path
from threading import RLock
import swisseph as swe
from corpus import Corpus

_LOCK = RLock()
_FLAGS = swe.FLG_SWIEPH
_MASK = swe.FLG_JPLEPH | swe.FLG_SWIEPH | swe.FLG_MOSEPH
_GRAHAS = {'Sun':swe.SUN,'Moon':swe.MOON,'Mars':swe.MARS,'Mercury':swe.MERCURY,
           'Jupiter':swe.JUPITER,'Venus':swe.VENUS,'Saturn':swe.SATURN}
_OUTER = {'Uranus':swe.URANUS,'Neptune':swe.NEPTUNE,'Pluto':swe.PLUTO}

def _require_swiss(used, label):
    if used & _MASK != _FLAGS:
        raise RuntimeError(f'{label}: Swiss Ephemeris files unavailable; refusing fallback (flags={used})')

@contextmanager
def _native(corpus):
    """Serialize our own native calls and own configuration for the whole operation."""
    if not corpus.path.is_dir():
        raise ValueError(f'ephemeris directory missing: {corpus.path}')
    with _LOCK:
        previous = os.environ.get('SE_EPHE_PATH')
        try:
            swe.close()
            os.environ['SE_EPHE_PATH'] = str(corpus.path)
            swe.set_ephe_path(str(corpus.path))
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
        return dict(julian_day_ut=latest, local=local)

@dataclass(frozen=True)
class GrahaPosition:
    name: str
    tropical_longitude: float
    speed_deg_per_day: float
    source: str

@dataclass(frozen=True)
class JudgmentSky:
    julian_day_ut: float
    julian_day_utc: float
    julian_day_tt: float
    true_obliquity: float
    cusp_obliquity_deg: float
    actual_ascendant: float
    grahas: tuple
    auxiliary: tuple
    sunrise: dict
    files: tuple
    revision: str
    library_version: str

def judgment_sky(request):
    """One coherent verified sky at the moment of judgment: apparent geocentric tropical longitudes of date."""
    corpus = Corpus.active(data_path=request.ephe_path)
    utc = request.utc
    hour = utc.hour + utc.minute/60 + (utc.second + utc.microsecond/1e6)/3600
    with _native(corpus) as native:
        civil_jd = swe.julday(utc.year, utc.month, utc.day, hour, swe.GREG_CAL)
        native.cover(civil_jd)
        precise = request.time_scale_model == 'utc-tt'
        if precise:
            jd_tt,jd = swe.utc_to_jd(utc.year,utc.month,utc.day,utc.hour,utc.minute,
                                     utc.second+utc.microsecond/1e6,swe.GREG_CAL)
            native.cover(jd)
        else:
            jd = civil_jd
            jd_tt = jd + swe.deltat_ex(jd,_FLAGS)
        # TT is the physical integration epoch; UT1 remains the house/rise epoch.
        def position(body, flags=0):
            return native.calc_tt(jd_tt,body,flags) if precise else native.calc(jd,body,flags)
        def graha(name, body, source='swiss'):
            x = position(body, swe.FLG_SPEED)
            return GrahaPosition(name,x[0]%360,x[3],source)
        nutation = position(swe.ECL_NUT)
        eps = nutation[0]
        cusp_eps = nutation[1] if request.cusp_obliquity_model == 'mean' else eps
        actual_asc = swe.houses_ex(jd,request.lat,request.lon,b'P',0)[1][0] % 360
        grahas = [graha(name,body) for name,body in _GRAHAS.items()]
        grahas.append(graha('Rahu',swe.MEAN_NODE,'mean_node_model'))
        auxiliary = [graha(name,body) for name,body in _OUTER.items()] if request.include_auxiliary else []
        sunrise = native.sunrise(jd, request.at, request.lat, request.lon)
        return JudgmentSky(jd,civil_jd,jd_tt,eps,cusp_eps,actual_asc,tuple(grahas),tuple(auxiliary),
                           sunrise,tuple(native.files.values()),corpus.revision,swe.version)

# Transits (E3.3). Days between samples, and days to look back and ahead for the true entry and exit of a row.
_STEP = {'ascendant':2/1440, 'moon':1/12, 'sun':1.0, 'jupiter':2.0}
_MARGIN = {'ascendant':3/24, 'moon':1.0, 'sun':4.0, 'jupiter':300.0}

@dataclass(frozen=True)
class Transit:
    body: str
    number: int
    start: datetime
    end: datetime

def transits(request, body, wanted, rows, ayanamsa, until):
    """Every passage of the body through a wanted numbered row that touches the time from judgment to `until`.

    rows are the 249 rows in order; ayanamsa(year) is in arcseconds and is that of the civil year at the place of judgment
    in which the body stands there. Entry and exit are the real ones, also when the body is already inside at judgment.
    """
    if not wanted or until <= request.at:
        return []
    corpus = Corpus.active(data_path=request.ephe_path)
    starts = [r['start_arcsec'] for r in rows]
    utc = request.utc
    jd0 = swe.julday(utc.year,utc.month,utc.day,utc.hour+utc.minute/60+(utc.second+utc.microsecond/1e6)/3600,swe.GREG_CAL)
    at = lambda jd: request.at + timedelta(days=jd-jd0)
    jd_of = lambda moment: jd0 + (moment-request.at).total_seconds()/86400
    step, margin = _STEP[body], _MARGIN[body]
    first, last = jd0-margin, jd_of(until)+margin
    with _native(corpus) as native:
        native.cover(first); native.cover(last)
        target = {'moon':swe.MOON,'sun':swe.SUN,'jupiter':swe.JUPITER}.get(body)
        def tropical(jd):
            """Arcseconds. The files behind the whole span are recorded once a year, not at every sample."""
            if target is None:
                return swe.houses_ex(jd,request.lat,request.lon,b'P',0)[1][0]*3600
            x, used = swe.calc_ut(jd,target,_FLAGS)
            _require_swiss(used, body)
            return x[0]*3600
        found, inside = [], None                # inside: (row index, entered)
        def move(row, jd):
            nonlocal inside
            if inside and inside[0] != row:
                if rows[inside[0]]['number'] in wanted and inside[1] is not None:
                    found.append((rows[inside[0]]['number'],inside[1],jd))
                inside = (row,jd)
            elif not inside:
                inside = (row,None)
        year = at(first).year
        begin = first
        while begin < last:
            turn = datetime(year+1,1,1,tzinfo=request.at.tzinfo) if year < 9999 else None
            finish = min(last,jd_of(turn)) if turn else last
            aya = ayanamsa(year)
            native.check_epoch((begin+finish)/2)
            side = lambda jd: (tropical(jd)-aya) % 1296000
            t0, x0 = begin, side(begin)
            move(bisect_right(starts,x0)-1,t0)
            while t0 < finish:
                t1 = min(t0+step,finish)
                x1 = side(t1)
                travel = (x1-x0+648000) % 1296000 - 648000
                # every row edge passed between the two samples, in the order it is passed
                row = bisect_right(starts,x0)-1
                target_row = bisect_right(starts,x1)-1
                way = 1 if travel >= 0 else -1
                lo = t0
                while row != target_row:
                    edge = starts[(row+1)%249] if way > 0 else starts[row]
                    a, b = lo, t1
                    while b-a > 1e-6:               # a tenth of a second
                        m = (a+b)/2
                        gone = ((side(m)-edge+648000) % 1296000 - 648000)
                        if (gone >= 0) == (way > 0): b = m
                        else: a = m
                    row = (row+way) % 249
                    move(row,b)
                    lo = b
                t0, x0 = t1, x1
            begin, year = finish, year+1
        return [Transit(body,n,at(a),at(b)) for n,a,b in found if b >= jd0 and a <= jd_of(until)]

def placidus_armc(armc, lat, eps):
    """Geometrical house calculation; no ephemeris is required."""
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

