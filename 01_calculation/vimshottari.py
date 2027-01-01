"""One exact proportional partition for zodiac subdivisions and Vimshottari periods."""
from bisect import bisect_right
from fractions import Fraction
from math import isfinite, nextafter, inf

LORDS = ('Ketu','Venus','Sun','Moon','Mars','Rahu','Jupiter','Saturn','Mercury')
YEARS = dict(zip(LORDS,(7,20,6,10,7,18,16,19,17)))
STAR_STARTS = tuple(i * 48000 / 3600 for i in range(28))

def rotation(lord):
    i = LORDS.index(lord)
    return LORDS[i:] + LORDS[:i]

def segments(start, end, lord):
    """Half-open proportional intervals, exact relative to the supplied endpoints."""
    cur, end = Fraction(start), Fraction(end)
    span = end - cur
    for i, sub in enumerate(rotation(lord)):
        stop = end if i == 8 else cur + span * YEARS[sub] / 120
        yield cur, stop, sub
        cur = stop

def lunar_partition(moon):
    if not isfinite(moon):
        raise ValueError('longitude must be finite')
    x = moon % 360
    # Floating modulo of a very small negative value can round to 360.
    if x == 360:
        x = nextafter(360.0, 0.0)
    n = bisect_right(STAR_STARTS, x) - 1
    a, b = map(Fraction, STAR_STARTS[n:n+2])
    remaining = (b - Fraction(x)) / (b - a)
    return n, LORDS[n % 9], remaining

def dasha_balance(moon):
    _, lord, fraction = lunar_partition(moon)
    return dict(lord=lord, remaining_fraction=float(fraction),
                remaining_years=float(YEARS[lord] * fraction))

def vimshottari(moon, jd, year_days=365.25, *, query_jd=None):
    if not isfinite(year_days) or not 300 <= year_days <= 400:
        raise ValueError('dasha year length must be 300 through 400 days')
    if not isfinite(jd):
        raise ValueError('Julian day must be finite')
    if query_jd is not None and not isfinite(query_jd):
        raise ValueError('query Julian day must be finite')
    query = Fraction(0) if query_jd is None else Fraction(query_jd)-Fraction(jd)
    level_names=('mahadasha','antardasha','pratyantardasha','sookshma','prana')
    list_names=('mahadashas','antardashas_in_current_mahadasha','pratyantardashas_in_current_antardasha',
                'sookshmas_in_current_pratyantardasha','pranas_in_current_sookshma')
    if query < 0:
        return dict(year_days=year_days,query_status='before_chart',query_jd=query_jd,
                    **dict.fromkeys(level_names),**{k:[] for k in list_names})
    _, lord, remaining = lunar_partition(moon)
    year = Fraction(year_days)
    # Anchor the whole cycle to the chart Moon; query changes selection only.
    start = -YEARS[lord] * (1 - remaining) * year
    cycle = 120 * year
    start += ((query-start)//cycle)*cycle
    periods = list(segments(start, start + cycle, lord))
    def active(items):
        return next(p for p in items if p[0] <= query < p[1])
    md = active(periods)
    ads = list(segments(*md))
    ad = active(ads)
    pds = list(segments(*ad))
    pd = active(pds)
    sds = list(segments(*pd))
    sd = active(sds)
    prds = list(segments(*sd))
    pr = active(prds)
    def absolute(relative):
        value = float(Fraction(jd) + relative)
        # Do not let a strictly positive/negative time collapse onto the
        # judgment instant when the absolute Julian day is serialized.
        if query_jd is not None and relative != query and value == query_jd:
            return nextafter(query_jd, inf if relative > query else -inf)
        if relative and value == jd:
            return nextafter(jd, inf if relative > 0 else -inf)
        return value
    def record(p):
        a, b, who = p
        return dict(lord=who, start_jd=absolute(a), end_jd=absolute(b))
    result = dict(year_days=year_days, mahadasha=record(md), antardasha=record(ad),
                pratyantardasha=record(pd), sookshma=record(sd), prana=record(pr),
                mahadashas=list(map(record, periods)),
                antardashas_in_current_mahadasha=list(map(record, ads)),
                pratyantardashas_in_current_antardasha=list(map(record, pds)),
                sookshmas_in_current_pratyantardasha=list(map(record,sds)),
                pranas_in_current_sookshma=list(map(record,prds)))


    if query_jd is not None:
        result.update(query_status='active',query_jd=query_jd)
    return result
