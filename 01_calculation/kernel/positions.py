"""K1 to K5, T1, B1 to B3: signs, stars, subs, houses, aspects, retrogression, ayanamsa, cusps and positions."""
from fractions import Fraction

from .contract import PlaybookError, half_up
from .tables import (ASPECTS, AYANAMSA, AYANAMSA_AFTER, CAN_RETROGRADE, CIRCLE, DASHA_ORDER, GRAHAS, HORARY, PLANETS,
                     PORT_GRAHAS, SIGNS, SIGN_ARC, SIGN_LORDS, STARS, STAR_ARC, STAR_LORDS, SUB_ARC)

HALF=CIRCLE//2
PORT_CUSPS=(2,3,10,11,12)

def from_lord(lord):
    """The nine dasha lords in order, starting with this one."""
    i=DASHA_ORDER.index(lord)
    return DASHA_ORDER[i:]+DASHA_ORDER[:i]

def lords_at(x):
    """K1.2, K1.3, K2.2. Every interval holds its start and not its end."""
    sign=x//SIGN_ARC
    star,rest=divmod(x,STAR_ARC)
    for sub in from_lord(STAR_LORDS[star]):
        if rest<SUB_ARC[sub]:
            break
        rest-=SUB_ARC[sub]
    return {'sign':SIGNS[sign],'sign_lord':SIGN_LORDS[sign],'star':STARS[star],'star_lord':STAR_LORDS[star],'sub_lord':sub}

def numbered_row(number):
    """T1.1, T1.2."""
    row=HORARY[number]
    return {k:row[k] for k in ('number','start_arcsec','end_arcsec','sign','sign_lord','star','star_lord','sub_lord')}

def ayanamsa(year):
    """B1.1 to B1.3."""
    if year<min(AYANAMSA):
        raise PlaybookError('AYANAMSA_OUT_OF_RANGE')
    if year in AYANAMSA:
        return AYANAMSA[year]
    past=year-AYANAMSA_AFTER['base_year']
    return AYANAMSA_AFTER['base_arcsec']+half_up(past*Fraction(AYANAMSA_AFTER['rate_arcsec_per_year']))

def ascendant(number,aya):
    """B2.1."""
    sidereal=HORARY[number]['start_arcsec']
    return {'sidereal_arcsec':sidereal,'tropical_arcsec':(sidereal+aya)%CIRCLE}

def cusps(asc,port,aya):
    """B2.2, B2.3."""
    at={1:asc['sidereal_arcsec']}
    for h in PORT_CUSPS:
        at[h]=(port[f'house_{h}']-aya)%CIRCLE
    for h,opposite in ((1,7),(2,8),(3,9),(10,4),(11,5),(12,6)):
        at[opposite]=(at[h]+HALF)%CIRCLE
    arcs=[(at[h%12+1]-at[h])%CIRCLE for h in range(1,13)]
    if min(arcs)<=0 or sum(arcs)!=CIRCLE:
        raise PlaybookError('CUSP_ORDER_INVALID')
    result=[]
    for h in range(1,13):
        lords=lords_at(at[h])
        result.append({'house':h,'longitude_arcsec':at[h],'sign':lords['sign'],'owner':lords['sign_lord'],
                       'star':lords['star'],'star_lord':lords['star_lord'],'sub_lord':lords['sub_lord']})
    return result

def house_of(x,cusp_list):
    """K3.1: from a cusp up to, and not including, the next."""
    for i,c in enumerate(cusp_list):
        start,end=c['longitude_arcsec'],cusp_list[(i+1)%12]['longitude_arcsec']
        if (x-start)%CIRCLE<(end-start)%CIRCLE:
            return c['house']

def grahas(port,aya,cusp_list):
    """B3.1, B3.2, K5.1."""
    at={g:(port[g]['tropical_longitude_arcsec']-aya)%CIRCLE for g in PORT_GRAHAS if g in port}
    if 'rahu' in at:
        at['ketu']=(at['rahu']+HALF)%CIRCLE
    result={}
    for g in GRAHAS:
        if g not in at:
            continue
        result[g]={'longitude_arcsec':at[g],**lords_at(at[g]),
                   'retrograde':g in CAN_RETROGRADE and port[g]['is_retrograde']}
        if cusp_list:
            result[g]['house']=house_of(at[g],cusp_list)
    return result

class Sky:
    """The chart's grahas, with the relations of K4 and K5 between them."""
    def __init__(self,placed):
        self.placed=placed

    def sign_index(self,g):
        return self.placed[g]['longitude_arcsec']//SIGN_ARC

    def retrograde(self,g):
        return self.placed[g]['retrograde']

    def same_sign(self,p,q):
        return self.sign_index(p)==self.sign_index(q)

    def aspects_sign(self,p,sign):
        """K4.2, K4.3: counted by sign; the nodes cast none."""
        return (sign-self.sign_index(p))%12+1 in ASPECTS[p]

    def aspects(self,p,q):
        return self.aspects_sign(p,self.sign_index(q))

    def conjoined(self,q):
        """K4.1: of the seven planets, those in the sign of q."""
        return [p for p in PLANETS if p!=q and self.same_sign(p,q)]

    def aspecting(self,q):
        return [p for p in PLANETS if p!=q and self.aspects(p,q)]

    def rejection_reasons(self,g):
        """K5.2."""
        return [f'{k}_retrograde' for k in ('star_lord','sub_lord') if self.retrograde(self.placed[g][k])]

    def rejected(self,g):
        return bool(self.rejection_reasons(g))
