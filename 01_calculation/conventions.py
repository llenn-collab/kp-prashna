"""What the port can still be told, and the old options that the playbook has no witness for."""
TIME_SCALE_MODELS=('legacy-ut','utc-tt')        # civil UTC taken as UT, or converted to TT and UT1
OBLIQUITY_MODELS=('true','mean')                # for the twelve numbered cusps

# Old command options: (the value that agrees with the playbook, the boundary parameter any other value is reported under).
# A chart asked for with another value is answered with UNSUPPORTED_BOUNDARY_PARAM (K0.4), never with another model.
RETIRED={
    'ayanamsa':('kp_reader1_year_table','ayanamsa_model'),
    'ayanamsa_deg':(None,'ayanamsa_deg'),
    'node':('mean','node_model'),
    'cusp_latitude':('geographic','house_system'),
    'house_frame':('native','house_frame'),
    'dasha_year_days':(None,'dasha_year_basis'),
}

def boundary_overrides(options):
    """Boundary parameters that stand for the old options given. Empty when every one agrees with the playbook."""
    found={}
    for name,(agrees,key) in RETIRED.items():
        value=options.get(name)
        if value is None or value==agrees:
            continue
        found[key]={'cusp_latitude':f'placidus_{value}','dasha_year_days':f'{value}_days'}.get(name,str(value))
    return found
