"""R1 to R5: the planets that rule the moment of judgment."""
from .positions import lords_at
from .tables import CIRCLE, NODES, WEEKDAYS, WEEKDAY_LORDS, in_order

ROLES=('ascendant_sign_lord','moon_star_lord','moon_sign_lord','day_lord','ascendant_star_lord')
STRENGTH={'ascendant_sign_lord':1,'moon_star_lord':2,'moon_sign_lord':3,'day_lord':4}      # R5.1
LINKS=(('conjoined',3),('aspecting',2),('sign_lord',1))                                     # R5.2: below 4r

def day_lord(calendar):
    """R1.1: the day runs from sunrise to sunrise."""
    i=WEEKDAYS.index(calendar['weekday'])
    return WEEKDAY_LORDS[WEEKDAYS[i-1 if calendar['before_sunrise'] else i]]

def roles(calendar,moon,actual_ascendant_tropical,aya):
    """R1.1. Returns the actual ascendant and the five roles."""
    x=(actual_ascendant_tropical-aya)%CIRCLE
    asc=lords_at(x)
    return {'actual_ascendant':{'longitude_arcsec':x,'sign':asc['sign'],'star':asc['star']},
            'roles':{'ascendant_sign_lord':asc['sign_lord'],'moon_star_lord':moon['star_lord'],'moon_sign_lord':moon['sign_lord'],
                     'day_lord':day_lord(calendar),'ascendant_star_lord':asc['star_lord']}}

def members(held,sky,role_set):
    """R2.1 to R5.3: members, fruitful and strongest."""
    counted=ROLES if role_set=='five' else ROLES[:4]
    rulers=in_order(held[r] for r in counted)
    links={n:{'conjoined':[p for p in sky.conjoined(n) if p in rulers],
              'aspecting':[p for p in sky.aspecting(n) if p in rulers],
              'sign_lord':[p for p in [sky.placed[n]['sign_lord']] if p in rulers]} for n in NODES}
    ranks_of=lambda g: [STRENGTH[r] for r in counted if held[r]==g and r in STRENGTH]
    result=[]
    for g in in_order(rulers+[n for n in NODES if any(links[n].values())]):
        represents=links.get(g,{'conjoined':[],'aspecting':[],'sign_lord':[]})
        scores=[4*r for r in ranks_of(g)]
        scores+=[4*r-less for kind,less in LINKS for p in represents[kind] for r in ranks_of(p)]
        reasons=sky.rejection_reasons(g)
        result.append({'graha':g,'roles':[r for r in ROLES if held[r]==g],'represents':represents,
                       'strength_rank':min(scores,default=None),'rejected':bool(reasons),'rejection_reasons':reasons,
                       'delayed':sky.retrograde(g)})
    fruitful=[m for m in result if not m['rejected']]
    ranked=[m for m in fruitful if m['strength_rank'] is not None]
    return {'members':result,'fruitful':[m['graha'] for m in fruitful],
            'strongest':min(ranked,key=lambda m:m['strength_rank'])['graha'] if ranked else None}
