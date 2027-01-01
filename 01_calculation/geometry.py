"""Number-derived Placidus geometry and half-open house occupancy."""
import math
from ephemeris import placidus_armc

def numbered_cusps(target,lat,ayanamsa,eps):
    if not all(map(math.isfinite,(target,lat,ayanamsa,eps))) or abs(lat)>=66:
        raise ValueError('finite geometry and latitude strictly between -66 and 66 required for Placidus')
    lam=math.radians((target+ayanamsa)%360)
    e=math.radians(eps)
    phi=math.radians(lat)
    ra=math.atan2(math.sin(lam)*math.cos(e),math.cos(lam))
    dec=math.asin(math.sin(e)*math.sin(lam))
    ha=-math.acos(-math.tan(phi)*math.tan(dec))
    armc=math.degrees(ra+ha)%360
    tropical=placidus_armc(armc,lat,eps)
    cusps=[(x-ayanamsa)%360 for x in tropical]
    if abs((cusps[0]-target+180)%360-180)>1e-7:
        raise RuntimeError('ascendant inversion failed')
    cusps[0]=target%360
    cusps[6]=(target+180)%360
    widths=[(cusps[(i+1)%12]-c)%360 for i,c in enumerate(cusps)]
    if min(widths)<=0 or abs(sum(widths)-360)>1e-7:
        raise RuntimeError('Placidus cusps not ordered')
    return cusps,armc

def house_of(x,cusps):
    for i,c in enumerate(cusps):
        if (x-c)%360 < (cusps[(i+1)%12]-c)%360:
            return i+1
    raise RuntimeError('planet outside house partition')

