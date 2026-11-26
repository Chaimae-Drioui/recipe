"""Santé & Territoires — TTA | Démonstrateur Datathon 2026.

Version adaptée à un dépôt GitHub où tous les fichiers peuvent être à la racine.
Les cartes publiées sont des images fixes; tableaux, filtres et graphiques sont dynamiques.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Santé & Territoires | TTA", page_icon="🩺", layout="wide")
ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" if (ROOT / "data" / "provinces.csv").exists() else ROOT
ASSETS = ROOT / "assets" if (ROOT / "assets").exists() else ROOT
TEAL = "#087F78"

@st.cache_data(show_spinner=False)
def load_data():
    files = {name: pd.read_csv(DATA / f"{name}.csv") for name in
             ("provinces", "communes", "douars", "etablissements_osm", "sensibilite")}
    return files

try:
    files = load_data()
except (FileNotFoundError, pd.errors.ParserError) as exc:
    st.error("Un fichier de données est introuvable ou illisible. Vérifiez la présence des CSV dans `data/` ou à la racine du dépôt.")
    st.exception(exc)
    st.stop()

p = files["provinces"]
c = files["communes"]
d = files["douars"]
e = files["etablissements_osm"]
s = files["sensibilite"]

def number(value, decimals=0):
    if pd.isna(value):
        return "ND"
    return f"{value:,.{decimals}f}".replace(",", " ").replace(".", ",")

def csv_download(frame, filename, label):
    st.download_button(label, frame.to_csv(index=False).encode("utf-8-sig"),
                       file_name=filename, mime="text/csv", key=filename)

def show_map_image(filename, caption):
    path = ASSETS / filename
    if path.exists():
        st.image(str(path), caption=caption, use_container_width=True)
    else:
        st.warning(f"Image absente du dépôt : `{filename}` (à placer dans `assets/` ou à la racine).")

def chart_bar(data, x, y="province", xlabel="", height=450, selection=None):
    chart_data = data.sort_values(x, ascending=True).copy()
    fig = px.bar(chart_data, x=x, y=y, orientation="h", color_discrete_sequence=[TEAL],
                 labels={x: xlabel, y: ""}, hover_name=y)
    if selection and selection != "Toute la région":
        fig.update_traces(marker_color=["#D99E42" if name == selection else TEAL for name in chart_data[y]])
    fig.update_layout(height=height, margin=dict(l=0, r=15, t=15, b=0),
                      showlegend=False, yaxis=dict(automargin=True))
    return fig

st.title("Santé & Territoires — Tanger-Tétouan-Al Hoceïma")
st.caption("Diagnostic exploratoire : ressources sanitaires, accessibilité géographique et populations des douars ruraux — HCP/RGPH 2024 et données OpenStreetMap")

with st.sidebar:
    st.header("Explorer les résultats")
    province = st.selectbox("Province / préfecture", ["Toute la région"] + sorted(p["province"].dropna().unique()))
    seuil = st.select_slider("Distance moyenne de référence (km)", options=[5, 10, 15, 20], value=10)
    st.info("Ce seuil est descriptif, **pas une norme OMS**. Il porte sur la distance moyenne des logements d'un douar, et non sur la distance individuelle de chaque habitant.")
    st.caption("Les cartes PNG sont fixes, à l'échelle régionale. Les graphiques et tableaux respectent les filtres affichés, sauf indication contraire.")

P = p if province == "Toute la région" else p[p.province == province]
D = d if province == "Toute la région" else d[d.province == province]
E = e if province == "Toute la région" else e[e.province == province]
D_known = D[D.distance_sante_km.notna()].copy()
D_far = D_known[D_known.distance_sante_km >= seuil].copy()

st.caption(f"**Sélection :** {province} · **Seuil exploré :** {seuil} km")
tabs = st.tabs(["1 · Ressources sanitaires", "2 · Accessibilité et OSM", "3 · Populations prioritaires", "Méthode et données"])

with tabs[0]:
    st.subheader("Où se situent les disparités de ressources sanitaires ?")
    if len(P) == 1:
        r = P.iloc[0]
        for target, col, title in zip(st.columns(4),
                                      ["medecins_10000", "infirmiers_10000", "lits_10000", "essp_10000"],
                                      ["Médecins / 10 000", "Infirmiers publics / 10 000", "Lits / 10 000", "ESSP / 10 000"]):
            target.metric(title, number(r[col], 2))
    else:
        a, b, cmet = st.columns(3)
        a.metric("Provinces / préfectures", len(p))
        b.metric("Densité médicale régionale (2024)", "7,60 / 10 000")
        cmet.metric("Année de référence", "2024")

    measure_map = {
        "Médecins publics + privés / 10 000": ("medecins_10000", "carte01_densite_medicale.png"),
        "Infirmiers publics / 10 000": ("infirmiers_10000", None),
        "Lits hospitaliers publics + privés / 10 000": ("lits_10000", None),
        "Établissements de soins de santé primaires / 10 000": ("essp_10000", None),
    }
    measure = st.selectbox("Comparer les provinces selon l'indicateur", list(measure_map))
    col, image = measure_map[measure]
    left, right = st.columns([1.1, 1])
    with left:
        if image:
            show_map_image(image, "Carte fixe de référence, année 2024 — huit provinces/préfectures.")
        else:
            st.info("Pour cet indicateur, le graphique interactif et le tableau ci-dessous constituent la visualisation disponible. La carte régionale validée concerne la densité médicale.")
            show_map_image("carte01_densite_medicale.png", "Carte de référence : médecins (public + privé), 2024 — indicateur différent de la sélection.")
    with right:
        st.plotly_chart(chart_bar(p, col, xlabel=measure, selection=province), use_container_width=True)
    table = P[["province", "medecins_10000", "infirmiers_10000", "lits_10000", "essp_10000"]].rename(columns={
        "province": "Province", "medecins_10000": "Médecins / 10 000", "infirmiers_10000": "Infirmiers publics / 10 000",
        "lits_10000": "Lits / 10 000", "essp_10000": "ESSP / 10 000"})
    st.dataframe(table, hide_index=True, use_container_width=True)
    csv_download(table, "ressources_sanitaires_2024.csv", "Télécharger les indicateurs")
    st.caption("Densités dérivées de ratios « habitants par unité » ; les valeurs manquantes ne sont pas des valeurs nulles.")

with tabs[1]:
    st.subheader("Quelles contraintes d'accessibilité géographique observe-t-on ?")
    metrics = st.columns(4)
    metrics[0].metric("Douars du périmètre", number(len(D)))
    metrics[1].metric("Douars avec distance renseignée", number(len(D_known)))
    metrics[2].metric(f"Douars avec distance moyenne ≥ {seuil} km", number(len(D_far)))
    metrics[3].metric("Objets OSM géolocalisés", number(len(E)))

    left, right = st.columns([1.1, 1])
    with left:
        show_map_image("carte02_distance_soins.png", "Distance moyenne pondérée par les ménages (douars renseignés, RGPH 2024) — carte fixe indépendante du seuil sélectionné.")
    with right:
        scatter = px.scatter(p, x="densite_voies_motorisables_osm_km_par_100km2",
                             y="moy_dist_sante_ponderee_menages_km", size="population_douars_distance_connue",
                             hover_name="province", text="province", color_discrete_sequence=[TEAL],
                             labels={"densite_voies_motorisables_osm_km_par_100km2": "Voies OSM (km / 100 km²)",
                                     "moy_dist_sante_ponderee_menages_km": "Distance moyenne aux soins (km)"})
        scatter.update_traces(textposition="top center", textfont_size=10)
        scatter.update_layout(height=450, margin=dict(l=0, r=0, t=20, b=0))
        st.plotly_chart(scatter, use_container_width=True)
    st.warning("Les 64 objets OSM ne constituent pas un inventaire officiel exhaustif. La densité du réseau routier cartographié ne mesure pas les temps de trajet.")
    st.write("**Établissements sanitaires recensés dans l'extraction OSM**")
    st.dataframe(E[["name", "province", "latitude", "longitude"]].rename(columns={
        "name": "Établissement", "province": "Province", "latitude": "Latitude", "longitude": "Longitude"}),
        hide_index=True, use_container_width=True)
    road_columns = ["province", "moy_dist_sante_ponderee_menages_km",
                    "densite_voies_motorisables_osm_km_par_100km2", "points_etablissements_osm", "couverture_distances_pct"]
    st.dataframe(P[road_columns], hide_index=True, use_container_width=True)
    csv_download(P[road_columns], "accessibilite_hcp_osm.csv", "Télécharger les indicateurs spatiaux")

with tabs[2]:
    st.subheader("Quelles populations résident dans les douars relativement éloignés ?")
    values = st.columns(4)
    values[0].metric("Habitants des douars concernés", number(D_far.population.sum()))
    values[1].metric("60 ans et plus (est.)", number(D_far.n_60plus_est.sum()))
    values[2].metric("Moins de 15 ans (est.)", number(D_far.n_moins15_est.sum()))
    share = (100 * D_far.population.sum() / D_known.population.sum()) if D_known.population.sum() else float("nan")
    values[3].metric("Part de population renseignée", number(share, 1) + " %")
    st.caption("Effectifs des habitants de douars où la distance *moyenne* aux soins atteint le seuil — ils ne parcourent pas nécessairement tous cette distance. Groupes d'âge estimés à partir des proportions HCP.")

    base = d[d.distance_sante_km.notna()].copy()  # toutes les provinces, pour comparaison régionale
    base["pop_eloignee"] = base.population.where(base.distance_sante_km >= seuil, 0)
    grouped = base.groupby("province", as_index=False).agg(
        population_renseignee=("population", "sum"), population_eloignee=("pop_eloignee", "sum"))
    grouped["part_pop_eloignee_pct"] = (100 * grouped.population_eloignee / grouped.population_renseignee).round(1)
    grouped = p[["province"]].merge(grouped, how="left", on="province")
    left, right = st.columns([1.1, 1])
    with left:
        if seuil == 10:
            show_map_image("carte03_part_population_eloignee.png", "Carte régionale de référence : part de la population dans les douars avec distance moyenne ≥ 10 km (2024).")
        else:
            st.info(f"La carte PNG disponible représente uniquement le seuil de 10 km. Pour {seuil} km, les données sont recalculées dans les graphiques et tableaux. Aucune carte fixe non conforme n'est affichée.")
            st.plotly_chart(chart_bar(grouped, "part_pop_eloignee_pct", xlabel=f"Part de population (%) ≥ {seuil} km", selection=province), use_container_width=True)
    with right:
        st.plotly_chart(chart_bar(grouped, "population_eloignee", xlabel=f"Habitants des douars ≥ {seuil} km", selection=province), use_container_width=True)
    st.write("**Comparaison provinciale — données recalculées selon le seuil**")
    shown = grouped if province == "Toute la région" else grouped[grouped.province == province]
    st.dataframe(shown.rename(columns={"province": "Province", "population_renseignee": "Population des douars renseignés",
                                        "population_eloignee": "Population des douars concernés", "part_pop_eloignee_pct": "Part (%)"}),
                 use_container_width=True, hide_index=True)
    st.write("**Communes rurales : populations concernées**")
    grouped_all = D_known.groupby(["province", "commune_ar"], as_index=False).agg(population_renseignee=("population", "sum"))
    grouped_far = D_far.groupby(["province", "commune_ar"], as_index=False).agg(
        population_eloignee=("population", "sum"), ainees_est=("n_60plus_est", "sum"), enfants_est=("n_moins15_est", "sum"))
    cm = grouped_all.merge(grouped_far, on=["province", "commune_ar"], how="left")
    for col in ("population_eloignee", "ainees_est", "enfants_est"):
        cm[col] = cm[col].fillna(0)
    cm["part_eloignee_pct"] = (100 * cm.population_eloignee / cm.population_renseignee).round(1)
    st.dataframe(cm.sort_values("population_eloignee", ascending=False), use_container_width=True, hide_index=True)
    csv_download(cm, "communes_populations_eloignees.csv", "Télécharger le tableau communal")
    st.info("La priorisation demeure exploratoire : l'offre sanitaire est mesurée au niveau provincial, tandis que l'éloignement concerne les douars ruraux renseignés.")

with tabs[3]:
    st.subheader("Méthode, sources et limites")
    st.markdown("""
**Axe 1 — Disponibilité des ressources.** Indicateurs provinciaux compilés (2024), transformés en densités pour 10 000 habitants. Les secteurs public et privé sont réunis seulement pour les indicateurs qui le prévoient.

**Axe 2 — Accessibilité.** Distance moyenne des logements d'un douar au centre de santé ou à l'hôpital le plus proche (RGPH 2024). Les moyennes provinciales sont pondérées par les ménages des douars renseignés. OSM renseigne la localisation de certains établissements et la géométrie du réseau routier, mais aucun itinéraire depuis les douars n'a été calculé.

**Axe 3 — Populations.** Population résidente des douars ruraux, avec estimation des groupes moins de 15 ans et 60 ans et plus à partir des proportions diffusées par le HCP. Les seuils 5/10/15/20 km sont exploratoires, et ne constituent pas des normes de l'OMS.

**Périmètre et valeurs manquantes.** 3 017 douars ruraux, dont 587 sans distance numérique. Les pourcentages de population dans les douars concernés utilisent uniquement les douars avec distance connue au dénominateur. Les chiffres n'incluent donc pas l'ensemble des habitants de la région.

**Cartes.** Les cartes présentées sont des images statiques produites avec Python/GeoPandas/Matplotlib. Elles conservent leurs valeurs de référence (notamment le seuil 10 km pour l'axe 3). Les graphiques et tableaux recalculés constituent la partie interactive.

**Précautions.** Les 64 points sanitaires OSM sont incomplets et ne mesurent pas l'inventaire réel des structures. Les résultats identifient des disparités et des pistes de priorisation, sans démontrer une relation causale ni prescrire des implantations d'équipements.
""")
    st.write("**Complétude des distances HCP par province**")
    st.dataframe(p[["province", "douars_hcp", "douars_distance_connue", "couverture_distances_pct"]],
                 hide_index=True, use_container_width=True)
    csv_download(p, "donnees_provinces.csv", "Télécharger les données provinciales")
    csv_download(d, "donnees_douars.csv", "Télécharger les données par douar")
    csv_download(e, "donnees_osm.csv", "Télécharger les établissements OSM")

st.divider()
st.caption("Datathon Data-Territoires 2026 · Démonstrateur de diagnostic exploratoire. Les résultats nécessitent validation institutionnelle avant une décision opérationnelle.")
