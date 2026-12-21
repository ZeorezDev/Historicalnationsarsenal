"""TIZ-AM-600 with sidecar: data in fleet_su.py, positions from vehicles/specs_su/su_tiz_am600_sidecar.json."""
from fleet_su import make

VEHICLE, ENGINES, WHEELS = make("su_tiz_am600_sidecar")
