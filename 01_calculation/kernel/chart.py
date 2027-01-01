"""One chart: the checks of K0.5 in order, then each section of K0.3 whose inputs are pinned."""
from types import SimpleNamespace

from . import contract, dasha, positions, questions, ruling, significators, timing
from .tables import PORT_GRAHAS

def derive(boundary_params,inputs,lineage_profile=contract.LINEAGE_PROFILE):
    """ChartState, with the working objects that the trace is written from."""
    contract.check_shape(inputs,lineage_profile)
    state={'chart_id':contract.chart_id(boundary_params,inputs,lineage_profile),
           'lineage_profile':lineage_profile,'boundary_params':boundary_params}
    try:
        contract.check_boundary(boundary_params)
        contract.check_inputs(inputs)
        sections,work=_sections(boundary_params,inputs)
    except contract.PlaybookError as e:
        return {**state,'error':{'code':e.code}},None
    return {**state,**sections},work

def chart_state(boundary_params,inputs,lineage_profile=contract.LINEAGE_PROFILE):
    return derive(boundary_params,inputs,lineage_profile)[0]

def _sections(boundary_params,inputs):
    ports=inputs['input_ports']
    number=(ports['cast'] or {}).get('horary_number')
    sky_port=ports['astronomical'] or {}
    calendar=ports['calendrical']
    ask=inputs.get('question')
    base=contract.base_house(inputs)
    out={}
    work=SimpleNamespace(base=base,aya=None,cusps=None,placed={},dashas=None,day=None,found=None,question=None)

    if number is not None:
        out['sub_lord_tables']=positions.numbered_row(number)

    if calendar:
        aya=work.aya=positions.ayanamsa(calendar['civil_date']['year'])
        core=out['rasi_bhava_core']={'ayanamsa_arcsec':aya}
        if number is not None:
            core['ascendant']=positions.ascendant(number,aya)
            if 'cusps_tropical_arcsec' in sky_port:
                work.cusps=core['cusps']=positions.cusps(core['ascendant'],sky_port['cusps_tropical_arcsec'],aya)
        if sky_port.get('grahas'):
            work.placed=core['grahas']=positions.grahas(sky_port['grahas'],aya,work.cusps)
    sky=positions.Sky(work.placed)
    moon=work.placed.get('moon')
    full_sky=all(g in work.placed for g in PORT_GRAHAS)

    if calendar and (moon or 'stated_balance' in inputs):
        balance=inputs.get('stated_balance') or dasha.balance_from_moon(moon)               # D1.1
        work.day=dasha.serial(calendar['civil_date'])
        work.dashas=dasha.periods(balance,work.day)
        out['vimshottari_dasha']=dasha.section(balance,work.dashas,work.day)

    rulers=None
    if calendar and moon and 'actual_ascendant_tropical_arcsec' in sky_port:
        rulers=out['ruling_planets']=ruling.roles(calendar,moon,sky_port['actual_ascendant_tropical_arcsec'],work.aya)
        if full_sky:
            rulers.update(ruling.members(rulers['roles'],sky,boundary_params['ruling_planet_roles']))

    if work.cusps and full_sky:
        found=work.found=significators.Significators(sky,work.cusps)
        out['significators']=found.section()
        if 'judgment_houses' in inputs:
            out['significators']['judgment']=found.judgment(inputs['judgment_houses'],(rulers or {}).get('fruitful'))

    if number is not None and (base==1 or work.cusps):                                      # L1.1
        sign=work.cusps[base-1]['sign'] if work.cusps else out['sub_lord_tables']['sign']
        out['badhaka_maraka']=significators.badhaka_maraka(base,sign,work.found)

    if work.found and ask:
        question=work.question=questions.Question(ask['topic'],base,work.found,work.dashas,ask.get('event_date'))
        out['topic_judgment']=question.section()
        when=timing.section(question,rulers,work.dashas,work.day,ask.get('horizon'),sky_port.get('transits'))
        if when is not None:
            out['event_timing']=when
    return out,work
