"""Placidus cusps that belong to a numbered ascendant (B2.4). The moment of judgment plays no part except for the obliquity of the date."""
import math
from ephemeris import placidus_armc

def numbered_cusps(ascendant,lat,eps):
    """Twelve tropical cusps in degrees for a tropical ascendant, and the ARMC at which it rises."""
    if not all(map(math.isfinite,(ascendant,lat,eps))) or abs(lat)>=66:
        raise ValueError('finite geometry and latitude strictly between -66 and 66 required for Placidus')
    lam=math.radians(ascendant%360)
    e=math.radians(eps)
    phi=math.radians(lat)
    ra=math.atan2(math.sin(lam)*math.cos(e),math.cos(lam))
    dec=math.asin(math.sin(e)*math.sin(lam))
    ha=-math.acos(-math.tan(phi)*math.tan(dec))
    armc=math.degrees(ra+ha)%360
    cusps=list(placidus_armc(armc,lat,eps))
    if abs((cusps[0]-ascendant+180)%360-180)>1e-7:
        raise RuntimeError('ascendant inversion failed')
    widths=[(cusps[(i+1)%12]-c)%360 for i,c in enumerate(cusps)]
    if min(widths)<=0 or abs(sum(widths)-360)>1e-7:
        raise RuntimeError('Placidus cusps not ordered')
    return cusps,armc
