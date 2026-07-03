import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

API_URL = "http://127.0.0.1:5000"

st.set_page_config(page_title="ShopEase Kaggle", page_icon="📊", layout="wide")

COLOR_PRIMARY = "#7B1E3A"
COLOR_SECONDARY = "#C9A0AE"
COLOR_CARD = "#24334D"
COLOR_TEXT = "#E8E8EC"

PALETTE = [
    "#7B1E3A", "#C9A0AE", "#3A6EA5", "#5FA8D3",
    "#E8C1C5", "#9B5DE5", "#00BBF9", "#F15BB5"
]


def style_fig(fig, title=None):
    fig.update_layout(
        paper_bgcolor=COLOR_CARD,
        plot_bgcolor=COLOR_CARD,
        font=dict(color=COLOR_TEXT, family="Inter, sans-serif"),
        margin=dict(l=20, r=20, t=55, b=30),
        legend=dict(bgcolor="rgba(0,0,0,0)")
    )
    if title:
        fig.update_layout(title=dict(text=title, font=dict(size=18, color="white")))

    fig.update_xaxes(gridcolor="rgba(255,255,255,0.08)", tickfont=dict(color=COLOR_TEXT))
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.08)", tickfont=dict(color=COLOR_TEXT))
    return fig


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;800&family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background-color: #1B263B; }
.main .block-container { background-color: #1B263B; padding-top: 30px; }

section[data-testid="stSidebar"] { background-color: #10182A; }

section[data-testid="stSidebar"] h3 {
    color: white !important;
    font-family: 'Playfair Display', serif;
    font-size: 1.3rem;
    border-bottom: 1px solid rgba(255,255,255,0.15);
    padding-bottom: 16px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background-color: rgba(255,255,255,0.04);
    padding: 12px 16px;
    border-radius: 6px;
    margin-bottom: 6px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background-color: rgba(123,30,58,0.45);
}

section[data-testid="stSidebar"] div[role="radiogroup"] label * {
    color: white !important;
    font-weight: 600 !important;
}

.hero {
    text-align: center;
    padding: 45px 20px 35px 20px;
    margin-bottom: 30px;
    border-bottom: 2px solid rgba(255,255,255,0.15);
}

.hero h1 {
    font-family: 'Playfair Display', serif;
    font-weight: 800;
    font-size: 4rem;
    color: white;
    margin: 0;
}

.hero p {
    color: #C9A0AE;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-top: 10px;
}

h2, .stMarkdown h2 {
    color: white !important;
    font-family: 'Playfair Display', serif;
    border-bottom: 2px solid #7B1E3A;
    padding-bottom: 10px;
}

h3, p, span, label { color: #E8E8EC !important; }

div[data-testid="stMetric"] {
    background-color: #24334D;
    border-left: 4px solid #7B1E3A;
    padding: 16px;
    border-radius: 8px;
}

div[data-testid="stMetric"] * { color: white !important; }

.info-card {
    background-color: #24334D;
    border: 1px solid #3A4A66;
    border-radius: 10px;
    padding: 18px;
    margin-bottom: 20px;
    color: white;
}

.badge {
    display: inline-block;
    background-color: #7B1E3A;
    color: white;
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 0.8rem;
    font-weight: 600;
}

div[data-testid="stExpander"] {
    background-color: #24334D;
    border: 1px solid #3A4A66;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)


st.markdown("""
<div class="hero">
    <h1>ShopEase Kaggle</h1>
    <p>Dashboard e-commerce · MongoDB · Flask · Streamlit</p>
</div>
""", unsafe_allow_html=True)


@st.cache_data(ttl=300)
def get_data(endpoint):
    try:
        response = requests.get(f"{API_URL}{endpoint}", timeout=60)
        if response.status_code == 200:
            return response.json()
        st.error(f"Erreur API : {response.status_code}")
        return []
    except Exception as e:
        st.error(f"Impossible de contacter Flask : {e}")
        return []


def info_card(text):
    st.markdown(f"""
    <div class="info-card">
        <span class="badge">Besoin utilisateur</span>
        <p>{text}</p>
    </div>
    """, unsafe_allow_html=True)


def download_button(df, filename, key):
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Télécharger en CSV",
        data=csv,
        file_name=filename,
        mime="text/csv",
        key=key
    )


def interactive_table(df, filename, key):
    st.markdown("### Données détaillées")

    search = st.text_input("Rechercher dans les données", key=f"search_{key}")
    filtered_df = df.copy()

    if search:
        filtered_df = filtered_df[
            filtered_df.astype(str)
            .apply(lambda row: row.str.contains(search, case=False, na=False).any(), axis=1)
        ]

    st.metric("Lignes affichées", len(filtered_df))

    st.data_editor(
        filtered_df,
        use_container_width=True,
        disabled=True,
        hide_index=True,
        key=f"table_{key}"
    )

    download_button(filtered_df, filename, key=f"download_{key}")


st.sidebar.markdown("### Navigation")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Produits",
        "Catégories",
        "Commandes",
        "Avis clients",
        "Top produits",
        "Top vendeurs",
        "Clients fidèles",
        "Ventes mensuelles"
    ],
    label_visibility="collapsed"
)


if menu == "Dashboard":
    st.markdown("## Dashboard général")

    stats = get_data("/stats")
    revenue = get_data("/orders/revenue")

    if stats:
        c1, c2, c3 = st.columns(3)
        c1.metric("Produits", f"{stats['products']:,}")
        c2.metric("Commandes", f"{stats['orders']:,}")
        c3.metric("Clients", f"{stats['customers']:,}")

        c4, c5, c6 = st.columns(3)
        c4.metric("Articles vendus", f"{stats['order_items']:,}")
        c5.metric("Avis clients", f"{stats['reviews']:,}")
        c6.metric("Catégories", f"{stats['categories']:,}")

    if revenue:
        r = revenue[0]
        st.markdown("## Performance commerciale")
        c1, c2, c3 = st.columns(3)
        c1.metric("CA total", f"{round(r['total_revenue'], 2):,} €")
        c2.metric("Frais de livraison", f"{round(r['total_freight'], 2):,} €")
        c3.metric("Articles vendus", f"{r['nb_items']:,}")

    st.markdown("## Visualisations principales")

    col1, col2 = st.columns(2)

    with col1:
        status = get_data("/orders/count-by-status")
        if status:
            df_status = pd.DataFrame(status).rename(columns={"_id": "Statut", "nb_orders": "Commandes"})
            fig = px.bar(
                df_status.sort_values("Commandes"),
                x="Commandes",
                y="Statut",
                orientation="h",
                color="Commandes",
                color_continuous_scale=["#3A4A66", "#7B1E3A"],
                text="Commandes"
            )
            fig.update_traces(textposition="outside")
            st.plotly_chart(style_fig(fig, "Commandes par statut"), use_container_width=True)

    with col2:
        reviews = get_data("/reviews/score-distribution")
        if reviews:
            df_reviews = pd.DataFrame(reviews).rename(columns={"_id": "Note", "nb_reviews": "Avis"})
            df_reviews["Note"] = df_reviews["Note"].astype(str)
            fig = px.bar(
                df_reviews,
                x="Note",
                y="Avis",
                color="Note",
                color_discrete_sequence=PALETTE,
                text="Avis"
            )
            fig.update_layout(showlegend=False)
            fig.update_traces(textposition="outside")
            st.plotly_chart(style_fig(fig, "Répartition des notes clients"), use_container_width=True)

    monthly = get_data("/sales/monthly")
    if monthly:
        rows = []
        for item in monthly:
            orders = item["nb_orders"]
            if orders > 100:
                rows.append({
                    "Mois": f"{item['_id']['year']}-{str(item['_id']['month']).zfill(2)}",
                    "Commandes": orders
                })

        df_monthly = pd.DataFrame(rows)

        fig = px.line(df_monthly, x="Mois", y="Commandes", markers=True)
        fig.update_traces(line=dict(color=COLOR_PRIMARY, width=4))
        st.plotly_chart(style_fig(fig, "Évolution mensuelle des commandes"), use_container_width=True)

        with st.expander("Voir les ventes mensuelles"):
            interactive_table(df_monthly, "ventes_mensuelles.csv", "dashboard_monthly")

    cat_dist = get_data("/categories/distribution")
    if cat_dist:
        df_cat = pd.DataFrame(cat_dist).rename(columns={"_id": "Catégorie", "nb_products": "Produits"}).head(15)

        fig = px.bar(
            df_cat.sort_values("Produits"),
            x="Produits",
            y="Catégorie",
            orientation="h",
            color="Produits",
            color_continuous_scale=["#3A4A66", "#7B1E3A"],
            text="Produits"
        )
        fig.update_traces(textposition="outside")
        st.plotly_chart(style_fig(fig, "Top 15 catégories par nombre de produits"), use_container_width=True)

        with st.expander("Voir les catégories"):
            interactive_table(df_cat, "categories_dashboard.csv", "dashboard_categories")


elif menu == "Produits":
    st.markdown("## Analyse des produits")

    info_card("Un gestionnaire veut identifier les catégories les plus présentes dans le catalogue produit.")

    cat_dist = get_data("/categories/distribution")

    if cat_dist:
        df_cat = pd.DataFrame(cat_dist).rename(columns={"_id": "Catégorie", "nb_products": "Produits"})

        top_n = st.slider("Nombre de catégories à afficher", 5, 20, 10)
        df_top = df_cat.head(top_n)

        c1, c2 = st.columns(2)
        c1.metric("Catégories analysées", len(df_cat))
        c2.metric("Catégorie dominante", df_top.iloc[0]["Catégorie"])

        fig = px.bar(
            df_top.sort_values("Produits"),
            x="Produits",
            y="Catégorie",
            orientation="h",
            color="Produits",
            color_continuous_scale=["#3A4A66", "#7B1E3A"],
            text="Produits"
        )
        fig.update_traces(textposition="outside")
        st.plotly_chart(style_fig(fig, "Top catégories du catalogue"), use_container_width=True)

        fig2 = px.pie(
            df_top,
            names="Catégorie",
            values="Produits",
            hole=0.5,
            color_discrete_sequence=PALETTE
        )
        fig2.update_traces(textinfo="percent+label")
        st.plotly_chart(style_fig(fig2, "Part des catégories principales"), use_container_width=True)

        with st.expander("Voir les données détaillées"):
            interactive_table(df_top, "categories_produits.csv", "prod_cat")


elif menu == "Catégories":
    st.markdown("## Analyse des catégories")

    info_card("Un responsable catalogue veut savoir quelles catégories dominent la plateforme.")

    data = get_data("/categories/distribution")

    if data:
        df = pd.DataFrame(data).rename(columns={"_id": "Catégorie", "nb_products": "Produits"})

        top_n = st.slider("Nombre de catégories", 5, 20, 15)
        df_top = df.head(top_n)

        fig = px.bar(
            df_top.sort_values("Produits"),
            x="Produits",
            y="Catégorie",
            orientation="h",
            color="Produits",
            color_continuous_scale=["#3A4A66", "#7B1E3A"],
            text="Produits"
        )
        fig.update_traces(textposition="outside")
        st.plotly_chart(style_fig(fig, "Catégories les plus représentées"), use_container_width=True)

        with st.expander("Voir les données détaillées"):
            interactive_table(df_top, "categories.csv", "categories")


elif menu == "Commandes":
    st.markdown("## Analyse des commandes")

    info_card("Un responsable e-commerce veut suivre les commandes livrées, annulées ou indisponibles.")

    status = get_data("/orders/count-by-status")

    if status:
        df_status = pd.DataFrame(status).rename(columns={"_id": "Statut", "nb_orders": "Commandes"})

        total_orders = df_status["Commandes"].sum()
        delivered = df_status[df_status["Statut"] == "delivered"]["Commandes"].sum()
        canceled = df_status[df_status["Statut"] == "canceled"]["Commandes"].sum()

        c1, c2, c3 = st.columns(3)
        c1.metric("Total commandes", f"{total_orders:,}")
        c2.metric("Commandes livrées", f"{delivered:,}")
        c3.metric("Commandes annulées", f"{canceled:,}")

        fig = px.bar(
            df_status.sort_values("Commandes"),
            x="Commandes",
            y="Statut",
            orientation="h",
            color="Commandes",
            color_continuous_scale=["#3A4A66", "#7B1E3A"],
            text="Commandes"
        )
        fig.update_traces(textposition="outside")
        st.plotly_chart(style_fig(fig, "Répartition des commandes par statut"), use_container_width=True)

        with st.expander("Voir les données détaillées"):
            interactive_table(df_status, "statuts_commandes.csv", "order_status")

    delays = get_data("/orders/delivery-delays")

    if delays:
        df_delay = pd.DataFrame(delays)

        st.markdown("## Analyse des délais de livraison")

        c1, c2, c3 = st.columns(3)
        c1.metric("Commandes analysées", f"{len(df_delay):,}")
        c2.metric("Délai moyen", f"{round(df_delay['delai_livraison_jours'].mean(), 1)} jours")
        c3.metric("Écart estimation moyen", f"{round(df_delay['ecart_estimation_jours'].mean(), 1)} jours")

        col1, col2 = st.columns(2)

        with col1:
            fig = px.histogram(
                df_delay,
                x="delai_livraison_jours",
                nbins=30,
                color_discrete_sequence=[COLOR_PRIMARY]
            )
            st.plotly_chart(style_fig(fig, "Distribution des délais de livraison"), use_container_width=True)

        with col2:
            fig = px.histogram(
                df_delay,
                x="ecart_estimation_jours",
                nbins=30,
                color_discrete_sequence=[COLOR_SECONDARY]
            )
            st.plotly_chart(style_fig(fig, "Écart entre livraison estimée et réelle"), use_container_width=True)

        with st.expander("Voir les données détaillées"):
            interactive_table(df_delay, "delais_livraison.csv", "delivery_delay")


elif menu == "Avis clients":
    st.markdown("## Analyse des avis clients")

    info_card("Un gestionnaire veut mesurer la satisfaction des clients à partir des notes.")

    reviews = get_data("/reviews/score-distribution")

    if reviews:
        df = pd.DataFrame(reviews).rename(columns={"_id": "Note", "nb_reviews": "Avis"})

        total = df["Avis"].sum()
        positive = df[df["Note"] >= 4]["Avis"].sum()
        negative = df[df["Note"] <= 2]["Avis"].sum()

        c1, c2, c3 = st.columns(3)
        c1.metric("Total avis", f"{total:,}")
        c2.metric("Avis positifs", f"{round((positive / total) * 100, 2)} %")
        c3.metric("Avis négatifs", f"{round((negative / total) * 100, 2)} %")

        df["Note"] = df["Note"].astype(str)

        fig = px.bar(
            df,
            x="Note",
            y="Avis",
            color="Note",
            color_discrete_sequence=PALETTE,
            text="Avis"
        )
        fig.update_layout(showlegend=False)
        fig.update_traces(textposition="outside")
        st.plotly_chart(style_fig(fig, "Distribution des notes clients"), use_container_width=True)

        with st.expander("Voir les données détaillées"):
            interactive_table(df, "avis_distribution.csv", "reviews_distribution")


elif menu == "Top produits":
    st.markdown("## Top produits vendus")

    info_card("Un responsable commercial veut identifier les produits les plus vendus et ceux qui génèrent le plus de chiffre d'affaires.")

    data = get_data("/products/top-sold")

    if data:
        df = pd.DataFrame(data).drop(columns=["_id"], errors="ignore")

        top_n = st.slider("Nombre de produits", 5, 20, 10)
        df_top = df.head(top_n)

        c1, c2, c3 = st.columns(3)
        c1.metric("Ventes max", f"{int(df_top['nb_sales'].max()):,}")
        c2.metric("CA max", f"{round(df_top['total_revenue'].max(), 2):,} €")
        c3.metric("Catégorie principale", df_top.iloc[0]["category"])

        fig1 = px.bar(
            df_top.sort_values("nb_sales"),
            x="nb_sales",
            y="category",
            orientation="h",
            color="nb_sales",
            color_continuous_scale=["#3A4A66", "#7B1E3A"],
            text="nb_sales",
            hover_data=["product_id", "total_revenue"]
        )
        fig1.update_traces(textposition="outside")
        st.plotly_chart(style_fig(fig1, "Top produits par volume de ventes"), use_container_width=True)

        fig2 = px.bar(
            df_top.sort_values("total_revenue"),
            x="total_revenue",
            y="category",
            orientation="h",
            color="total_revenue",
            color_continuous_scale=["#3A4A66", "#7B1E3A"],
            text="total_revenue",
            hover_data=["product_id", "nb_sales"]
        )
        fig2.update_traces(textposition="outside")
        st.plotly_chart(style_fig(fig2, "Top produits par chiffre d'affaires"), use_container_width=True)

        with st.expander("Voir les données détaillées"):
            interactive_table(df_top, "top_produits.csv", "top_products")


elif menu == "Top vendeurs":
    st.markdown("## Top vendeurs")

    info_card("Un gestionnaire veut identifier les vendeurs les plus performants selon le chiffre d'affaires et le volume de ventes.")

    data = get_data("/sellers/top")

    if data:
        df = pd.DataFrame(data).drop(columns=["_id"], errors="ignore")

        top_n = st.slider("Nombre de vendeurs", 5, 20, 10)
        df_top = df.head(top_n)

        c1, c2 = st.columns(2)
        c1.metric("Meilleur CA vendeur", f"{round(df_top['total_revenue'].max(), 2):,} €")
        c2.metric("Max ventes vendeur", f"{int(df_top['nb_sales'].max()):,}")

        fig1 = px.bar(
            df_top.sort_values("total_revenue"),
            x="total_revenue",
            y="seller_id",
            orientation="h",
            color="total_revenue",
            color_continuous_scale=["#3A4A66", "#7B1E3A"],
            text="total_revenue"
        )
        fig1.update_traces(textposition="outside")
        st.plotly_chart(style_fig(fig1, "Top vendeurs par chiffre d'affaires"), use_container_width=True)

        fig2 = px.bar(
            df_top.sort_values("nb_sales"),
            x="nb_sales",
            y="seller_id",
            orientation="h",
            color="nb_sales",
            color_continuous_scale=["#3A4A66", "#7B1E3A"],
            text="nb_sales"
        )
        fig2.update_traces(textposition="outside")
        st.plotly_chart(style_fig(fig2, "Top vendeurs par nombre de ventes"), use_container_width=True)

        with st.expander("Voir les données détaillées"):
            interactive_table(df_top, "top_vendeurs.csv", "top_sellers")


elif menu == "Clients fidèles":
    st.markdown("## Clients fidèles")

    info_card("Un responsable marketing veut identifier les clients ayant le plus dépensé sur la plateforme.")

    data = get_data("/customers/loyalty")

    if data:
        df = pd.DataFrame(data).rename(
            columns={
                "_id": "Client",
                "nb_orders": "Commandes",
                "total_spent": "Total dépensé"
            }
        )

        top_n = st.slider("Nombre de clients", 5, 20, 10)
        df_top = df.head(top_n)

        c1, c2 = st.columns(2)
        c1.metric("Dépense maximale", f"{round(df_top['Total dépensé'].max(), 2):,} €")
        c2.metric("Commandes max", f"{int(df_top['Commandes'].max()):,}")

        fig1 = px.bar(
            df_top.sort_values("Total dépensé"),
            x="Total dépensé",
            y="Client",
            orientation="h",
            color="Total dépensé",
            color_continuous_scale=["#3A4A66", "#7B1E3A"],
            text="Total dépensé"
        )
        fig1.update_traces(textposition="outside")
        st.plotly_chart(style_fig(fig1, "Top clients par montant dépensé"), use_container_width=True)

        fig2 = px.bar(
            df_top.sort_values("Commandes"),
            x="Commandes",
            y="Client",
            orientation="h",
            color="Commandes",
            color_continuous_scale=["#3A4A66", "#7B1E3A"],
            text="Commandes"
        )
        fig2.update_traces(textposition="outside")
        st.plotly_chart(style_fig(fig2, "Top clients par nombre de commandes"), use_container_width=True)

        with st.expander("Voir les données détaillées"):
            interactive_table(df_top, "clients_fideles.csv", "loyalty")


elif menu == "Ventes mensuelles":
    st.markdown("## Évolution mensuelle des ventes")

    info_card("Un responsable e-commerce veut suivre l'évolution des commandes dans le temps.")

    data = get_data("/sales/monthly")

    if data:
        rows = []

        for item in data:
            orders = item["nb_orders"]
            if orders > 100:
                rows.append({
                    "Mois": f"{item['_id']['year']}-{str(item['_id']['month']).zfill(2)}",
                    "Commandes": orders
                })

        df = pd.DataFrame(rows)
        df["Moyenne mobile 3 mois"] = df["Commandes"].rolling(3, min_periods=1).mean()

        c1, c2, c3 = st.columns(3)
        c1.metric("Total commandes", f"{int(df['Commandes'].sum()):,}")
        c2.metric("Mois le plus actif", df.sort_values("Commandes", ascending=False).iloc[0]["Mois"])
        c3.metric("Moyenne mensuelle", round(df["Commandes"].mean(), 1))

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=df["Mois"],
            y=df["Commandes"],
            name="Commandes",
            marker_color=COLOR_SECONDARY,
            opacity=0.6
        ))

        fig.add_trace(go.Scatter(
            x=df["Mois"],
            y=df["Moyenne mobile 3 mois"],
            name="Tendance",
            mode="lines+markers",
            line=dict(color=COLOR_PRIMARY, width=4)
        ))

        st.plotly_chart(style_fig(fig, "Commandes mensuelles et tendance"), use_container_width=True)

        with st.expander("Voir les données détaillées"):
            interactive_table(df, "ventes_mensuelles.csv", "monthly_sales")