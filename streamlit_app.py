"""Santé & Territoires — Diagnostic exploratoire TTA (RGPH 2024 + OSM)."""
from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).parent
DATA = ROOT / "data" if (ROOT / "data" / "provinces.csv").exists() else ROOT
COLOR = "#087F78"

st.set_page_config(page_title="Santé & Territoires | TTA", page_icon="🩺", layout="wide")

@st.cache_data(show_spinner=False)
def load_data():
    p = pd.read_csv(DATA / "provinces.csv")
    c = pd.read_csv(DATA / "communes.csv")
    d = pd.read_csv(DATA / "douars.csv")
    e = pd.read_csv(DATA / "etablissements_osm.csv")
    s = pd.read_csv(DATA / "sensibilite.csv")
    with open(DATA / "provinces.geojson", encoding="utf-8") as f:
        geo = json.load(f)
    return p,c,d,e,s,geo

p,c,d,e,s,geo = load_data()

st.title("Santé & Territoires — Tanger-Tétouan-Al Hoceïma")
st.caption("Analyse exploratoire • Disponibilité sanitaire provinciale, distances aux soins dans les douars ruraux (RGPH 2024) et données cartographiques OSM")

with st.sidebar:
    st.header("Explorer les résultats")
    selected = st.selectbox("Province / préfecture", ["Toute la région"] + sorted(p.province.tolist()))
    st.caption("Le filtre territorial affecte les tableaux et indicateurs. Les cartes peuvent également afficher toute la région à des fins de comparaison.")
    seuil = st.select_slider("Distance moyenne de référence (km)", options=[5,10,15,20], value=10)
    st.info("Le seuil est descriptif, pas une norme OMS. La variable HCP est une distance **moyenne par douar** ; elle ne mesure pas le trajet de chaque habitant.")
    st.divider()
    st.caption("Sources : HCP/RGPH 2024, indicateurs sanitaires compilés, OpenStreetMap. Voir « Méthode ».")

P = p if selected == "Toute la région" else p[p.province == selected]
C = c if selected == "Toute la région" else c[c.province == selected]
D = d if selected == "Toute la région" else d[d.province == selected]
E = e if selected == "Toute la région" else e[e.province == selected]
D_known = D[D.distance_sante_km.notna()].copy()
D_far = D_known[D_known.distance_sante_km >= seuil]


def num(v, n=0):
    if pd.isna(v): return "ND"
    return f"{v:,.{n}f}".replace(","," ").replace(".",",")


def province_map(column, label, px_scale="Teal", include_points=False):
    fig = px.choropleth(
        p, geojson=geo, locations="province", featureidkey="properties.province",
        color=column, hover_name="province", color_continuous_scale=px_scale,
        labels={column:label}, custom_data=["couverture_distances_pct"])
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(margin=dict(l=0,r=0,t=10,b=0),height=470,
                      coloraxis_colorbar=dict(title=label, thickness=14))
    if include_points:
        f = E.copy() if selected != 'Toute la région' else e.copy()
        if len(f):
            fig.add_trace(go.Scattergeo(
                lon=f.longitude,lat=f.latitude,mode="markers",
                marker=dict(size=7,color="#DD7342",line=dict(width=0.5,color="white")),
                text=f.name.fillna("Établissement sans nom"),name="OSM (indicatif)",
                hovertemplate="%{text}<extra>Point OSM, non exhaustif</extra>"))
    return fig


def st_dl(df, name, label):
    st.download_button(label, df.to_csv(index=False).encode("utf-8-sig"),name,mime="text/csv")

st.caption(f"**Territoire :** {selected}  ·  **Seuil exploré :** {seuil} km")
tabs = st.tabs(["1 · Ressources sanitaires", "2 · Accessibilité & OSM", "3 · Populations prioritaires", "Méthode & données"])

with tabs[0]:
    st.subheader("Où se situent les disparités de ressources sanitaires ?")
    if len(P)==1:
        a = P.iloc[0]
        cols = st.columns(4)
        for col, lab, key in zip(cols,["Médecins/10 000","Infirmiers publics/10 000","Lits/10 000","ESSP/10 000"],
                                ["medecins_10000","infirmiers_10000","lits_10000","essp_10000"]):
            col.metric(lab,num(a[key],2))
    else:
        cols = st.columns(3)
        cols[0].metric("Provinces / préfectures",len(p))
        cols[1].metric("Densité médicale régionale", "7,60 / 10 000")
        cols[2].metric("Période descriptive", "2024")
    metric = st.selectbox("Indicateur cartographié", {
        "Médecins (public + privé) / 10 000":"medecins_10000",
        "Infirmiers publics / 10 000":"infirmiers_10000",
        "Lits hospitaliers (public + privé) / 10 000":"lits_10000",
        "ESSP / 10 000":"essp_10000",
    }.keys())
    mapping = {"Médecins (public + privé) / 10 000":"medecins_10000", "Infirmiers publics / 10 000":"infirmiers_10000", "Lits hospitaliers (public + privé) / 10 000":"lits_10000", "ESSP / 10 000":"essp_10000"}
    mcol = mapping[metric]
    left,right = st.columns([1.2,1])
    with left:
        st.plotly_chart(province_map(mcol,metric),use_container_width=True)
    with right:
        dsort = p.sort_values(mcol,ascending=True)
        chart=px.bar(dsort,x=mcol,y="province",orientation="h",labels={mcol:metric,"province":""},color_discrete_sequence=[COLOR])
        chart.update_layout(height=455,margin=dict(t=20,l=0,b=0,r=0))
        st.plotly_chart(chart,use_container_width=True)
    display = P[["province","medecins_10000","infirmiers_10000","lits_10000","essp_10000"]].rename(columns={
        "province":"Province","medecins_10000":"Médecins / 10 000",
        "infirmiers_10000":"Infirmiers publics / 10 000","lits_10000":"Lits / 10 000","essp_10000":"ESSP / 10 000"})
    st.dataframe(display,hide_index=True,use_container_width=True)
    st_dl(display,"offre_sanitaire_2024.csv","Télécharger ce tableau")
    st.caption("Densités dérivées de ratios « habitants par unité ». Une donnée manquante n'est pas une valeur nulle. Les établissements privés et publics sont réunis uniquement lorsque l'indicateur source le permet.")

with tabs[1]:
    st.subheader("Distances aux soins et contexte routier")
    cols=st.columns(4)
    cols[0].metric("Douars (périmètre sélectionné)",num(len(D)))
    cols[1].metric("Douars avec distance renseignée",num(len(D_known)))
    cols[2].metric("Douars à distance moyenne ≥ seuil",num(len(D_far)))
    cols[3].metric("Points OSM de l'extraction",num(len(E)))
    left,right = st.columns([1.3,1])
    with left:
        st.plotly_chart(province_map("moy_dist_sante_ponderee_menages_km", "Distance moyenne (km)","OrRd",include_points=True),use_container_width=True)
    with right:
        st.write("**Éloignement et réseau routier OSM — comparaison provinciale**")
        fig=px.scatter(p,x="densite_voies_motorisables_osm_km_par_100km2",y="moy_dist_sante_ponderee_menages_km",
            text="province",hover_name="province",size="population_douars_distance_connue",
            labels={"densite_voies_motorisables_osm_km_par_100km2":"Voies motorisables OSM (km/100 km²)",
                    "moy_dist_sante_ponderee_menages_km":"Distance moyenne aux soins (km)"},
            color_discrete_sequence=[COLOR])
        fig.update_traces(textposition="top center",textfont_size=9)
        fig.update_layout(height=450,margin=dict(t=15,l=0,b=0,r=0))
        st.plotly_chart(fig,use_container_width=True)
    st.warning("Les 64 points OSM ne constituent pas un inventaire sanitaire exhaustif. La densité routière OSM reflète le réseau cartographié, non le temps de trajet ni une relation causale avec la distance HCP.")
    st.write("**Établissements recensés dans l'extraction OSM**")
    if len(E):
        st.dataframe(E[["name","province","latitude","longitude"]].rename(columns={"name":"Nom","province":"Province","latitude":"Latitude","longitude":"Longitude"}),hide_index=True,use_container_width=True)
    road_cols = ["province","moy_dist_sante_ponderee_menages_km","densite_voies_motorisables_osm_km_par_100km2","points_etablissements_osm","part_longueur_revetement_renseigne_pct","couverture_distances_pct"]
    st_dl(P[road_cols],"contexte_accessibilite_hcp_osm.csv","Télécharger les indicateurs spatiaux")

with tabs[2]:
    st.subheader("Quelles populations vivent dans les douars relativement éloignés ?")
    cols=st.columns(4)
    cols[0].metric("Population des douars ≥ seuil",num(D_far.population.sum()))
    cols[1].metric("Personnes ≥ 60 ans (estim.)",num(D_far.n_60plus_est.sum()))
    cols[2].metric("Enfants < 15 ans (estim.)",num(D_far.n_moins15_est.sum()))
    frac=100*D_far.population.sum()/D_known.population.sum() if D_known.population.sum() else float('nan')
    cols[3].metric("Part de population renseignée",f"{num(frac,1)} %")
    st.caption("Ces personnes vivent dans des douars dont la distance **moyenne** aux soins atteint le seuil. Il ne s'agit pas de distances individuelles. Les effectifs par âge sont estimés à partir des proportions HCP.")
    # Dynamic threshold aggregation to ensure the slider changes every dependent result
    byprov = D_known.assign(
        population_loin=D_known.population.where(D_known.distance_sante_km>=seuil,0),
        agees_loin=D_known.n_60plus_est.where(D_known.distance_sante_km>=seuil,0),
        enfants_loin=D_known.n_moins15_est.where(D_known.distance_sante_km>=seuil,0),
    ).groupby("province",as_index=False).agg(
        population_renseignee=("population","sum"),population_loin=("population_loin","sum"),
        agees_loin=("agees_loin","sum"),enfants_loin=("enfants_loin","sum"))
    byprov["part_population_loin_pct"] = (100*byprov.population_loin/byprov.population_renseignee).round(1)
    enriched = p[["province"]].merge(byprov,on="province",how="left")
    figcol, bcol = st.columns([1.3,1])
    with figcol:
        st.plotly_chart(px.choropleth(enriched,geojson=geo,locations="province",featureidkey="properties.province",
            color="part_population_loin_pct",hover_name="province",color_continuous_scale="OrRd",
            labels={"part_population_loin_pct":"Part population (%)"}).update_geos(fitbounds="locations",visible=False).update_layout(height=460,margin=dict(l=0,r=0,t=0,b=0)),use_container_width=True)
    with bcol:
        b=px.bar(enriched.sort_values('population_loin'),x='population_loin',y='province',orientation='h',
                 labels={'population_loin':'Habitants des douars éloignés','province':''},color_discrete_sequence=[COLOR])
        b.update_layout(height=455,margin=dict(l=0,r=0,t=0,b=0))
        st.plotly_chart(b,use_container_width=True)
    if selected != "Toute la région":
        st.write("**Communes rurales du territoire — tri selon l'effectif des populations éloignées**")
    else:
        st.write("**Communes rurales — exploration**")
    c_known = D_known.groupby(['province','commune_ar'],as_index=False).agg(pop_rens=('population','sum'))
    d_far_group = D_far.groupby(['province','commune_ar'],as_index=False).agg(pop_loin=('population','sum'),n60=('n_60plus_est','sum'),n15=('n_moins15_est','sum'))
    cm = c_known.merge(d_far_group,on=['province','commune_ar'],how='left').fillna({'pop_loin':0,'n60':0,'n15':0})
    cm['part_pop_loin_pct']=(100*cm.pop_loin/cm.pop_rens).round(1)
    st.dataframe(cm.sort_values('pop_loin',ascending=False).rename(columns={"province":"Province","commune_ar":"Commune","pop_rens":"Population douars renseignés","pop_loin":"Population douars éloignés","n60":"60+ (estim.)","n15":"<15 (estim.)","part_pop_loin_pct":"Part (%)"}),hide_index=True,use_container_width=True)
    st_dl(cm,"communes_priorisation_exploratoire.csv","Télécharger les résultats par commune")
    st.info("Priorité exploratoire ≠ besoins médicaux exacts. Les critères combinent des échelles différentes : densités médicales provinciales, éloignement de douars ruraux et composition démographique.")

with tabs[3]:
    st.subheader("Sources, définitions et limites")
    st.markdown("""
**Question 1 — Ressources :** densités médicales, infirmières, hospitalières et ESSP tirées d'indicateurs provinciaux compilés à partir de sources institutionnelles, année 2024. L'unité est l'offre pour 10 000 habitants.

**Question 2 — Accessibilité :** distances moyennes des logements par douar jusqu'au centre de santé ou hôpital le plus proche (RGPH 2024). Les distances agrégées sont pondérées par les ménages des douars ayant une distance connue. Le réseau routier OSM est descriptif ; aucun itinéraire douar-établissement n'a été calculé.

**Question 3 — Populations :** population totale et structure en moins de 15 ans et 60 ans et plus par douar (HCP). Effectifs par âge estimés sur la base des pourcentages publiés. Seules les localités rurales du fichier sont couvertes.

**Données non conventionnelles :** 64 objets sanitaires recensés dans l'extraction OpenStreetMap et indicateurs routiers agrégés à l'échelle provinciale. Leur exhaustivité n'est pas établie ; zéro point OSM ne signifie pas zéro établissement réel.

**Valeurs manquantes :** 587 des 3 017 douars ne possèdent pas de distance aux soins numérique. Les parts de population concernée utilisent au dénominateur uniquement les douars dont la distance est renseignée.

**Limites :** les unités d'observation varient (province, commune, douar) ; un ratio provincial n'est pas le nombre de médecins du douar ; les relations observées ne démontrent aucune causalité ; les seuils de 5, 10, 15 et 20 km servent à la sensibilité descriptive et ne sont pas des normes OMS.

**Interprétation des résultats :** outil exploratoire de ciblage, non diagnostic officiel complet, ni recommandations d'implantation automatique.
""")
    st.write("**Couverture des distances par province**")
    st.dataframe(p[["province","douars_hcp","douars_distance_connue","couverture_distances_pct","part_douars_distance_manquante_pct"]],hide_index=True,use_container_width=True)
    st.write("**Données à télécharger**")
    st_dl(p,"donnees_provinces.csv","Télécharger la base provinciale")
    st_dl(d,"donnees_douars.csv","Télécharger la base par douar")
    st_dl(e,"points_osm.csv","Télécharger les points OSM")

st.divider()
st.caption("Projet Datathon Data-Territoires 2026 • Démonstrateur analytique • Les résultats sont indicatifs et doivent être validés par les autorités compétentes avant toute décision.")
