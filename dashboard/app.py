import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px

# ==========================================================
# 1. CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Mobilité urbaine - Kinshasa",
    page_icon="",
    layout="wide"
)

from pathlib import Path
DB_PATH = str(Path(__file__).parent / "mobilite_kinshasa.duckdb")

st.markdown("""
<style>
.main {
    background-color: #F5F7FA;
}
.block-container {
    padding-top: 2rem;
}
h1 {
    color: #17365D;
    font-weight: 800;
}
h2, h3 {
    color: #24476B;
}
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #DCE4ED;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

div[data-testid="stMetricLabel"] {
    color: #536579 !important;
    font-size: 14px !important;
}

div[data-testid="stMetricValue"] {
    color: #17365D !important;
    font-size: 32px !important;
    font-weight: 800 !important;
}

div[data-testid="stMetricDelta"] {
    color: #17365D !important;
}
</style>
""", unsafe_allow_html=True)


# ==========================================================
# 2. CONNEXION DUCKDB
# ==========================================================

@st.cache_resource
def get_connection():
    return duckdb.connect(DB_PATH, read_only=True)


con = get_connection()


@st.cache_data
def charger_table(nom_table):

    tables_autorisees = [
        "dim_stop",
        "dim_route",
        "dim_trip",
        "fact_stop_times",
        "fact_frequencies"
    ]

    if nom_table not in tables_autorisees:
        raise ValueError("Table non autorisée")

    return con.execute(
        f'SELECT * FROM main."{nom_table}"'
    ).df()


dim_stop = charger_table("dim_stop")
dim_route = charger_table("dim_route")
dim_trip = charger_table("dim_trip")
fact_stop_times = charger_table("fact_stop_times")
fact_frequencies = charger_table("fact_frequencies")


# ==========================================================
# 3. NORMALISATION DES CAMPAGNES
# ==========================================================

def normaliser_campagne(df):

    df = df.copy()

    df["campagne"] = (
        df["campagne"]
        .astype(str)
        .str.upper()
        .str.replace("GTFS_", "", regex=False)
        .str.strip()
    )

    return df


dim_stop = normaliser_campagne(dim_stop)
dim_route = normaliser_campagne(dim_route)
dim_trip = normaliser_campagne(dim_trip)
fact_stop_times = normaliser_campagne(fact_stop_times)
fact_frequencies = normaliser_campagne(fact_frequencies)


# ==========================================================
# 4. FILTRES
# ==========================================================

st.sidebar.title("Filtres d'analyse")

campagne = st.sidebar.selectbox(
    "Campagne étudiée",
    ["Toutes", "WET", "DRY"]
)


def filtrer(df):

    if campagne == "Toutes":
        return df.copy()

    return df[df["campagne"] == campagne].copy()


stops = filtrer(dim_stop)
routes = filtrer(dim_route)
trips = filtrer(dim_trip)
stop_times = filtrer(fact_stop_times)
frequencies = filtrer(fact_frequencies)


st.sidebar.markdown("---")

st.sidebar.info("""
**Campagnes étudiées**

WET : conditions humides.

DRY : conditions sèches.
""")


# ==========================================================
# 5. EN-TETE
# ==========================================================

st.title("Mobilité urbaine à Kinshasa")

st.markdown("""
### Analyse comparative du réseau de transport public

Ce tableau de bord exploite les données GTFS de Kinshasa
afin d'étudier la structure du réseau, les itinéraires,
les trajets, les horaires et les fréquences de service.

**Technologies :** PySpark | Parquet | SeaweedFS |
DuckDB | dbt | Streamlit
""")

st.divider()


# ==========================================================
# 6. INDICATEURS GENERAUX
# ==========================================================

st.header("Vue générale du réseau")


def compter_campagnes(df, colonne):

    return (
        df.groupby("campagne")[colonne]
        .nunique()
        .to_dict()
    )


def total_par_campagne(df, colonne):

    valeurs = compter_campagnes(df, colonne)

    if campagne == "Toutes":
        return sum(valeurs.values())

    return valeurs.get(campagne, 0)


nb_stops = total_par_campagne(stops, "stop_id")
nb_routes = total_par_campagne(routes, "route_id")
nb_trips = total_par_campagne(trips, "trip_id")
nb_frequencies = len(frequencies)


c1, c2, c3, c4 = st.columns(4)

c1.metric("Nombre d'arrêts", f"{nb_stops:,}")
c2.metric("Nombre d'itinéraires", f"{nb_routes:,}")
c3.metric("Nombre de trajets", f"{nb_trips:,}")
c4.metric("Enregistrements de fréquences", f"{nb_frequencies:,}")

st.divider()


# ==========================================================
# 7. COMPARAISON DES CAMPAGNES
# ==========================================================

st.header("1. Comparaison des campagnes")

comparaison_stops = (
    dim_stop.groupby("campagne")
    .agg(nombre_arrets=("stop_id", "nunique"))
    .reset_index()
)

comparaison_routes = (
    dim_route.groupby("campagne")
    .agg(nombre_itineraires=("route_id", "nunique"))
    .reset_index()
)

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        comparaison_stops,
        x="campagne",
        y="nombre_arrets",
        color="campagne",
        text="nombre_arrets",
        title="Nombre d'arrêts par campagne"
    )

    st.plotly_chart(fig, use_container_width=True)


with col2:

    fig = px.bar(
        comparaison_routes,
        x="campagne",
        y="nombre_itineraires",
        color="campagne",
        text="nombre_itineraires",
        title="Nombre d'itinéraires par campagne"
    )

    st.plotly_chart(fig, use_container_width=True)


st.divider()


# ==========================================================
# 8. ANALYSE CATEGORIELLE DES ITINERAIRES
# ==========================================================

st.header("2. Analyse des itinéraires")

if not routes.empty:

    repartition = (
        routes.groupby(["campagne", "route_type"])
        .size()
        .reset_index(name="nombre")
    )

    fig = px.bar(
        repartition,
        x="route_type",
        y="nombre",
        color="campagne",
        barmode="group",
        text="nombre",
        title="Répartition des itinéraires par type",
        labels={
            "route_type": "Code du type GTFS",
            "nombre": "Nombre d'itinéraires",
            "campagne": "Campagne"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Le champ route_type représente la catégorie "
        "de transport définie dans le standard GTFS."
    )

else:
    st.warning("Aucun itinéraire disponible.")


st.divider()


# ==========================================================
# 9. ANALYSE DES TRAJETS
# ==========================================================

st.header("3. Analyse des trajets")

trajets_campagne = (
    trips.groupby("campagne")
    .agg(nombre_trajets=("trip_id", "nunique"))
    .reset_index()
)

fig = px.bar(
    trajets_campagne,
    x="campagne",
    y="nombre_trajets",
    color="campagne",
    text="nombre_trajets",
    title="Nombre de trajets par campagne"
)

st.plotly_chart(fig, use_container_width=True)


st.divider()


# ==========================================================
# 10. ANALYSE TEMPORELLE
# ==========================================================

st.header("4. Analyse temporelle des passages")

if not stop_times.empty:

    temporel = stop_times.copy()

    temporel["heure"] = pd.to_numeric(
        temporel["arrival_time"]
        .astype(str)
        .str.extract(r"^(\d{1,2})")[0],
        errors="coerce"
    )

    temporel = temporel.dropna(subset=["heure"])

    if not temporel.empty:

        distribution = (
            temporel.groupby(["campagne", "heure"])
            .size()
            .reset_index(name="nombre_enregistrements")
        )

        fig = px.line(
            distribution,
            x="heure",
            y="nombre_enregistrements",
            color="campagne",
            markers=True,
            title="Distribution des heures de passage"
        )

        fig.update_xaxes(dtick=1)

        st.plotly_chart(fig, use_container_width=True)

        st.caption(
            "Cette représentation décrit les horaires théoriques "
            "enregistrés dans les données GTFS."
        )

    else:
        st.warning("Les heures de passage ne sont pas exploitables.")

else:
    st.warning("Aucune donnée temporelle disponible.")


st.divider()


# ==========================================================
# 11. ANALYSE DES FREQUENCES
# ==========================================================

st.header("5. Analyse des fréquences de service")

if not frequencies.empty:

    freq = frequencies.copy()

    freq["headway_minutes"] = (
        pd.to_numeric(freq["headway_secs"], errors="coerce") / 60
    )

    freq = freq.dropna(subset=["headway_minutes"])

    if not freq.empty:

        resume = (
            freq.groupby("campagne")
            .agg(
                intervalle_moyen=("headway_minutes", "mean"),
                intervalle_min=("headway_minutes", "min"),
                intervalle_max=("headway_minutes", "max")
            )
            .reset_index()
        )

        fig = px.bar(
            resume,
            x="campagne",
            y="intervalle_moyen",
            color="campagne",
            text_auto=".2f",
            title="Intervalle moyen entre deux services",
            labels={
                "intervalle_moyen": "Intervalle moyen (minutes)",
                "campagne": "Campagne"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            resume.round(2),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Un intervalle plus faible indique une fréquence "
            "théorique de service plus élevée."
        )

    else:
        st.warning("Les données de fréquence ne sont pas exploitables.")

else:
    st.warning("Aucune fréquence disponible.")


st.divider()


# ==========================================================
# 12. DISTRIBUTION GEOGRAPHIQUE
# ==========================================================

st.header("6. Distribution géographique des arrêts")

carte = stops.copy()

carte["stop_lat"] = pd.to_numeric(
    carte["stop_lat"], errors="coerce"
)

carte["stop_lon"] = pd.to_numeric(
    carte["stop_lon"], errors="coerce"
)

carte = carte.dropna(
    subset=["stop_lat", "stop_lon"]
)

# Limites géographiques pour Kinshasa
carte = carte[
    carte["stop_lat"].between(-5, -3.5)
    & carte["stop_lon"].between(14.5, 16)
]

if not carte.empty:

    st.write(
        f"Nombre d'arrêts géolocalisés : {len(carte):,}"
    )

    carte_affichage = carte.rename(
        columns={
            "stop_lat": "lat",
            "stop_lon": "lon"
        }
    )

    st.map(
        carte_affichage[["lat", "lon"]],
        zoom=10
    )

    st.caption(
        f"Localisation des arrêts du réseau pour la campagne "
        f"{campagne}. Chaque point représente un arrêt GTFS."
    )

else:

    st.warning(
        "Aucune coordonnée géographique exploitable "
        "pour cette campagne."
    )


st.divider()


# ==========================================================
# 13. EXPLORATEUR DES TABLES
# ==========================================================

st.header("7. Exploration des données")

nom_table = st.selectbox(
    "Sélectionner une table analytique",
    [
        "dim_stop",
        "dim_route",
        "dim_trip",
        "fact_stop_times",
        "fact_frequencies"
    ]
)

tables = {
    "dim_stop": stops,
    "dim_route": routes,
    "dim_trip": trips,
    "fact_stop_times": stop_times,
    "fact_frequencies": frequencies
}

donnees = tables[nom_table]

st.write(f"Nombre de lignes : {len(donnees):,}")

st.dataframe(
    donnees,
    use_container_width=True,
    hide_index=True
)


st.divider()


# ==========================================================
# 14. QUALITE ET LIMITES
# ==========================================================

with st.expander("Qualité des données et limites de l'analyse"):

    st.markdown("""
    **Tables analytiques utilisées :**

    - dim_stop
    - dim_route
    - dim_trip
    - fact_stop_times
    - fact_frequencies

    **Points d'attention :**

    - Les données décrivent les caractéristiques du réseau
      et les horaires théoriques GTFS.
    - Elles ne constituent pas des mesures directes
      de la congestion routière.
    - Certains champs optionnels GTFS sont absents.
    - Les fréquences représentent des intervalles théoriques.
    - Les résultats dépendent de la couverture des données sources.

    Les campagnes WET et DRY permettent une comparaison
    des deux jeux de données disponibles.
    """)


# ==========================================================
# 15. PIED DE PAGE
# ==========================================================

st.markdown("---")

st.markdown("""
<div style="text-align:center; color:gray;">

Projet Big Data Analytics — Mobilité urbaine à Kinshasa

Traitement : PySpark | Stockage : Parquet / SeaweedFS

Entrepôt analytique : DuckDB | Transformation : dbt

Visualisation : Streamlit

</div>
""", unsafe_allow_html=True)
