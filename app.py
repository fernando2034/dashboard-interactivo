import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

import database as db
import geo
from utils import (
    inject_css, kpi_card, section, icon, icon_title, md, fmt_currency, fmt_number, pct_change,
    PALETTE, CATEGORICAL_SEQUENCE, SEQUENTIAL_SCALE, display_country,
)
from report import generar_pdf

st.set_page_config(
    page_title="Dashboard Empresarial de Ventas",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_css()

px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = CATEGORICAL_SEQUENCE

data = db.load_raw_tables()
fact_full = data["fact"]

st.sidebar.markdown(icon_title("compass", "Panel de Control", 19, "#C7D2FE"), unsafe_allow_html=True)
st.sidebar.markdown(
    "<div style='color:#5C6680;font-size:0.82rem;margin-bottom:14px;'>"
    "Filtra el universo de datos analizado en todo el dashboard.</div>",
    unsafe_allow_html=True,
)

min_date = fact_full["OrderDate"].min().date()
max_date = fact_full["OrderDate"].max().date()

st.sidebar.markdown(icon_title("calendar", "Rango de fechas", 15, "#A5B4FC"), unsafe_allow_html=True)
date_range = st.sidebar.date_input(
    "Rango de fechas",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    label_visibility="collapsed",
)

countries_available = sorted(fact_full["Country"].dropna().unique().tolist())
st.sidebar.markdown(icon_title("globe", "Países", 15, "#A5B4FC"), unsafe_allow_html=True)
selected_countries = st.sidebar.multiselect(
    "Países", countries_available, default=[], label_visibility="collapsed"
)

categories_available = sorted(fact_full["CategoryName"].dropna().unique().tolist())
st.sidebar.markdown(icon_title("tag", "Categorías de producto", 15, "#A5B4FC"), unsafe_allow_html=True)
selected_categories = st.sidebar.multiselect(
    "Categorías", categories_available, default=[], label_visibility="collapsed"
)

employees_available = sorted(fact_full["EmployeeName"].dropna().unique().tolist())
st.sidebar.markdown(icon_title("user-tie", "Empleados", 15, "#A5B4FC"), unsafe_allow_html=True)
selected_employees = st.sidebar.multiselect(
    "Empleados", employees_available, default=[], label_visibility="collapsed"
)

fact = fact_full.copy()
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = date_range
    fact = fact[(fact["OrderDate"].dt.date >= start) & (fact["OrderDate"].dt.date <= end)]
if selected_countries:
    fact = fact[fact["Country"].isin(selected_countries)]
if selected_categories:
    fact = fact[fact["CategoryName"].isin(selected_categories)]
if selected_employees:
    fact = fact[fact["EmployeeName"].isin(selected_employees)]

st.sidebar.markdown("<hr style='margin:18px 0 14px 0;'>", unsafe_allow_html=True)
st.sidebar.markdown(
    f"<div style='color:#7C879E;font-size:0.8rem;line-height:1.6;'>"
    f"{icon('package', 13, '#818CF8')} {fact['OrderID'].nunique():,} pedidos analizados<br>"
    f"{icon('layers', 13, '#818CF8')} {len(fact):,} líneas de detalle</div>",
    unsafe_allow_html=True,
)
st.sidebar.markdown(
    "<div style='color:#4A5270;font-size:0.72rem;margin-top:10px;'>Fuente: Northwind.db (SQLite)</div>",
    unsafe_allow_html=True,
)

if fact.empty:
    st.warning("No hay datos para los filtros seleccionados. Ajusta los filtros en la barra lateral.")
    st.stop()

kpis = db.get_kpis(fact)

st.markdown('<div class="hero-title">Dashboard Empresarial de Ventas</div>', unsafe_allow_html=True)
st.markdown(
    "<div class='hero-sub'>Inteligencia de negocio en tiempo real sobre la operación comercial global: "
    "ingresos, geoanalítica mundial, segmentación de clientes y desempeño de equipo.</div>",
    unsafe_allow_html=True,
)
md(f"""
    <div class="badge-row">
        <span class="badge">{icon('sparkles', 13)} Edición Data Science</span>
        <span class="badge">{icon('globe', 13)} {kpis['total_countries']} países</span>
        <span class="badge">{icon('users', 13)} {kpis['total_customers']} clientes</span>
    </div>
""")
st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

tabs = st.tabs([
    "Resumen Ejecutivo",
    "Mapa Mundial",
    "Productos & Categorías",
    "Empleados",
    "Clientes",
    "Reporte PDF",
])

with tabs[0]:
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Ingresos totales", fmt_currency(kpis["total_revenue"]), "dollar", variant=0)
    with c2:
        kpi_card("Pedidos totales", fmt_number(kpis["total_orders"]), "cart", variant=1)
    with c3:
        kpi_card("Ticket promedio", fmt_currency(kpis["avg_order_value"], 2), "target", variant=2)
    with c4:
        kpi_card("Clientes activos", fmt_number(kpis["total_customers"]), "users", variant=3)

    st.markdown("<br>", unsafe_allow_html=True)
    c5, c6, c7, c8 = st.columns(4)
    with c5:
        kpi_card("Unidades vendidas", fmt_number(kpis["total_units"]), "package", variant=1)
    with c6:
        kpi_card("Países con ventas", fmt_number(kpis["total_countries"]), "globe", variant=2)
    with c7:
        kpi_card("Productos vendidos", fmt_number(kpis["total_products"]), "box", variant=3)
    with c8:
        kpi_card("Unid. promedio/pedido", fmt_number(kpis["avg_units_per_order"], 1), "trending-up", variant=0)

    st.markdown("<br>", unsafe_allow_html=True)

    col_a, col_b = st.columns([2, 1])
    with col_a:
        section("trending-up", "Tendencia de ingresos mensuales")
        monthly = db.revenue_by_month(fact)
        fig_trend = px.area(
            monthly, x="YearMonth", y="Revenue", markers=True,
            labels={"YearMonth": "Mes", "Revenue": "Ingresos"},
        )
        fig_trend.update_traces(
            line_color="#A855F7", line_width=3,
            marker=dict(size=8, color="#EC4899", line=dict(width=2, color="#1E1B4B")),
            fillcolor="rgba(168,85,247,0.22)",
        )
        fig_trend.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=10, l=0, r=0, b=0), hovermode="x unified",
            font_family="Inter, sans-serif", font_color="#CBD2E6",
            xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
            yaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
        )
        st.plotly_chart(fig_trend, use_container_width=True)

    with col_b:
        section("tag", "Ingresos por categoría")
        cat_df = db.revenue_by_category(fact)
        fig_donut = px.pie(
            cat_df, values="Revenue", names="CategoryName", hole=0.58,
            color_discrete_sequence=CATEGORICAL_SEQUENCE,
        )
        fig_donut.update_traces(
            textposition="inside", textinfo="percent",
            marker=dict(line=dict(color="#05070F", width=2)),
        )
        fig_donut.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=10, l=0, r=0, b=0), showlegend=True,
            font_family="Inter, sans-serif", font_color="#CBD2E6",
            legend=dict(orientation="h", yanchor="bottom", y=-0.35),
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    section("trending-up", "Top 10 productos por ingreso")
    top_prod = db.top_products(fact, 10)
    fig_top = px.bar(
        top_prod.sort_values("Revenue"), x="Revenue", y="ProductName",
        orientation="h", color="CategoryName",
        color_discrete_sequence=CATEGORICAL_SEQUENCE,
        labels={"Revenue": "Ingresos", "ProductName": "Producto", "CategoryName": "Categoría"},
    )
    fig_top.update_traces(marker=dict(line=dict(width=0)))
    fig_top.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=10, l=0, r=0, b=0), legend=dict(orientation="h", yanchor="bottom", y=1.02),
        font_family="Inter, sans-serif", font_color="#CBD2E6",
        xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.03)"),
        bargap=0.25,
    )
    st.plotly_chart(fig_top, use_container_width=True)

with tabs[1]:
    section("globe", "Distribución geográfica de ventas",
            "Ingresos y volumen de pedidos por país, sobre la base de clientes registrados en Northwind.")

    country_df = db.revenue_by_country(fact)

    map_metric = st.radio(
        "Métrica del mapa", ["Ingresos (Revenue)", "Pedidos (Orders)", "Clientes únicos"],
        horizontal=True,
    )
    metric_col = {"Ingresos (Revenue)": "Revenue", "Pedidos (Orders)": "Orders",
                  "Clientes únicos": "Customers"}[map_metric]

    fig_choro = geo.build_choropleth(country_df, value_col=metric_col,
                                      title=f"{map_metric} por país")
    st.plotly_chart(fig_choro, use_container_width=True)

    col_x, col_y = st.columns(2)
    with col_x:
        section("map-pin", "Mapa de burbujas: pedidos vs. ingresos")
        fig_bubble = geo.build_bubble_map(country_df)
        st.plotly_chart(fig_bubble, use_container_width=True)

    with col_y:
        section("layers", "Ranking de países por ingreso")
        country_df_disp = country_df.copy()
        country_df_disp["País"] = country_df_disp["Country"].apply(display_country)
        fig_rank = px.bar(
            country_df_disp.head(15).sort_values("Revenue"),
            x="Revenue", y="País", orientation="h",
            color="Revenue", color_continuous_scale=SEQUENTIAL_SCALE,
        )
        fig_rank.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=10, l=0, r=0, b=0), coloraxis_showscale=False,
            font_family="Inter, sans-serif", font_color="#CBD2E6",
            xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
            bargap=0.25,
        )
        st.plotly_chart(fig_rank, use_container_width=True)

    section("layers", "Detalle por país")
    table = country_df.copy()
    table["Country"] = table["Country"].apply(display_country)
    table = table.rename(columns={
        "Country": "País", "Revenue": "Ingresos", "Orders": "Pedidos",
        "Units": "Unidades", "Customers": "Clientes",
    })
    st.dataframe(
        table.style.format({"Ingresos": "${:,.0f}"}),
        use_container_width=True, hide_index=True,
    )

with tabs[2]:
    cat_df = db.revenue_by_category(fact)
    col1, col2 = st.columns([1, 1])

    with col1:
        section("tag", "Ingresos por categoría")
        fig_cat_bar = px.bar(
            cat_df.sort_values("Revenue"), x="Revenue", y="CategoryName",
            orientation="h", color="Revenue", color_continuous_scale=SEQUENTIAL_SCALE,
        )
        fig_cat_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=10, l=0, r=0, b=0), coloraxis_showscale=False,
            font_family="Inter, sans-serif", font_color="#CBD2E6",
            xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
            bargap=0.25,
        )
        st.plotly_chart(fig_cat_bar, use_container_width=True)

    with col2:
        section("box", "Unidades vendidas vs. ingresos por categoría")
        fig_scatter = px.scatter(
            cat_df, x="UnitsSold", y="Revenue", size="Orders", color="CategoryName",
            text="CategoryName", size_max=48,
            color_discrete_sequence=CATEGORICAL_SEQUENCE,
            labels={"UnitsSold": "Unidades vendidas", "Revenue": "Ingresos"},
        )
        fig_scatter.update_traces(
            textposition="top center",
            marker=dict(line=dict(width=1.5, color="rgba(255,255,255,0.4)"), opacity=0.9),
        )
        fig_scatter.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=10, l=0, r=0, b=0), showlegend=False,
            font_family="Inter, sans-serif", font_color="#CBD2E6",
            xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
            yaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
        )
        st.plotly_chart(fig_scatter, use_container_width=True)

    section("box", "Explorador de productos")
    n_products = st.slider("Número de productos a mostrar", 5, 77, 15)
    prod_table = db.top_products(fact, n_products)
    st.dataframe(
        prod_table.rename(columns={
            "ProductName": "Producto", "CategoryName": "Categoría",
            "Revenue": "Ingresos", "UnitsSold": "Unidades", "Orders": "Pedidos",
        }).style.format({"Ingresos": "${:,.0f}"}),
        use_container_width=True, hide_index=True,
    )

    section("tag", "Filtrar por producto específico")
    product_select = st.multiselect(
        "Selecciona uno o más productos", sorted(fact["ProductName"].dropna().unique())
    )
    if product_select:
        filtro = fact[fact["ProductName"].isin(product_select)]
        resumen_filtro = (
            filtro.groupby("ProductName")
            .agg(Ingresos=("Revenue", "sum"), Unidades=("Quantity", "sum"), Pedidos=("OrderID", "nunique"))
            .reset_index()
        )
        st.dataframe(resumen_filtro.style.format({"Ingresos": "${:,.0f}"}), use_container_width=True, hide_index=True)

with tabs[3]:
    emp_df = db.employee_performance(fact)

    col1, col2 = st.columns([1.3, 1])
    with col1:
        section("user-tie", "Ingresos generados por empleado")
        fig_emp = px.bar(
            emp_df.sort_values("Revenue"), x="Revenue", y="EmployeeName",
            orientation="h", color="Revenue", color_continuous_scale=SEQUENTIAL_SCALE,
            labels={"Revenue": "Ingresos", "EmployeeName": "Empleado"},
        )
        fig_emp.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=10, l=0, r=0, b=0), coloraxis_showscale=False,
            font_family="Inter, sans-serif", font_color="#CBD2E6",
            xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
            bargap=0.25,
        )
        st.plotly_chart(fig_emp, use_container_width=True)

    with col2:
        section("target", "Ticket promedio por empleado")
        fig_avg = px.bar(
            emp_df.sort_values("AvgOrderValue"), x="AvgOrderValue", y="EmployeeName",
            orientation="h", color_discrete_sequence=["#EC4899"],
            labels={"AvgOrderValue": "Ticket promedio", "EmployeeName": ""},
        )
        fig_avg.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=10, l=0, r=0, b=0),
            font_family="Inter, sans-serif", font_color="#CBD2E6",
            xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
            bargap=0.25,
        )
        st.plotly_chart(fig_avg, use_container_width=True)

    section("sparkles", "Radar comparativo de desempeño (Top 5)")
    top5 = emp_df.head(5).copy()
    radar_metrics = ["Revenue", "Orders", "Units", "Customers"]
    radar_labels = ["Ingresos", "Pedidos", "Unidades", "Clientes"]
    fig_radar = go.Figure()
    for i, (_, row) in enumerate(top5.iterrows()):
        norm_vals = [row[m] / emp_df[m].max() * 100 for m in radar_metrics]
        color = CATEGORICAL_SEQUENCE[i % len(CATEGORICAL_SEQUENCE)]
        fig_radar.add_trace(go.Scatterpolar(
            r=norm_vals + [norm_vals[0]],
            theta=radar_labels + [radar_labels[0]],
            fill="toself", name=row["EmployeeName"], opacity=0.55,
            line=dict(color=color, width=2),
        ))
    fig_radar.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], showticklabels=False,
                              gridcolor="rgba(255,255,255,0.08)"),
            angularaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
            bgcolor="rgba(0,0,0,0)",
        ),
        paper_bgcolor="rgba(0,0,0,0)", font_color="#CBD2E6",
        font_family="Inter, sans-serif",
        margin=dict(t=20, l=40, r=40, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=-0.25),
    )
    st.plotly_chart(fig_radar, use_container_width=True)

    section("layers", "Tabla completa de desempeño")
    st.dataframe(
        emp_df.rename(columns={
            "EmployeeName": "Empleado", "Revenue": "Ingresos", "Orders": "Pedidos",
            "Units": "Unidades", "Customers": "Clientes", "AvgOrderValue": "Ticket promedio",
        }).style.format({"Ingresos": "${:,.0f}", "Ticket promedio": "${:,.2f}"}),
        use_container_width=True, hide_index=True,
    )

with tabs[4]:
    cust_df = db.customer_segmentation(fact)

    col1, col2, col3 = st.columns(3)
    with col1:
        kpi_card("Clientes con compras", fmt_number(cust_df["CustomerID"].nunique()), "users", variant=0)
    with col2:
        top_cust_share = cust_df.head(10)["Revenue"].sum() / cust_df["Revenue"].sum() * 100 if cust_df["Revenue"].sum() else 0
        kpi_card("Ingreso del Top 10 clientes", f"{top_cust_share:.1f}%", "target", variant=1)
    with col3:
        kpi_card("Ingreso promedio por cliente", fmt_currency(cust_df["Revenue"].mean(), 2), "dollar", variant=2)

    st.markdown("<br>", unsafe_allow_html=True)
    section("users", "Top 15 clientes por ingreso")
    fig_cust = px.bar(
        cust_df.head(15).sort_values("Revenue"), x="Revenue", y="CustomerName",
        orientation="h", color="Country", color_discrete_sequence=CATEGORICAL_SEQUENCE,
        labels={"Revenue": "Ingresos", "CustomerName": "Cliente"},
    )
    fig_cust.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=10, l=0, r=0, b=0), legend_title="País",
        font_family="Inter, sans-serif", font_color="#CBD2E6",
        xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
        bargap=0.25,
    )
    st.plotly_chart(fig_cust, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        section("layers", "Distribución de ingresos por cliente")
        fig_hist = px.histogram(cust_df, x="Revenue", nbins=25,
                                 labels={"Revenue": "Ingresos por cliente"})
        fig_hist.update_traces(marker_color="#6366F1", marker_line_color="#A855F7", marker_line_width=1)
        fig_hist.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=10, l=0, r=0, b=0),
            font_family="Inter, sans-serif", font_color="#CBD2E6",
            xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
            yaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
        )
        st.plotly_chart(fig_hist, use_container_width=True)

    with col_b:
        section("target", "Pedidos vs. ingresos por cliente")
        fig_sc = px.scatter(
            cust_df, x="Orders", y="Revenue", color="Country", hover_name="CustomerName",
            color_discrete_sequence=CATEGORICAL_SEQUENCE,
            labels={"Orders": "Pedidos", "Revenue": "Ingresos"},
        )
        fig_sc.update_traces(marker=dict(size=10, line=dict(width=1, color="rgba(255,255,255,0.4)"), opacity=0.85))
        fig_sc.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=10, l=0, r=0, b=0), showlegend=False,
            font_family="Inter, sans-serif", font_color="#CBD2E6",
            xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
            yaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
        )
        st.plotly_chart(fig_sc, use_container_width=True)

    section("users", "Tabla de clientes")
    cust_disp = cust_df.copy()
    cust_disp["Country"] = cust_disp["Country"].apply(display_country)
    cust_disp["LastOrder"] = cust_disp["LastOrder"].dt.strftime("%Y-%m-%d")
    st.dataframe(
        cust_disp.rename(columns={
            "CustomerName": "Cliente", "Country": "País", "Revenue": "Ingresos",
            "Orders": "Pedidos", "LastOrder": "Última compra",
        }).drop(columns=["CustomerID"]).style.format({"Ingresos": "${:,.0f}"}),
        use_container_width=True, hide_index=True,
    )

with tabs[5]:
    section("file-text", "Generar reporte ejecutivo en PDF",
            "Incluye KPIs, tendencia de ingresos, top productos, desempeño de empleados, "
            "distribución por categoría y mapa mundial de ventas, según los filtros activos.")

    if st.button("Generar reporte PDF", type="primary"):
        with st.spinner("Construyendo reporte ejecutivo..."):
            monthly_pdf = db.revenue_by_month(fact)
            fig_trend_pdf = px.area(monthly_pdf, x="YearMonth", y="Revenue", markers=True,
                                     title="Tendencia de ingresos mensuales",
                                     labels={"YearMonth": "Mes", "Revenue": "Ingresos"})
            fig_trend_pdf.update_traces(line_color="#6366F1", marker=dict(color="#EC4899"))
            fig_trend_pdf.update_layout(template="plotly_white")

            top_prod_pdf = db.top_products(fact, 10)
            fig_top_pdf = px.bar(top_prod_pdf.sort_values("Revenue"), x="Revenue", y="ProductName",
                                  orientation="h", title="Top 10 productos por ingreso",
                                  color_discrete_sequence=CATEGORICAL_SEQUENCE,
                                  labels={"Revenue": "Ingresos", "ProductName": "Producto"})
            fig_top_pdf.update_layout(template="plotly_white")

            emp_df_pdf = db.employee_performance(fact)
            fig_emp_pdf = px.bar(emp_df_pdf.sort_values("Revenue"), x="Revenue", y="EmployeeName",
                                  orientation="h", title="Desempeño por empleado",
                                  color_discrete_sequence=["#6366F1"],
                                  labels={"Revenue": "Ingresos", "EmployeeName": "Empleado"})
            fig_emp_pdf.update_layout(template="plotly_white")

            cat_df_pdf = db.revenue_by_category(fact)
            fig_cat_pdf = px.pie(cat_df_pdf, values="Revenue", names="CategoryName",
                                  title="Distribución de ingresos por categoría",
                                  color_discrete_sequence=CATEGORICAL_SEQUENCE)
            fig_cat_pdf.update_layout(template="plotly_white")

            country_df_pdf = db.revenue_by_country(fact)
            fig_choro_pdf = geo.build_choropleth(country_df_pdf, "Revenue", "Ingresos por país")
            fig_choro_pdf.update_layout(template="plotly_white", paper_bgcolor="white")
            fig_choro_pdf.update_geos(landcolor="#E2E8F0", oceancolor="#F8FAFC", bgcolor="white")

            pdf_path = generar_pdf(
                kpis, top_prod_pdf, emp_df_pdf, country_df_pdf,
                fig_trend_pdf, fig_top_pdf, fig_emp_pdf, fig_choro_pdf, fig_cat_pdf,
                output_path="reporte_ventas.pdf",
            )
        st.success("Reporte generado correctamente.")
        with open(pdf_path, "rb") as f:
            st.download_button(
                "Descargar PDF",
                f,
                file_name="reporte_ventas_ejecutivo.pdf",
                mime="application/pdf",
                type="primary",
            )

st.markdown("<hr style='margin-top:30px;'>", unsafe_allow_html=True)
st.markdown(
    "<div style='text-align:center;color:#4A5270;font-size:0.78rem;padding:6px 0 14px 0;'>"
    "Dashboard Empresarial de Ventas &middot; Edición Data Science &middot; "
    "Datos: Northwind (SQLite) &middot; Streamlit + Plotly</div>",
    unsafe_allow_html=True,
)
