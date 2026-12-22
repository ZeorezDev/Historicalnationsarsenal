"""Every Soviet hull of 0.12.0 Phase V."""
import importlib
SOVIET = {}
for _m, _n in (('capital', 'CAPITAL'), ('cruisers', 'CRUISERS'), ('destroyers', 'DESTROYERS'), ('small', 'SMALL'), ('submarines', 'SUBMARINES'), ('civilian', 'CIVILIAN')):
    try: SOVIET |= getattr(importlib.import_module('fleet.soviet_' + _m), 'SOVIET_' + _n)
    except ModuleNotFoundError: pass
