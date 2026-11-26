"""Contrôles simples de qualité à exécuter avant publication."""
from pathlib import Path
import pandas as pd
import json

ROOT = Path(__file__).resolve().parents[1] / "data"
p = pd.read_csv(ROOT / "provinces.csv")
c = pd.read_csv(ROOT / "communes.csv")
d = pd.read_csv(ROOT / "douars.csv")
e = pd.read_csv(ROOT / "etablissements_osm.csv")
with open(ROOT / "provinces.geojson", encoding="utf-8") as f:
    boundaries = json.load(f)
assert p['province'].is_unique, 'Doublons de provinces'
assert p.shape[0] == 8 and len(boundaries['features']) == 8
assert set(p.province) == {x['properties']['province'] for x in boundaries['features']}
assert d.shape[0] == 3017
assert d['distance_sante_km'].notna().sum() == 2430
assert e.shape[0] == 64
assert (p['population_douars_10km_ou_plus'] <= p['population_douars_distance_connue']).all()
assert (p['couverture_distances_pct'].between(0,100)).all()
assert (c['couverture_douars_pct'].between(0,100)).all()
assert (d['distance_sante_km'].dropna() >= 0).all()
print('Validation OK:', len(p), 'provinces,',len(c),'communes,',len(d),'douars,',len(e),'points OSM')
