import tempfile
import os
from datetime import datetime

from fpdf import FPDF
import plotly.io as pio

from utils import fmt_currency, fmt_number

NAVY = (15, 17, 33)
SLATE = (107, 114, 142)
ACCENT = (99, 102, 241)
ACCENT2 = (236, 72, 153)
LIGHT_GRID = (228, 230, 241)


class ReportPDF(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*SLATE)
        self.cell(0, 8, "Dashboard Empresarial - Reporte de Ventas", align="L")
        self.cell(0, 8, datetime.now().strftime("%d/%m/%Y"), align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*LIGHT_GRID)
        self.line(10, 16, 200, 16)
        self.ln(4)

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*SLATE)
        self.cell(0, 10, f"Pagina {self.page_no()}", align="C")


def _save_fig_png(fig, scale=2.2):
    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    pio.write_image(fig, tmp.name, format="png", scale=scale)
    return tmp.name


def _section_title(pdf, text):
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(*NAVY)
    pdf.cell(0, 10, text, new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(*ACCENT)
    pdf.set_line_width(0.9)
    pdf.line(10, pdf.get_y(), 35, pdf.get_y())
    pdf.set_draw_color(*ACCENT2)
    pdf.set_line_width(0.9)
    pdf.line(35, pdf.get_y(), 45, pdf.get_y())
    pdf.set_line_width(0.2)
    pdf.ln(6)


def generar_pdf(kpis: dict, top_prod_df, emp_df, country_df, fig_revenue_trend,
                 fig_top_products, fig_employees, fig_choropleth, fig_category,
                 output_path="reporte_ventas.pdf"):
    pdf = ReportPDF()
    pdf.set_auto_page_break(auto=True, margin=20)

    pdf.add_page()
    pdf.set_fill_color(*NAVY)
    pdf.rect(0, 0, 210, 297, "F")
    pdf.set_fill_color(*ACCENT)
    pdf.rect(0, 0, 210, 4, "F")
    pdf.set_fill_color(*ACCENT2)
    pdf.rect(0, 293, 210, 4, "F")

    pdf.set_y(108)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 28)
    pdf.cell(0, 14, "Reporte Ejecutivo de Ventas", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 13)
    pdf.set_text_color(199, 210, 254)
    pdf.cell(0, 10, "Analisis integral de desempeno comercial - Base de datos Northwind",
              align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(10)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(150, 160, 196)
    pdf.cell(0, 8, f"Generado el {datetime.now().strftime('%d de %B de %Y, %H:%M')}",
              align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_y(260)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(130, 140, 176)
    pdf.cell(0, 8, "Dashboard Empresarial de Ventas - Data Science Edition", align="C")

    pdf.add_page()
    _section_title(pdf, "1. Indicadores Clave (KPIs)")

    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(60, 60, 60)

    rows = [
        ("Ingresos totales", fmt_currency(kpis["total_revenue"])),
        ("Pedidos totales", fmt_number(kpis["total_orders"])),
        ("Unidades vendidas", fmt_number(kpis["total_units"])),
        ("Ticket promedio por pedido", fmt_currency(kpis["avg_order_value"], 2)),
        ("Clientes activos", fmt_number(kpis["total_customers"])),
        ("Paises con ventas", fmt_number(kpis["total_countries"])),
        ("Productos distintos vendidos", fmt_number(kpis["total_products"])),
        ("Unidades promedio por pedido", fmt_number(kpis["avg_units_per_order"], 1)),
    ]

    col_w = 95
    for i in range(0, len(rows), 2):
        pair = rows[i:i + 2]
        y0 = pdf.get_y()
        for j, (label, value) in enumerate(pair):
            x = 10 + j * (col_w + 0)
            pdf.set_xy(x, y0)
            pdf.set_fill_color(244, 245, 252)
            pdf.rect(x, y0, col_w - 4, 22, "F")
            pdf.set_fill_color(*ACCENT)
            pdf.rect(x, y0, 1.4, 22, "F")
            pdf.set_xy(x + 5, y0 + 3)
            pdf.set_font("Helvetica", "", 8.5)
            pdf.set_text_color(*SLATE)
            pdf.cell(col_w - 12, 5, label.upper())
            pdf.set_xy(x + 5, y0 + 10)
            pdf.set_font("Helvetica", "B", 13)
            pdf.set_text_color(*NAVY)
            pdf.cell(col_w - 12, 8, str(value))
        pdf.set_xy(10, y0 + 26)

    pdf.ln(4)
    _section_title(pdf, "2. Tendencia de Ingresos")
    img = _save_fig_png(fig_revenue_trend)
    pdf.image(img, w=190)
    os.unlink(img)

    pdf.add_page()
    _section_title(pdf, "3. Top Productos por Ingreso")
    img = _save_fig_png(fig_top_products)
    pdf.image(img, w=190)
    os.unlink(img)

    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(*NAVY)
    pdf.set_text_color(255, 255, 255)
    headers = ["Producto", "Categoria", "Ingreso", "Unidades"]
    widths = [70, 50, 35, 35]
    for h, w in zip(headers, widths):
        pdf.cell(w, 8, h, fill=True, align="C")
    pdf.ln()
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(40, 40, 40)
    for idx, r in top_prod_df.head(10).reset_index(drop=True).iterrows():
        if idx % 2 == 0:
            pdf.set_fill_color(244, 245, 252)
        else:
            pdf.set_fill_color(255, 255, 255)
        pdf.cell(widths[0], 7, str(r["ProductName"])[:34], fill=True)
        pdf.cell(widths[1], 7, str(r["CategoryName"])[:24], fill=True)
        pdf.cell(widths[2], 7, fmt_currency(r["Revenue"]), fill=True, align="R")
        pdf.cell(widths[3], 7, fmt_number(r["UnitsSold"]), fill=True, align="R")
        pdf.ln()

    pdf.add_page()
    _section_title(pdf, "4. Desempeno por Empleado")
    img = _save_fig_png(fig_employees)
    pdf.image(img, w=190)
    os.unlink(img)

    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(*NAVY)
    pdf.set_text_color(255, 255, 255)
    headers = ["Empleado", "Ingreso", "Pedidos", "Ticket prom."]
    widths = [75, 45, 35, 35]
    for h, w in zip(headers, widths):
        pdf.cell(w, 8, h, fill=True, align="C")
    pdf.ln()
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(40, 40, 40)
    for idx, r in emp_df.reset_index(drop=True).iterrows():
        if idx % 2 == 0:
            pdf.set_fill_color(244, 245, 252)
        else:
            pdf.set_fill_color(255, 255, 255)
        pdf.cell(widths[0], 7, str(r["EmployeeName"])[:38], fill=True)
        pdf.cell(widths[1], 7, fmt_currency(r["Revenue"]), fill=True, align="R")
        pdf.cell(widths[2], 7, fmt_number(r["Orders"]), fill=True, align="R")
        pdf.cell(widths[3], 7, fmt_currency(r["AvgOrderValue"], 2), fill=True, align="R")
        pdf.ln()

    pdf.add_page()
    _section_title(pdf, "5. Distribucion de Ingresos por Categoria")
    img = _save_fig_png(fig_category)
    pdf.image(img, w=190)
    os.unlink(img)

    pdf.add_page()
    _section_title(pdf, "6. Distribucion Geografica de Ventas")
    img = _save_fig_png(fig_choropleth, scale=2.0)
    pdf.image(img, w=190)
    os.unlink(img)

    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(*NAVY)
    pdf.set_text_color(255, 255, 255)
    headers = ["Pais", "Ingreso", "Pedidos", "Clientes"]
    widths = [70, 45, 35, 40]
    for h, w in zip(headers, widths):
        pdf.cell(w, 8, h, fill=True, align="C")
    pdf.ln()
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(40, 40, 40)
    for idx, r in country_df.head(12).reset_index(drop=True).iterrows():
        if idx % 2 == 0:
            pdf.set_fill_color(244, 245, 252)
        else:
            pdf.set_fill_color(255, 255, 255)
        pdf.cell(widths[0], 7, str(r["Country"])[:30], fill=True)
        pdf.cell(widths[1], 7, fmt_currency(r["Revenue"]), fill=True, align="R")
        pdf.cell(widths[2], 7, fmt_number(r["Orders"]), fill=True, align="R")
        pdf.cell(widths[3], 7, fmt_number(r["Customers"]), fill=True, align="R")
        pdf.ln()

    pdf.output(output_path)
    return output_path
