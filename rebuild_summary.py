"""Recalculer un tableau descriptif depuis la base douars préparée (sans modifier les données fournies)."""
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT/'data/douars.csv')
sub = d[d.distance_sante_km.notna()].copy()
sub['loin_10km'] = sub.distance_sante_km >= 10
sub['pop_loin'] = sub.population.where(sub.loin_10km, 0)
sub['pers_agees_loin'] = sub.n_60plus_est.where(sub.loin_10km, 0)
sub['enfants_loin'] = sub.n_moins15_est.where(sub.loin_10km, 0)
result = sub.groupby('province',as_index=False).agg(
  douars_renseignes=('code_douar','count'),
  douars_distance_10km=('loin_10km','sum'),
  population_douars_renseignes=('population','sum'),
  population_douars_10km=('pop_loin','sum'),
  personnes_60plus_est_10km=('pers_agees_loin','sum'),
  enfants_moins15_est_10km=('enfants_loin','sum')
)
result['part_population_10km_pct'] = 100*result.population_douars_10km/result.population_douars_renseignes
outfile = ROOT/'data/verification_10km.csv'
result.to_csv(outfile,index=False,encoding='utf-8-sig')
print('Table de contrôle créée :',outfile)
