"""D1, D2: balance, and dasha, bhukti and antara on the 30-day-month count."""
from fractions import Fraction

from .contract import half_up
from .positions import from_lord
from .tables import STAR_ARC, YEARS

def serial(date):
    """D1.3. Day 31 counts as day 1 of the next month."""
    return date['year']*360+(date['month']-1)*30+date['day']-1

def label(s):
    return {'year':s//360,'month':s%360//30+1,'day':s%30+1}

def balance_from_moon(moon):
    """D1.2."""
    rest=STAR_ARC-moon['longitude_arcsec']%STAR_ARC
    days=half_up(Fraction(rest*YEARS[moon['star_lord']]*360,STAR_ARC))
    return {'lord':moon['star_lord'],'years':days//360,'months':days%360//30,'days':days%30}

def _antaras(a,b,start):
    """D2.3: ends are added up exactly and rounded once."""
    result,total,begin=[],Fraction(0),start
    for c in from_lord(b):
        total+=Fraction(YEARS[a]*YEARS[b]*YEARS[c],40)
        end=start+half_up(total)
        result.append((c,begin,end))
        begin=end
    return result

def periods(balance,judgment_day):
    """D2.1 to D2.3 as (lord, start, end, parts) on the day count."""
    days=balance['years']*360+balance['months']*30+balance['days']
    start=judgment_day+days-360*YEARS[balance['lord']]
    if start>judgment_day:
        raise ValueError('the balance is longer than the whole dasha')
    result=[]
    for a in from_lord(balance['lord']):
        bhuktis,begin=[],start
        for b in from_lord(a):
            end=begin+3*YEARS[a]*YEARS[b]
            bhuktis.append((b,begin,end,_antaras(a,b,begin)))
            begin=end
        result.append((a,start,start+360*YEARS[a],bhuktis))
        start+=360*YEARS[a]
    return result

def lords_on(dashas,day):
    """D2.4: a period holds its start day and not its end day. None when the day lies outside the 120 years."""
    lords,level=[],dashas
    while level:
        held=next((p for p in level if p[1]<=day<p[2]),None)
        if held is None:
            return None
        lords.append(held[0])
        level=held[3] if len(held)>3 else None
    return lords

def section(balance,dashas,judgment_day):
    def record(p):
        return {'lord':p[0],'start':label(p[1]),'end':label(p[2])}
    running=lords_on(dashas,judgment_day)
    return {'balance':balance,
            'dashas':[{**record(d),'bhuktis':[{**record(b),'antaras':[record(c) for c in b[3]]} for b in d[3]]} for d in dashas],
            'running':dict(zip(('dasha','bhukti','antara'),running))}
