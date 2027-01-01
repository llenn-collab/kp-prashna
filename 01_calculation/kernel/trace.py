"""DerivationTrace: the same chart again as numbered steps, each with its clause, table, page, inputs and result (K0.7).

It reads the finished ChartState and shows how each value follows. ChartState never reads it.
"""
from .dasha import serial
from .positions import from_lord
from .tables import (AYANAMSA, CAN_RETROGRADE, CIRCLE, CLAUSE_SOURCES, HORARY, SIGN_ARC, STAR_ARC, STAR_LORDS, SUB_ARC, TOPICS,
                     TRANSIT_BODY, YEARS)

class _Ledger:
    def __init__(self):
        self.steps=[]

    def add(self,rule,formula,inputs,output,table=None,source=None,**working):
        step={'step_id':len(self.steps)+1,'rule_ref':rule,'table_ref':table,
              'provenance_ref':source or CLAUSE_SOURCES[rule],'formula':formula,'inputs':inputs}
        step.update({k:v for k,v in working.items() if v})
        step['output']=output
        self.steps.append(step)

    def lords(self,x,got,**who):
        """K1.2, K1.3, K2.2 for one longitude."""
        sign,in_sign=divmod(x,SIGN_ARC)
        star,rest=divmod(x,STAR_ARC)
        lord=got.get('sign_lord',got.get('owner'))
        self.add('K1.2','floor(x / 108000)',{**who,'x':x},{'sign':got['sign'],'sign_lord':lord},'TBL-SIGNS',
                 intermediates={'sign_index':sign},remainders={'within_sign':in_sign})
        self.add('K1.3','floor(x / 48000)',{**who,'x':x},{'star':got['star'],'star_lord':got['star_lord']},'TBL-STARS',
                 intermediates={'star_index':star},remainders={'within_star':rest})
        passed,left={},rest
        for g in from_lord(STAR_LORDS[star]):
            passed[f'{g}_sub']=SUB_ARC[g]
            if left<SUB_ARC[g]:
                break
            left-=SUB_ARC[g]
        self.add('K2.2','subs in dasha order from the star lord; rest < length decides',{**who,'rest':rest},
                 {'sub_lord':got['sub_lord']},'TBL-DASHA-YEARS',intermediates=passed,remainders={'within_sub':left})

def derivation_trace(state,inputs):
    log=_Ledger()
    if 'error' in state:
        log.add('K0.5','first check that fails, in the order of the list',
                {k:v for k,v in inputs.items() if k!='input_ports'} | {'cast':inputs['input_ports']['cast'],
                 'calendrical':inputs['input_ports']['calendrical']},state['error'])
    else:
        ports=inputs['input_ports']
        _chart(log,state,ports)
        _dasha(log,state,inputs)
        _ruling(log,state,ports)
        _significators(log,state)
        _question(log,state,inputs)
        _timing(log,state,inputs)
        if not log.steps:
            log.add('K0.3','no section has its inputs pinned',{},{})
    return {'chart_id':state['chart_id'],'lineage_profile':state['lineage_profile'],'steps':log.steps}

def _chart(log,state,ports):
    row=state.get('sub_lord_tables')
    if row:
        locus=HORARY[row['number']]['locus']
        source=f"SRC-KR6 {locus['kr6']}" if 'kr6' in locus else f"SRC-KAB {locus['kab']}"
        log.add('T1.1','row whose number is horary_number',{'horary_number':row['number']},
                {'start_arcsec':row['start_arcsec'],'end_arcsec':row['end_arcsec']},'TBL-HORARY-249',source)
        log.lords(row['start_arcsec'],row)
    core=state.get('rasi_bhava_core')
    if not core:
        return
    aya,year=core['ayanamsa_arcsec'],ports['calendrical']['civil_date']['year']
    if year in AYANAMSA:
        log.add('B1.1','row of the civil year',{'year':year},{'ayanamsa_arcsec':aya},'TBL-AYANAMSA')
    else:
        log.add('B1.2','85620 + half_up((year - 2001) * 50.2388475)',{'year':year},{'ayanamsa_arcsec':aya},'TBL-AYANAMSA')
    asc=core.get('ascendant')
    if asc:
        log.add('B2.1','(sidereal + ayanamsa) mod 1296000',{'sidereal_arcsec':asc['sidereal_arcsec'],'ayanamsa_arcsec':aya},
                {'tropical_arcsec':asc['tropical_arcsec']})
    cusps=core.get('cusps',[])
    sky=ports['astronomical'] or {}
    for c in cusps:
        h,x=c['house'],c['longitude_arcsec']
        port=sky['cusps_tropical_arcsec'].get(f'house_{h}')
        if h==1:
            log.add('B2.2','the numbered ascendant',{'house':1,'sidereal_arcsec':x},{'longitude_arcsec':x})
        elif port is not None:
            log.add('B2.2','(port cusp - ayanamsa) mod 1296000',{'house':h,'port_arcsec':port,'ayanamsa_arcsec':aya},{'longitude_arcsec':x})
        else:
            other=(h+5)%12+1
            log.add('B2.2','(opposite cusp + 648000) mod 1296000',
                    {'house':h,'opposite_house':other,'opposite_arcsec':cusps[other-1]['longitude_arcsec']},{'longitude_arcsec':x})
        log.lords(x,c,house=h)
        log.add('K3.2','lord of the sign that holds the cusp',{'house':h,'sign':c['sign']},{'owner':c['owner']},'TBL-SIGNS')
    if cusps:
        arcs=[(cusps[(i+1)%12]['longitude_arcsec']-c['longitude_arcsec'])%CIRCLE for i,c in enumerate(cusps)]
        log.add('B2.3','every arc positive and the sum 1296000',{'arcs':arcs},{'sum':sum(arcs)})
    for g,p in core.get('grahas',{}).items():
        x=p['longitude_arcsec']
        if g=='ketu':
            log.add('B3.1','(rahu + 648000) mod 1296000',{'rahu':core['grahas']['rahu']['longitude_arcsec']},{'longitude_arcsec':x})
        else:
            log.add('B3.1','(tropical - ayanamsa) mod 1296000',
                    {'graha':g,'tropical_arcsec':sky['grahas'][g]['tropical_longitude_arcsec'],'ayanamsa_arcsec':aya},{'longitude_arcsec':x})
        log.lords(x,p,graha=g)
        if 'house' in p:
            c=cusps[p['house']-1]
            following=cusps[p['house']%12]
            log.add('K3.1','(x - cusp[h]) mod circle < (cusp[h+1] - cusp[h]) mod circle',
                    {'graha':g,'x':x,'cusp':c['longitude_arcsec'],'next_cusp':following['longitude_arcsec']},{'house':p['house']},
                    remainders={'past_cusp':(x-c['longitude_arcsec'])%CIRCLE})
        flag=sky['grahas'][g]['is_retrograde'] if g!='ketu' else None
        log.add('K5.1','the port flag for mars to saturn; never for sun, moon and the nodes',
                {'graha':g,'port_flag':flag,'can_be_retrograde':g in CAN_RETROGRADE},{'retrograde':p['retrograde']})

def _dasha(log,state,inputs):
    section=state.get('vimshottari_dasha')
    if not section:
        return
    balance=section['balance']
    if 'stated_balance' in inputs:
        log.add('D1.1','stated_balance is used as it stands',{'stated_balance':inputs['stated_balance']},balance)
    else:
        moon=state['rasi_bhava_core']['grahas']['moon']
        rest=STAR_ARC-moon['longitude_arcsec']%STAR_ARC
        days=balance['years']*360+balance['months']*30+balance['days']
        log.add('D1.2','half_up(rest * years * 360 / 48000)',{'rest':rest,'years':YEARS[balance['lord']]},balance,'TBL-DASHA-YEARS',
                intermediates={'balance_days':days},remainders={'numerator_mod_48000':rest*YEARS[balance['lord']]*360%STAR_ARC})
    date=inputs['input_ports']['calendrical']['civil_date']
    first=section['dashas'][0]
    log.add('D2.1','end = J + balance_days; start = end - 360 * years; the other dashas follow in order',
            {'civil_date':date,'balance':balance},{d['lord']:{'start':d['start'],'end':d['end']} for d in section['dashas']},'TBL-DASHA-YEARS',
            intermediates={'J':serial(date),'first_end':serial(first['end'])})
    for d in section['dashas']:
        log.add('D2.2','3 * years[a] * years[b] days each, from the dasha lord itself',{'dasha':d['lord'],'start':d['start']},
                {b['lord']:b['end'] for b in d['bhuktis']},'TBL-DASHA-YEARS')
        for b in d['bhuktis']:
            log.add('D2.3','start + half_up(sum of years[a] * years[b] * years[c] / 40), from the bhukti lord itself',
                    {'dasha':d['lord'],'bhukti':b['lord'],'start':b['start']},{c['lord']:c['end'] for c in b['antaras']},'TBL-DASHA-YEARS')
    log.add('D2.4','the period that holds J; the end day belongs to the next',{'J':serial(date)},section['running'])

def _ruling(log,state,ports):
    section=state.get('ruling_planets')
    if not section:
        return
    asc,roles,calendar=section['actual_ascendant'],section['roles'],ports['calendrical']
    log.add('R1.1','day lord: sunrise to sunrise; the others from the actual ascendant and the Moon',
            {'actual_ascendant_tropical_arcsec':ports['astronomical']['actual_ascendant_tropical_arcsec'],
             'weekday':calendar['weekday'],'before_sunrise':calendar['before_sunrise']},roles,'TBL-WEEKDAY-LORDS',
            intermediates={'actual_ascendant_arcsec':asc['longitude_arcsec'],'sign':asc['sign'],'star':asc['star']})
    if 'members' not in section:
        return
    role_set=state['boundary_params']['ruling_planet_roles']
    log.add('R2.1','which roles count',{'ruling_planet_roles':role_set},{m['graha']:m['roles'] for m in section['members'] if m['roles']})
    placed=state['rasi_bhava_core']['grahas']
    for m in section['members']:
        g=m['graha']
        if any(m['represents'].values()):
            log.add('R3.1','ruling planets conjoined with the node, aspecting it, or lord of its sign',
                    {'node':g,'sign':placed[g]['sign']},m['represents'],'TBL-ASPECTS')
        log.add('R4.1','rejected when the star lord or the sub lord is retrograde; delayed when itself retrograde',
                {'graha':g,'star_lord':placed[g]['star_lord'],'sub_lord':placed[g]['sub_lord']},
                {'rejected':m['rejected'],'rejection_reasons':m['rejection_reasons'],'delayed':m['delayed']})
        log.add('R5.2','smallest of 4r for a role held; 4r-3, 4r-2, 4r-1 for a planet represented by conjunction, aspect, sign',
                {'graha':g,'roles':m['roles'],'represents':m['represents']},{'strength_rank':m['strength_rank']})
    log.add('R5.3','fruitful member with the smallest strength_rank',{'fruitful':section['fruitful']},{'strongest':section['strongest']})

def _significators(log,state):
    section=state.get('significators')
    if section:
        placed,cusps=state['rasi_bhava_core']['grahas'],state['rasi_bhava_core']['cusps']
        direct={g:sorted({p['house']}|{c['house'] for c in cusps if c['owner']==g}) for g,p in placed.items()}
        for g,p in placed.items():
            log.add('S1.1','house occupied, with the houses owned',{'graha':g,'occupies':p['house']},{'direct':direct[g]})
        for n,a in section['node_agents'].items():
            log.add('S1.2','planets in the sign of the node, its star lord, planets aspecting it, its sign lord',
                    {'node':n,'sign':placed[n]['sign']},a,'TBL-ASPECTS')
        for g,p in placed.items():
            if g in section['node_agents']:
                log.add('S2.2','direct(n) + direct(star_lord(n)) + S(q) for each q conjoined, aspecting or sign lord',
                        {'graha':g,'star_lord':p['star_lord'],'agents':section['node_agents'][g]},{'houses':section['by_graha'][g]})
            else:
                log.add('S2.1','direct(p) + star_effect(star_lord(p))',{'graha':g,'direct':direct[g],'star_lord':p['star_lord']},
                        {'houses':section['by_graha'][g]})
        for h in section['by_house']:
            log.add('S3.1','occupants b, in their stars a, owner d, in the star of the owner c; all by S(p)',{'house':h['house']},
                    {k:h[k] for k in ('tier_a','tier_b','tier_c','tier_d','node_agency','all')})
            log.add('S3.2','not in all, and in the sign of a member of tiers a to d or aspected by one',{'house':h['house']},{'tier_e':h['tier_e']},'TBL-ASPECTS')
        for c in section['cuspal_sub_lords']:
            log.add('S4.1','sub lord of the cusp, its star lord, both motions, and S(sub_lord)',{'house':c['house']},
                    {k:v for k,v in c.items() if k!='house'})
        j=section.get('judgment')
        if j:
            log.add('S5.1','every p whose S(p) meets the houses',{'houses':j['houses']},{'significators':j['significators']})
            log.add('S5.2','those that K5.2 rejects, and the rest',{'significators':j['significators']},{'rejected':j['rejected'],'fruitful':j['fruitful']})
            if 'common_with_ruling_planets' in j:
                log.add('S5.3','fruitful in both lists',{'fruitful':j['fruitful'],'ruling_planets':state['ruling_planets']['fruitful']},
                        {'common_with_ruling_planets':j['common_with_ruling_planets']})
    b=state.get('badhaka_maraka')
    if b:
        log.add('L1.1','rel(TBL-BADHAKA[sign_class]); rel(2), rel(7)',{'base_house':b['base_house'],'sign_class':b['sign_class']},
                {'badhaka_house':b['badhaka_house'],'maraka_houses':b['maraka_houses']},'TBL-BADHAKA')
        if 'badhaka_significators' in b:
            log.add('L1.3','every p whose S(p) has the house',{'badhaka_house':b['badhaka_house'],'maraka_houses':b['maraka_houses']},
                    {k:b[k] for k in ('badhaka_significators','maraka_significators')})

def _question(log,state,inputs):
    section=state.get('topic_judgment')
    if not section:
        return
    ask,row=inputs['question'],TOPICS[section['topic']]
    source=f"SRC-KR6 {row['locus']}"
    log.add('Q1.2','base_house, or the house of person, or 1',{k:ask[k] for k in ('topic','person','base_house') if k in ask},
            {'base_house':section['base_house']},'TBL-RELATIONS')
    for d,rule in zip(section['deciders'],row['deciders']):
        who={'house':d['house'],'sub_lord':d['sub_lord'],'star_lord':d['star_lord']}
        log.add('Q2.1','sub lord of the deciding cusp, and its star lord',{'cusp':rule['cusp'],'house':d['house']},
                {'sub_lord':d['sub_lord'],'star_lord':d['star_lord']},'TBL-TOPICS',source)
        log.add('Q2.3',f"motion rule {rule['motion']}",who,{'motion':d['motion']},'TBL-TOPICS',source)
        log.add('Q2.2',f"houses spoken for at level {rule['level']}, against the row",
                {**who,'favourable':rule['favourable'],'adverse':rule['adverse']},
                {'favourable_houses':d['favourable_houses'],'adverse_houses':d['adverse_houses']},'TBL-TOPICS',source)
        if rule['conditions'] or rule['adverse_conditions']:
            log.add('Q3.1','every clause holds, a clause when one of its tests does',
                    {**who,'conditions':rule['conditions'],'adverse_conditions':rule['adverse_conditions']},
                    {'conditions_met':d['conditions_met']},'TBL-TOPICS',source)
        log.add('Q2.4','motion, conditions, favourable, adverse, in that order',
                {'motion':d['motion'],'conditions_met':d['conditions_met'],'both':rule['both'],'otherwise':rule['otherwise']},
                {'outcome':d['outcome']},'TBL-TOPICS',source)
    outcome={'outcome':section['outcome'],'labels':section['labels']}
    if row['kind']=='ladder':
        log.add('Q2.7','first rung whose conditions hold; none is UNDECIDED',{'topic':section['topic']},outcome,'TBL-TOPICS',source)
    elif row['kind']=='lords_at_date':
        log.add('Q2.8','each lord of the day must have one of houses_at_date in S',
                {'event_date':ask.get('event_date'),'houses_at_date':row['houses_at_date']},
                {**outcome,**{k:section[k] for k in ('lords_at_date','lords_not_signifying') if k in section}},'TBL-TOPICS',source)
    else:
        log.add('Q2.5',f"combine = {row['combine']}; a row without deciders is NOT_JUDGED",
                {'outcomes':[d['outcome'] for d in section['deciders']]},{'outcome':section['outcome']},'TBL-TOPICS',source)
        log.add('Q2.6','delayed when promised and a decider is delayed; labels whose houses and conditions are met',
                {'outcome':section['outcome'],'motions':[d['motion'] for d in section['deciders']]},
                {'delayed':section['delayed'],'labels':section['labels']},'TBL-TOPICS',source)

def _timing(log,state,inputs):
    section=state.get('event_timing')
    if not section:
        return
    ask,row=inputs['question'],TOPICS[state['topic_judgment']['topic']]
    source=f"SRC-KR6 {row['locus']}"
    horizon=ask.get('horizon')
    if section['basis']=='ruling_planets':
        log.add('E1.4','the fruitful ruling planets',{'topic':row['topic']},{'selected':section['selected']},'TBL-TOPICS',source)
    else:
        log.add('E1.1','significators of the timing houses; those K5.2 rejects',{'timing_houses':row['timing_houses']},
                {k:section[k] for k in ('event_houses','significators','rejected')},'TBL-TOPICS',source)
        if 'dropped' in section:
            log.add('E1.3','those left that stand in or own a dropped house',{'drop_houses':row['drop_houses']},{'dropped':section['dropped']},'TBL-TOPICS',source)
        log.add('E1.2','in common with the fruitful ruling planets; if none, the significators left',
                {'ruling_planets':state.get('ruling_planets',{}).get('fruitful')},{'basis':section['basis'],'selected':section['selected']})
    log.add('E2.1','selected and retrograde',{'selected':section['selected']},{'wait_for_direct':section['wait_for_direct']})
    log.add('E2.2','saturn slow; only sun, moon, mercury fast; otherwise medium',
            {'house_11_from_base':(state['topic_judgment']['base_house']+9)%12+1},{'pace':section['pace']})
    if 'joint_periods' in section:
        log.add('E3.1','antaras whose three lords are all selected and that end after the day of judgment',
                {'selected':section['selected']},{'joint_periods':section['joint_periods']})
    log.add('E3.2','rows whose sign, star and sub lords are selected; star and sub only apart',
            {'selected':section['selected'],'horizon':horizon},{k:section[k] for k in ('transit_body','transit_rows','transit_rows_without_sign') if k in section},
            'TBL-TRANSIT-BODY' if horizon in TRANSIT_BODY else 'TBL-HORARY-249')
    if 'date_windows' in section:
        log.add('E3.3','overlap of each transit with each joint period',{'body':section['transit_body'],'horizon':horizon},{'date_windows':section['date_windows']})
