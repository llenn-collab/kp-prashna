"""E1 to E3: the planets for the date, the joint periods, the rows a transit must cross, and the windows."""
from .dasha import label, serial
from .significators import rel
from .tables import HORARY, TRANSIT_BODY

def select(question,ruling):
    """E1.1 to E1.4. None when the row gives no event_timing section."""
    row,found=question.row,question.found
    fruitful=ruling.get('fruitful') if ruling else None
    if row['timing_source']=='ruling_planets':
        return None if fruitful is None else {'basis':'ruling_planets','selected':list(fruitful)}
    if row['timing_houses'] is None:
        return None
    houses=sorted({h for e in row['timing_houses'] for h in question.houses(e)})
    significators=found.signifying(houses)
    rejected=[g for g in significators if found.sky.rejected(g)]
    result={'event_houses':houses,'significators':significators,'rejected':rejected}
    left=[g for g in significators if g not in rejected]
    if row.get('drop_houses'):
        unwanted={h for e in row['drop_houses'] for h in question.houses(e)}
        result['dropped']=[g for g in left if found.direct[g]&unwanted]
        left=[g for g in left if g not in result['dropped']]
    common=[g for g in left if g in (fruitful or ())]
    result.update(basis='common' if common else 'significators',selected=common or left)
    return result

def pace(question):
    """E2.2."""
    house=rel(question.base,11)
    who={*question.found.occupants[house],question.found.owner[house]}
    if 'saturn' in who:
        return 'slow'
    return 'fast' if who<={'sun','moon','mercury'} else 'medium'

def joint_periods(dashas,selected,ruling,judgment_day):
    """E3.1, with start and end still on the day count."""
    rank={m['graha']:m['strength_rank'] for m in (ruling or {}).get('members',())}
    return [{'dasha':a,'bhukti':b,'antara':c,'start':start,'end':end,'antara_strength_rank':rank.get(c)}
            for a,_,_,bhuktis in dashas if a in selected
            for b,_,_,antaras in bhuktis if b in selected
            for c,start,end in antaras if c in selected and end>judgment_day]

def windows(transits,body,rows,joint):
    """E3.3."""
    found=[]
    for t in transits:
        if t['body']!=body or t['number'] not in rows:
            continue
        enters,leaves=serial(t['start']),serial(t['end'])
        for p in [{'start':enters,'end':leaves}] if joint is None else joint:
            start,end=max(enters,p['start']),min(leaves,p['end'])
            one_day=enters==leaves and (joint is None or p['start']<=enters<p['end'])
            if start<end or one_day:
                found.append((start,end,t['number']))
    return [{'start':label(s),'end':label(e),'number':n} for s,e,n in sorted(found)]

def section(question,ruling,dashas,judgment_day,horizon,transits):
    result=select(question,ruling)
    if result is None:
        return None
    selected=result['selected']
    result['wait_for_direct']=[g for g in selected if question.sky.retrograde(g)]           # E2.1
    result['pace']=pace(question)
    joint=None
    if dashas and horizon not in ('same_day','within_month'):
        joint=joint_periods(dashas,selected,ruling,judgment_day)
        result['joint_periods']=[{**p,'start':label(p['start']),'end':label(p['end'])} for p in joint]
    rows=[r for r in HORARY.values() if r['star_lord'] in selected and r['sub_lord'] in selected]      # E3.2
    result['transit_rows']=[r['number'] for r in rows if r['sign_lord'] in selected]
    result['transit_rows_without_sign']=[r['number'] for r in rows if r['sign_lord'] not in selected]
    if horizon:
        result['transit_body']=TRANSIT_BODY[horizon]
        if transits is not None:
            result['date_windows']=windows(transits,result['transit_body'],set(result['transit_rows']),joint)
    return result
