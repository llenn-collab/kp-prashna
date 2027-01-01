"""One chart: the checks of K0.5 in order, then each section of K0.3 whose inputs are pinned. It calculates and judges nothing (ADR-0012)."""
from . import contract, dasha, positions, ruling, significators
from .tables import PORT_GRAHAS

def chart_state(boundary_params,inputs,lineage_profile=contract.LINEAGE_PROFILE):
    contract.check_shape(inputs,lineage_profile)
    state={'chart_id':contract.chart_id(boundary_params,inputs,lineage_profile),
           'lineage_profile':lineage_profile,'boundary_params':boundary_params}
    try:
        contract.check_boundary(boundary_params)
        contract.check_inputs(inputs)
        return {**state,**_sections(boundary_params,inputs)}
    except contract.PlaybookError as e:
        return {**state,'error':{'code':e.code}}

def _sections(boundary_params,inputs):
    ports=inputs['input_ports']
    number=(ports['cast'] or {}).get('horary_number')
    sky_port=ports['astronomical'] or {}
    calendar=ports['calendrical']
    out={}
    cusps,placed=None,{}

    if number is not None:
        row=out['sub_lord_tables']=positions.numbered_row(number)

    if calendar:
        aya=positions.ayanamsa(calendar['civil_date']['year'])
        core=out['rasi_bhava_core']={'ayanamsa_arcsec':aya}
        if number is not None:
            core['ascendant']=positions.ascendant(number,aya)
            if 'cusps_tropical_arcsec' in sky_port:
                cusps=core['cusps']=positions.cusps(core['ascendant'],sky_port['cusps_tropical_arcsec'],aya)
        if sky_port.get('grahas'):
            placed=core['grahas']=positions.grahas(sky_port['grahas'],aya,cusps)
    sky=positions.Sky(placed)
    moon=placed.get('moon')
    full_sky=all(g in placed for g in PORT_GRAHAS)

    if calendar and (moon or 'stated_balance' in inputs):
        balance=inputs.get('stated_balance') or dasha.balance_from_moon(moon)               # D1.1
        day=dasha.serial(calendar['civil_date'])
        out['vimshottari_dasha']=dasha.section(balance,dasha.periods(balance,day),day)

    rulers=None
    if calendar and moon and 'actual_ascendant_tropical_arcsec' in sky_port:
        rulers=out['ruling_planets']=ruling.roles(calendar,moon,sky_port['actual_ascendant_tropical_arcsec'],aya)
        if full_sky:
            rulers.update(ruling.members(rulers['roles'],sky,boundary_params['ruling_planet_roles']))

    if cusps and full_sky:
        found=significators.Significators(sky,cusps)
        out['significators']=found.section()
        if 'judgment_houses' in inputs:
            out['significators']['judgment']=found.judgment(inputs['judgment_houses'],(rulers or {}).get('fruitful'))

    if number is not None:
        out['badhaka_maraka']=significators.badhaka_maraka(row['sign'])
    return out
