"""S1 to S5 and L1: which houses each graha signifies, cuspal sub lords, and the badhaka and maraka houses."""
from .tables import BADHAKA, GRAHAS, NODES, PLANETS, SIGN_CLASS, in_order

HOUSES=range(1,13)

class Significators:
    """S1.1 to S2.2, worked out once for a chart."""
    def __init__(self,sky,cusps):
        self.sky,self.cusps=sky,cusps
        placed=sky.placed
        self.owner={c['house']:c['owner'] for c in cusps}
        self.occupants={h:[g for g in GRAHAS if placed[g]['house']==h] for h in HOUSES}
        self.direct={g:{placed[g]['house']}|{h for h in HOUSES if self.owner[h]==g} for g in GRAHAS}
        self.agents={n:{'conjoined':sky.conjoined(n),'star_lord':[placed[n]['star_lord']],
                        'aspecting':sky.aspecting(n),'sign_lord':[placed[n]['sign_lord']]} for n in NODES}
        self.of={p:self.direct[p]|self.star_effect(placed[p]['star_lord']) for p in PLANETS}
        for n in NODES:                                                     # S2.2
            self.of[n]=self.direct[n].union(self.direct[placed[n]['star_lord']],*(self.of[q] for q in self.represented(n)))

    def represented(self,node):
        """The planets a node stands for; its star lord is not among them (S2.1)."""
        a=self.agents[node]
        return in_order(a['conjoined']+a['aspecting']+a['sign_lord'])

    def star_effect(self,lord):
        """S2.1."""
        if lord in PLANETS:
            return self.direct[lord]
        return self.direct[lord].union(*(self.direct[q] for q in self.represented(lord)))

    def signifying(self,houses):
        """Every graha whose houses meet these (S5.1)."""
        wanted=set(houses)
        return [g for g in GRAHAS if self.of[g]&wanted]

    def house(self,h):
        """S3.1, S3.2."""
        placed,sky=self.sky.placed,self.sky
        b=self.occupants[h]
        d=[self.owner[h]]
        a=[g for g in GRAHAS if placed[g]['star_lord'] in b]
        c=[g for g in GRAHAS if placed[g]['star_lord'] in d]
        tiers=set(a+b+c+d)
        every=self.signifying([h])
        e=[g for g in GRAHAS if g not in every and any(sky.same_sign(g,t) or sky.aspects(t,g) for t in tiers)]
        return {'house':h,'tier_a':a,'tier_b':b,'tier_c':c,'tier_d':d,
                'node_agency':[g for g in every if g not in tiers],'tier_e':e,'all':every}

    def cuspal_sub_lord(self,cusp):
        """S4.1."""
        sub=cusp['sub_lord']
        star=self.sky.placed[sub]['star_lord']
        flags=self.sky.retrograde(sub),self.sky.retrograde(star)
        return {'house':cusp['house'],'sub_lord':sub,'sub_lord_retrograde':flags[0],'star_lord':star,
                'star_lord_retrograde':flags[1],'unobstructed':not any(flags),'houses_signified':sorted(self.of[sub])}

    def judgment(self,houses,ruling_fruitful):
        """S5.1 to S5.3."""
        found=self.signifying(houses)
        rejected=[g for g in found if self.sky.rejected(g)]
        fruitful=[g for g in found if g not in rejected]
        result={'houses':sorted(houses),'significators':found,'rejected':rejected,'fruitful':fruitful}
        if ruling_fruitful is not None:
            result['common_with_ruling_planets']=[g for g in fruitful if g in ruling_fruitful]
        return result

    def section(self):
        return {'by_graha':{g:sorted(self.of[g]) for g in GRAHAS},
                'by_house':[self.house(h) for h in HOUSES],
                'node_agents':self.agents,
                'cuspal_sub_lords':[self.cuspal_sub_lord(c) for c in self.cusps]}

def rel(base,h):
    """L1.1: house h counted from the base house, the base house being 1."""
    return (base+h-2)%12+1

def badhaka_maraka(base,sign,found=None):
    """L1.1 to L1.3. sign is the one on the cusp of the base house; found is the chart's Significators when there are any."""
    sign_class=SIGN_CLASS[sign]
    badhaka,maraka=rel(base,BADHAKA[sign_class]),[rel(base,2),rel(base,7)]
    result={'base_house':base,'sign_class':sign_class,'badhaka_house':badhaka,'maraka_houses':maraka}
    if found:
        result['badhaka_significators']=found.signifying([badhaka])
        result['maraka_significators']=found.signifying(maraka)
    return result
