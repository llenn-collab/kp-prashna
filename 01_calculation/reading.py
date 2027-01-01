"""A finished chart as plain text. It only lays out what ChartState holds and says nothing about any question."""

def name(graha):
    return graha.capitalize()

def names(grahas):
    return ', '.join(map(name,grahas)) or 'none'

def houses(numbers):
    return ', '.join(map(str,numbers)) or 'none'

def day(d):
    return f"{d['day']}-{d['month']}-{d['year']}"

def place(p):
    x=p['longitude_arcsec']%108000
    return f"{x//3600:02d}°{x%3600//60:02d}'{x%60:02d}\" {name(p['sign']):<12}{name(p['star_lord']):<9}{name(p['sub_lord']):<9}"

def reading(calculation):
    s,p=calculation.chart_state,calculation.provenance
    row,core,d,r,g,b=(s[k] for k in ('sub_lord_tables','rasi_bhava_core','vimshottari_dasha','ruling_planets','significators','badhaka_maraka'))
    lines=[f"Number {row['number']}: {name(row['sign'])}, star of {name(row['star_lord'])}, sub of {name(row['sub_lord'])}",
           f"Judged {p['judgment_local']} at {p['latitude']}, {p['longitude']}",
           '',f"{'Cusp':<9}{'Position':<23}{'Star':<9}{'Sub':<9}Sub lord signifies"]
    lines+=[f"{c['house']:<9}{place(c)}{houses(q['houses_signified'])}" for c,q in zip(core['cusps'],g['cuspal_sub_lords'])]
    lines+=['',f"{'Planet':<9}{'Position':<23}{'Star':<9}{'Sub':<9}House  Signifies"]
    lines+=[f"{name(k):<9}{place(x)}{x['house']:<7}{houses(g['by_graha'][k])}{'  (retrograde)' if x['retrograde'] else ''}" for k,x in core['grahas'].items()]
    lines+=['','Significators of each house: A in the star of an occupant, B occupants, C in the star of the owner, D owner']
    lines+=[f"{h['house']:<4}"+'; '.join(f"{t.upper()} {names(h['tier_'+t])}" for t in 'abcd')+(f"; also {names(h['node_agency'])} (by way of a node)" if h['node_agency'] else '')
            for h in g['by_house']]
    if 'judgment' in g:
        lines.append(f"Houses {houses(g['judgment']['houses'])}: signified by {names(g['judgment']['significators'])}")
    lines+=['',f"Ruling planets: {names(m['graha'] for m in r['members'])}"]
    away=[m['graha'] for m in r['members'] if m['rejected']]
    if away:
        lines.append(f"  In the star or sub of a retrograde planet: {names(away)}")
    lines.append(f"Badhaka house {b['badhaka_house']}, maraka houses {houses(b['maraka_houses'])}")
    left,run=d['balance'],d['running']
    lines+=['',f"Dasha balance: {name(left['lord'])} {left['years']} years {left['months']} months {left['days']} days",
            f"Running: {name(run['dasha'])} dasha, {name(run['bhukti'])} bhukti, {name(run['antara'])} antara"]
    lines+=[f"  {name(x['lord']):<9}{day(x['start'])} to {day(x['end'])}" for x in d['dashas']]
    return '\n'.join(lines)
