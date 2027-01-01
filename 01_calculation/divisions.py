"""KP subdivision geometry, exact arcseconds until conversion to degrees."""
from bisect import bisect_right
from math import isfinite, nextafter
from vimshottari import LORDS, segments, dasha_balance, STAR_STARTS

SIGNS=('Aries','Taurus','Gemini','Cancer','Leo','Virgo','Libra','Scorpio','Sagittarius','Capricorn','Aquarius','Pisces')
OWNERS=('Mars','Venus','Mercury','Moon','Sun','Mercury','Venus','Mars','Jupiter','Saturn','Saturn','Jupiter')
STARS=('Ashwini','Bharani','Krittika','Rohini','Mrigashira','Ardra','Punarvasu','Pushya','Ashlesha','Magha','Purva Phalguni','Uttara Phalguni','Hasta','Chitra','Swati','Vishakha','Anuradha','Jyeshtha','Mula','Purva Ashadha','Uttara Ashadha','Shravana','Dhanishta','Shatabhisha','Purva Bhadrapada','Uttara Bhadrapada','Revati')
def _build():
    rows=[]
    subs=[]
    for n,star in enumerate(STARS):
        lord=LORDS[n%9]
        for a,b,sub in segments(n*48000,(n+1)*48000,lord):
            subs.append((a,b,n,lord,sub))
            cur=int(a)
            end=int(b)
            while cur<end:
                sign=cur//108000
                stop=min(end,(sign+1)*108000)
                rows.append(dict(number=len(rows)+1,start_arcsec=cur,end_arcsec=stop,sign=SIGNS[sign],sign_lord=OWNERS[sign],nakshatra=star,star_lord=lord,sub_lord=sub))
                cur=stop
    return tuple(rows),tuple(subs)
_ROWS,_SUBS=_build()
_STARTS=tuple(float(a/3600) for a,b,n,lord,sub in _SUBS)
_SIG_STARTS=tuple(i*30 for i in range(12))

def table():
    return [dict(r) for r in _ROWS]

def entry(number):
    if type(number) is not int or not 1<=number<=249:
        raise ValueError('horary number must be an integer from 1 through 249')
    return dict(_ROWS[number-1])

def chain(longitude):
    if not isfinite(longitude):
        raise ValueError('longitude must be finite')
    x=longitude%360
    if x == 360:
        x = nextafter(360.0, 0.0)
    a,b,n,lord,sub=_SUBS[bisect_right(_STARTS,x)-1]
    children=list(segments(a,b,sub))
    child=children[bisect_right([float(c/3600) for c,d,l in children],x)-1][2]
    sign=bisect_right(_SIG_STARTS,x)-1
    return dict(sign=SIGNS[sign],sign_lord=OWNERS[sign],nakshatra=STARS[n],star_lord=lord,sub_lord=sub,sub_sub_lord=child)

