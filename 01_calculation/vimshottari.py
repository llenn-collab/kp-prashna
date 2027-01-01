"""One exact proportional partition of the circle in Vimshottari order. Dasha dates are in kernel/dasha.py."""
from fractions import Fraction

LORDS=('Ketu','Venus','Sun','Moon','Mars','Rahu','Jupiter','Saturn','Mercury')
YEARS=dict(zip(LORDS,(7,20,6,10,7,18,16,19,17)))

def rotation(lord):
    i=LORDS.index(lord)
    return LORDS[i:]+LORDS[:i]

def segments(start,end,lord):
    """Half-open proportional intervals, exact relative to the supplied endpoints."""
    cur,end=Fraction(start),Fraction(end)
    span=end-cur
    for i,sub in enumerate(rotation(lord)):
        stop=end if i==8 else cur+span*YEARS[sub]/120
        yield cur,stop,sub
        cur=stop
