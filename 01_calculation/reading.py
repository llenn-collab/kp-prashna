"""A finished chart as plain text. It only words what ChartState holds; it decides nothing."""
from kernel.tables import TOPICS

OUTCOMES={
    'PROMISED':'yes',
    'DENIED':'no',
    'CONFLICT':'conflict: the sub lord speaks for both sides, and the book gives no rule for choosing',
    'UNDECIDED':'undecided: the rule is met on neither side',
    'NOT_JUDGED':'not judged: the book gives no yes-or-no rule for this question',
}
MOTION={'clear':'not retrograde','delayed':'retrograde sub lord, so later','denied':'retrograde, which denies','not_tested':'motion not read for this question'}
SHOWN=12

def names(grahas):
    return ', '.join(g.capitalize() for g in grahas) or 'none'

def houses(numbers):
    return ', '.join(map(str,numbers)) or 'none'

def day(d):
    return f"{d['day']}-{d['month']}-{d['year']}"

def degrees(x):
    x%=108000
    return f'{x//3600}°{x%3600//60:02d}\'{x%60:02d}"'

def shortened(lines,total):
    return lines+([f'  … and {total-SHOWN} more in the full record'] if total>SHOWN else [])

def reading(calculation):
    s,p=calculation.chart_state,calculation.provenance
    row=s['sub_lord_tables']
    lines=[f"Number {row['number']}: {row['sign'].capitalize()}, star of {row['star_lord'].capitalize()}, sub of {row['sub_lord'].capitalize()}",
           f"Judged {p['judgment_local']} at {p['latitude']}, {p['longitude']}"]
    q=s['topic_judgment']
    topic=TOPICS[q['topic']]
    if topic['sensitive']:
        lines.append(f"This touches on {topic['sensitive'].replace('_',' ')}. It is a rule in a book, not evidence and not advice.")
    lines+=['',f"Question: {topic['question']} ({q['topic']}, Reader VI {topic['locus']}; houses counted from {q['base_house']})",
            f"Answer by the book's rule: {OUTCOMES[q['outcome']]}"+(', with delay' if q['delayed'] else '')]
    if q['labels']:
        lines.append('Also says: '+', '.join(l.replace('_',' ').lower() for l in q['labels']))
    for d,rule in zip(q['deciders'],topic['deciders']):
        lines.append(f"  Cusp {d['house']}: sub lord {d['sub_lord'].capitalize()} in the star of {d['star_lord'].capitalize()}"
                     +(', judged by the star lord' if rule['level']=='star' else '')+f"; {MOTION[d['motion']]}; "
                     f"for it {houses(d['favourable_houses'])}; against it {houses(d['adverse_houses'])}"
                     +('' if d['conditions_met'] else '; the other conditions are not met')+f"; {OUTCOMES[d['outcome']].split(':')[0]}")
    if 'lords_at_date' in q:
        lines.append(f"  Lords on that day: {names(q['lords_at_date'])}; not signifying the houses: {names(q['lords_not_signifying'])}")
    r=s['ruling_planets']
    lines+=['',f"Ruling planets: {names(r['fruitful'])}"+(f"; strongest {r['strongest'].capitalize()}" if r['strongest'] else '')]
    rejected=[m['graha'] for m in r['members'] if m['rejected']]
    if rejected:
        lines.append(f"  Rejected: {names(rejected)}")
    b=s['badhaka_maraka']
    lines.append(f"Badhaka house {b['badhaka_house']}, maraka houses {houses(b['maraka_houses'])}")
    run=s['vimshottari_dasha']['running']
    lines.append(f"Running now: {names(run.values())}")
    e=s.get('event_timing')
    lines.append('')
    if not e:
        lines.append('Dates: the book names no houses for the date of this question.')
        return '\n'.join(lines)
    how={'common':'significators that are also ruling planets','significators':'significators; none of them is a ruling planet',
         'ruling_planets':'the ruling planets alone'}[e['basis']]
    lines.append(f"Planets for the date: {names(e['selected'])} ({how}); pace {e['pace']}")
    if e['wait_for_direct']:
        lines.append(f"  Retrograde, so wait until they turn direct: {names(e['wait_for_direct'])}")
    if 'joint_periods' in e:
        found=e['joint_periods']
        lines.append(f"Periods ruled by them, earliest first ({len(found)}). A shortlist: the book gives no rule for picking one.")
        lines+=shortened([f"  {names([x['dasha'],x['bhukti'],x['antara']])}: {day(x['start'])} to {day(x['end'])}" for x in found[:SHOWN]],len(found))
    if 'date_windows' in e:
        found=e['date_windows']
        body={'jupiter':'Jupiter','ascendant':'the ascendant','moon':'the Moon','sun':'the Sun'}[e['transit_body']]
        lines.append(f"When {body} also crosses an arc ruled by them, inside the time you named: {len(found) or 'never'}")
        if e['transit_body']=='ascendant':
            clock=p.get('transits',[])
            lines+=shortened([f"  {t['enters'][11:16]} to {t['leaves'][11:16]} (row {t['number']})" for t in clock[:SHOWN]],len(clock))
        else:
            lines+=shortened([f"  {day(w['start'])} to {day(w['end'])} (row {w['number']})" for w in found[:SHOWN]],len(found))
    lines.append('Period dates use the book\'s 30-day months, so they can differ from the wall calendar by a few days.')
    return '\n'.join(lines)
