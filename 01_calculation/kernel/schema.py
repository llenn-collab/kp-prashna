"""The part of JSON Schema 2020-12 that the playbook's three schemas use. Standard library only; an unknown keyword is an error."""
from functools import lru_cache
import json
import re

_NOTES={'$schema','$id','$defs','title','description','then','else'}
_TYPES={
    'object':lambda v:isinstance(v,dict),
    'array':lambda v:isinstance(v,list),
    'string':lambda v:isinstance(v,str),
    'integer':lambda v:isinstance(v,int) and not isinstance(v,bool),
    'boolean':lambda v:isinstance(v,bool),
    'null':lambda v:v is None,
}

@lru_cache(maxsize=None)
def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def _same(a,b):
    return type(a) is type(b) and a==b

def _passes(schema,root,made):
    """A yes-or-no test for the schema. Charts are large, and nearly all of them pass, so errors() tries this first."""
    if id(schema) in made:
        return made[id(schema)]
    made[id(schema)]=lambda v: test(v)                      # for a schema that refers to itself
    tests=[]
    sub=lambda rule: _passes(rule,root,made)
    members=_members(schema,sub)
    for key,rule in schema.items():
        if key=='$ref':
            target=root
            for part in rule.removeprefix('#/').split('/'):
                target=target[part]
            tests.append(sub(target))
        elif key=='enum' and all(isinstance(r,str) for r in rule):
            tests.append(lambda v,allowed=frozenset(rule): isinstance(v,str) and v in allowed)
        elif key=='anyOf':
            tests.append(lambda v,some=[sub(r) for r in rule]: any(t(v) for t in some))
        elif key=='items':
            tests.append(lambda v,each=sub(rule): not isinstance(v,list) or all(map(each,v)))
        elif key=='required':
            tests.append(lambda v,names=frozenset(rule): not isinstance(v,dict) or names<=v.keys())
        elif key=='type' and isinstance(rule,str):
            tests.append(_TYPES[rule])
        elif key in ('properties','additionalProperties'):
            if key=='properties' or 'properties' not in schema:
                closed=schema.get('additionalProperties') is False
                def check(v,members=members,closed=closed):
                    if not isinstance(v,dict): return True
                    for k,x in v.items():
                        t=members.get(k)
                        if t is None:
                            if closed: return False
                        elif not t(x): return False
                    return True
                tests.append(check)
        elif key not in _NOTES:
            one={key:rule}
            if key=='if':
                one.update({k:schema[k] for k in ('then','else') if k in schema})
            tests.append(lambda v,one=one: not _errors(v,one,root,'$'))
    def test(v):
        for t in tests:
            if not t(v): return False
        return True
    made[id(schema)]=test
    return test

def _members(schema,sub):
    return {k:sub(r) for k,r in schema.get('properties',{}).items()}

_TESTS={}

def errors(value,schema):
    """Every way the value breaks the schema, as readable lines. None when it fits."""
    if id(schema) not in _TESTS:
        _TESTS[id(schema)]=(schema,_passes(schema,schema,{}))
    return [] if _TESTS[id(schema)][1](value) else _errors(value,schema,schema,'$') or ['$: does not fit']

def _errors(value,schema,root,at):
    found=[]
    say=lambda text: found.append(f'{at}: {text}')
    for key,rule in schema.items():
        if key in _NOTES:
            continue
        if key=='$ref':
            target=root
            for part in rule.removeprefix('#/').split('/'):
                target=target[part]
            found+=_errors(value,target,root,at)
        elif key=='type':
            names=rule if isinstance(rule,list) else [rule]
            if not any(_TYPES[n](value) for n in names):
                say(f'not of type {"/".join(names)}')
        elif key=='const':
            if not _same(value,rule): say(f'must be {rule!r}')
        elif key=='enum':
            if not any(_same(value,r) for r in rule): say(f'{value!r} is not allowed')
        elif key=='anyOf':
            if all(_errors(value,r,root,at) for r in rule): say('fits none of the alternatives')
        elif key=='not':
            if not _errors(value,rule,root,at): say('has a part that is not allowed here')
        elif key=='if':
            branch=schema.get('then' if not _errors(value,rule,root,at) else 'else')
            if branch is not None: found+=_errors(value,branch,root,at)
        elif key=='minimum':
            if _TYPES['integer'](value) and value<rule: say(f'below {rule}')
        elif key=='maximum':
            if _TYPES['integer'](value) and value>rule: say(f'above {rule}')
        elif key=='pattern':
            if isinstance(value,str) and not re.search(rule,value): say(f'does not match {rule}')
        elif key=='required':
            if isinstance(value,dict): found+=[f'{at}: {k} is missing' for k in rule if k not in value]
        elif key=='minProperties':
            if isinstance(value,dict) and len(value)<rule: say('has too few members')
        elif key=='properties':
            if isinstance(value,dict):
                for k,r in rule.items():
                    if k in value: found+=_errors(value[k],r,root,f'{at}.{k}')
        elif key=='additionalProperties':
            if rule is not False: raise NotImplementedError('additionalProperties other than false')
            if isinstance(value,dict): found+=[f'{at}: {k} is not allowed' for k in value if k not in schema.get('properties',{})]
        elif key=='items':
            if isinstance(value,list):
                for i,v in enumerate(value): found+=_errors(v,rule,root,f'{at}[{i}]')
        elif key=='minItems':
            if isinstance(value,list) and len(value)<rule: say('has too few entries')
        elif key=='maxItems':
            if isinstance(value,list) and len(value)>rule: say('has too many entries')
        elif key=='uniqueItems':
            if isinstance(value,list) and rule:
                texts=[json.dumps(v,sort_keys=True) for v in value]
                if len(set(texts))!=len(texts): say('repeats an entry')
        else:
            raise NotImplementedError(f'JSON Schema keyword {key}')
    return found
