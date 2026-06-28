import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from utils import to_iso3, display_country, SEQUENTIAL_SCALE


def build_choropleth(country_df: pd.DataFrame, value_col: str = "Revenue", title: str = "Ingresos por país"):
    df = country_df.copy()
    df["iso3"] = df["Country"].apply(to_iso3)
    df["CountryLabel"] = df["Country"].apply(display_country)
    df = df.dropna(subset=["iso3"])

    fig = px.choropleth(
        df,
        locations="iso3",
        color=value_col,
        hover_name="CountryLabel",
        hover_data={
            "iso3": False,
            value_col: ":,.0f",
            "Orders": True if "Orders" in df.columns else False,
        },
        color_continuous_scale=SEQUENTIAL_SCALE,
        projection="natural earth",
        title=title,
    )
    fig.update_geos(
        showframe=False,
        showcoastlines=True,
        coastlinecolor="rgba(165,180,252,0.25)",
        showland=True,
        landcolor="#141833",
        showocean=True,
        oceancolor="#070914",
        showcountries=True,
        countrycolor="rgba(165,180,252,0.12)",
        bgcolor="rgba(0,0,0,0)",
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E2E8F0",
        font_family="Inter, sans-serif",
        margin=dict(l=0, r=0, t=50, b=0),
        coloraxis_colorbar=dict(title=value_col, tickprefix="$" if value_col == "Revenue" else ""),
    )
    return fig


def build_bubble_map(country_df: pd.DataFrame, title: str = "Volumen de pedidos por país"):
    df = country_df.copy()
    df["iso3"] = df["Country"].apply(to_iso3)
    df["CountryLabel"] = df["Country"].apply(display_country)
    df = df.dropna(subset=["iso3"])

    fig = px.scatter_geo(
        df,
        locations="iso3",
        size="Orders",
        color="Revenue",
        hover_name="CountryLabel",
        projection="natural earth",
        color_continuous_scale=SEQUENTIAL_SCALE,
        size_max=40,
        title=title,
    )
    fig.update_traces(marker=dict(line=dict(width=1, color="rgba(255,255,255,0.35)"), opacity=0.92))
    fig.update_geos(
        showframe=False,
        showcoastlines=True,
        coastlinecolor="rgba(165,180,252,0.25)",
        showland=True,
        landcolor="#141833",
        showocean=True,
        oceancolor="#070914",
        bgcolor="rgba(0,0,0,0)",
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E2E8F0",
        font_family="Inter, sans-serif",
        margin=dict(l=0, r=0, t=50, b=0),
    )
    return fig
