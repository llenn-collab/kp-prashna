"""Q1 to Q3: yes or no to a question, from its row in TBL-TOPICS."""
from .dasha import lords_on, serial
from .significators import rel
from .tables import BADHAKA, SIGNS, SIGN_CLASS, SIGN_LORDS, TOPICS, in_order

GROUPS={'maraka':(2,7),'six_or_ten':(6,10),'two_six_or_eleven':(2,6,11),'eight_or_twelve':(8,12)}      # Q2.2
WORST_FIRST=('DENIED','CONFLICT','UNDECIDED','PROMISED')                                               # Q2.5

class Question:
    """One question put to one chart."""
    def __init__(self,topic,base,found,dashas=None,event_date=None):
        self.topic,self.row,self.base=topic,TOPICS[topic],base
        self.found,self.sky=found,found.sky
        self.dashas,self.event_date=dashas,event_date

    # houses
    def house(self,h):
        return rel(self.base,h)

    def houses(self,entry):
        """One entry of a row as houses of the chart: a house, or a group opened out (Q2.2)."""
        if entry=='badhaka':
            return (self.house(BADHAKA[SIGN_CLASS[self.found.cusps[self.base-1]['sign']]]),)
        return tuple(self.house(h) for h in (GROUPS[entry] if isinstance(entry,str) else (entry,)))

    def spoken_for(self,level,sub,star):
        """Q2.2: the houses X the sub lord speaks for."""
        if level=='star':
            return self.found.star_effect(star)
        if level=='star_occupied':
            return {self.sky.placed[star]['house']}
        return self.found.of[sub] if level=='sub' else set()

    def met(self,side,x):
        """Whether X meets all or any of the entries; a group counts once any of its houses is there."""
        hits=[any(h in x for h in self.houses(e)) for e in side['houses']]
        return all(hits) if side['mode']=='all' else any(hits)

    def listed(self,side,x):
        """Q2.4: the houses of a side found in X, in the order they follow the base house."""
        if side is None:
            return []
        return sorted({h for e in side['houses'] for h in self.houses(e) if h in x},key=lambda h:(h-self.base)%12)

    # conditions
    def connected(self,x,p):
        at=self.sky.placed[x]
        return x==p or p in (at['star_lord'],at['sub_lord'],at['sign_lord']) or self.sky.same_sign(x,p) or self.sky.aspects(p,x)

    def linked(self,a,b):
        """houses_linked: a planet of the one stands in or owns the other, or aspects the sign on its cusp."""
        a,b=self.house(a),self.house(b)
        for one,other in ((a,b),(b,a)):
            sign=SIGNS.index(self.found.cusps[other-1]['sign'])
            for p in {*self.found.occupants[one],self.found.owner[one]}:
                if other in self.found.direct[p] or self.sky.aspects_sign(p,sign):
                    return True
        return False

    def holds(self,test,sub,star):
        """Q3.2."""
        name,of=test['test'],test['of']
        if name=='direct':
            return not any(self.sky.retrograde(p) for p in of)
        if name=='houses_linked':
            return self.linked(*of)
        who,kind=name[:name.index('_lord')+5],name[name.index('_lord')+6:]
        x={'sub_lord':sub,'star_lord':star}[who]
        sign=self.sky.placed[x]['sign']
        return {'in':lambda:x in of,
                'not_in':lambda:x not in of,
                'sign_in':lambda:sign in of,
                'sign_not_in':lambda:sign not in of,
                'owns_sign_in':lambda:any(SIGN_LORDS[SIGNS.index(s)]==x for s in of),
                'connected':lambda:any(self.connected(x,p) for p in of),
                'aspected_by':lambda:any(self.sky.aspects(p,x) for p in of),
                'afflicted_by':lambda:any(p!=x and (self.sky.same_sign(p,x) or self.sky.aspects(p,x)) for p in of),
                }[kind]()

    def all_hold(self,clauses,sub,star):
        """Q3.1: every clause must hold; a clause holds when one of its tests does."""
        return all(any(self.holds(t,sub,star) for t in clause) for clause in clauses)

    # deciding
    def motion(self,rule,sub,star):
        """Q2.3."""
        retro=self.sky.retrograde
        denied,delayed={
            'general':lambda:(retro(star),retro(sub)),
            'either':lambda:(retro(sub) or retro(star),False),
            'star':lambda:(retro(star),False),
            'sub':lambda:(retro(sub),False),
            'sub_falls_through':lambda:(retro(star) or retro(self.sky.placed[sub]['sub_lord']),retro(sub)),
            'none':lambda:(False,False),
        }[rule]()
        if rule=='none':
            return 'not_tested'
        return 'denied' if denied else 'delayed' if delayed else 'clear'

    def lords(self,cusp):
        """Q2.1."""
        house=self.house(cusp)
        sub=self.found.cusps[house-1]['sub_lord']
        return house,sub,self.sky.placed[sub]['star_lord']

    def decide(self,rule):
        """Q2.4 for one decider. Returns the decider and its labels with whether each needs a yes."""
        house,sub,star=self.lords(rule['cusp'])
        x=self.spoken_for(rule['level'],sub,star)
        motion=self.motion(rule['motion'],sub,star)
        fav=rule['favourable'] is None or self.met(rule['favourable'],x)
        adv=self.met(rule['adverse'],x) if rule['adverse'] else bool(rule['adverse_conditions'])
        adv=adv and self.all_hold(rule['adverse_conditions'],sub,star)
        conditions=self.all_hold(rule['conditions'],sub,star)
        if motion=='denied':
            outcome='DENIED'
        elif not conditions:
            outcome='DENIED' if adv or rule['otherwise']=='denied' or rule['level'] is None else 'UNDECIDED'
        elif fav and adv:
            outcome={'favourable':'PROMISED','adverse':'DENIED','conflict':'CONFLICT'}[rule['both']]
        elif fav:
            outcome='PROMISED'
        elif adv:
            outcome='DENIED'
        else:
            outcome=rule['otherwise'].upper()
        labels=[]
        if rule['denied_label'] and motion=='denied':
            labels.append((rule['denied_label'],False))
        for l in rule['labels']:                                            # Q2.6
            if ((not l['houses'] or self.met(l,self.spoken_for(l['level'],sub,star)))
                    and self.all_hold(l['conditions'],sub,star)):
                labels.append((l['label'],l['needs_promise']))
        return {'house':house,'sub_lord':sub,'star_lord':star,'motion':motion,
                'favourable_houses':self.listed(rule['favourable'],x),'adverse_houses':self.listed(rule['adverse'],x),
                'conditions_met':conditions,'outcome':outcome},labels

    def section(self):
        """Q2.5 to Q2.8."""
        result={'topic':self.topic,'base_house':self.base,'outcome':'NOT_JUDGED','delayed':False,'labels':[],'deciders':[]}
        if self.row['kind']=='ladder':
            result['outcome']='UNDECIDED'
            for rung in self.row['ladder']:
                _,sub,star=self.lords(rung['cusp'])
                if self.all_hold(rung['conditions'],sub,star):
                    result.update(outcome=rung['outcome'],labels=[rung['label']] if rung['label'] else [])
                    break
            return result
        if self.row['kind']=='lords_at_date':
            lords=lords_on(self.dashas,serial(self.event_date)) if self.dashas and self.event_date else None
            if lords:
                wanted={self.house(h) for h in self.row['houses_at_date']}
                missing=in_order(g for g in lords if not self.found.of[g]&wanted)
                result.update(outcome='DENIED' if missing else 'PROMISED',lords_at_date=lords,lords_not_signifying=missing)
            return result
        decided=[self.decide(rule) for rule in self.row['deciders']]
        if decided:
            order=WORST_FIRST if self.row['combine']=='all' else WORST_FIRST[::-1]
            result['outcome']=min((d['outcome'] for d,_ in decided),key=order.index)
            result['deciders']=[d for d,_ in decided]
            promised=result['outcome']=='PROMISED'
            result['delayed']=promised and any(d['motion']=='delayed' for d,_ in decided)
            for _,labels in decided:
                for name,needs_promise in labels:
                    if (promised or not needs_promise) and name not in result['labels']:
                        result['labels'].append(name)
        return result
