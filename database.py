import sqlite3
import os
import pandas as pd
import streamlit as st

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Northwind.db")


def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


@st.cache_data(show_spinner=False)
def load_raw_tables():
    conn = get_connection()

    orders = pd.read_sql_query("SELECT * FROM Orders", conn)
    order_details = pd.read_sql_query("SELECT * FROM OrderDetails", conn)
    products = pd.read_sql_query("SELECT * FROM Products", conn)
    categories = pd.read_sql_query("SELECT * FROM Categories", conn)
    customers = pd.read_sql_query("SELECT * FROM Customers", conn)
    employees = pd.read_sql_query("SELECT * FROM Employees", conn)
    shippers = pd.read_sql_query("SELECT * FROM Shippers", conn)
    suppliers = pd.read_sql_query("SELECT * FROM Suppliers", conn)
    conn.close()

    employees["EmployeeName"] = employees["FirstName"] + " " + employees["LastName"]

    fact = (
        order_details
        .merge(orders, on="OrderID", how="left")
        .merge(products, on="ProductID", how="left", suffixes=("", "_prod"))
        .merge(categories, on="CategoryID", how="left")
        .merge(customers, on="CustomerID", how="left", suffixes=("", "_cust"))
        .merge(employees[["EmployeeID", "EmployeeName"]], on="EmployeeID", how="left")
        .merge(shippers, on="ShipperID", how="left")
        .merge(suppliers[["SupplierID", "Country"]].rename(
            columns={"Country": "SupplierCountry"}), on="SupplierID", how="left")
    )

    fact["OrderDate"] = pd.to_datetime(fact["OrderDate"], errors="coerce")
    fact["Revenue"] = fact["Quantity"] * fact["Price"]
    fact["Year"] = fact["OrderDate"].dt.year
    fact["Month"] = fact["OrderDate"].dt.month
    fact["MonthName"] = fact["OrderDate"].dt.strftime("%b %Y")
    fact["Weekday"] = fact["OrderDate"].dt.day_name()
    fact["YearMonth"] = fact["OrderDate"].dt.to_period("M").astype(str)

    return {
        "fact": fact,
        "orders": orders,
        "order_details": order_details,
        "products": products,
        "categories": categories,
        "customers": customers,
        "employees": employees,
        "shippers": shippers,
        "suppliers": suppliers,
    }


@st.cache_data(show_spinner=False)
def get_kpis(fact: pd.DataFrame):
    total_revenue = float(fact["Revenue"].sum())
    total_orders = int(fact["OrderID"].nunique())
    total_units = int(fact["Quantity"].sum())
    avg_order_value = total_revenue / total_orders if total_orders else 0.0
    total_customers = int(fact["CustomerID"].nunique())
    total_countries = int(fact["Country"].nunique())
    total_products = int(fact["ProductID"].nunique())
    avg_units_per_order = total_units / total_orders if total_orders else 0.0

    return {
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "total_units": total_units,
        "avg_order_value": avg_order_value,
        "total_customers": total_customers,
        "total_countries": total_countries,
        "total_products": total_products,
        "avg_units_per_order": avg_units_per_order,
    }


@st.cache_data(show_spinner=False)
def revenue_by_country(fact: pd.DataFrame):
    g = (
        fact.groupby("Country", dropna=True)
        .agg(Revenue=("Revenue", "sum"),
             Orders=("OrderID", "nunique"),
             Units=("Quantity", "sum"),
             Customers=("CustomerID", "nunique"))
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    return g


@st.cache_data(show_spinner=False)
def revenue_by_month(fact: pd.DataFrame):
    g = (
        fact.dropna(subset=["OrderDate"])
        .groupby("YearMonth")
        .agg(Revenue=("Revenue", "sum"), Orders=("OrderID", "nunique"))
        .reset_index()
        .sort_values("YearMonth")
    )
    return g


@st.cache_data(show_spinner=False)
def top_products(fact: pd.DataFrame, n: int = 10):
    g = (
        fact.groupby(["ProductName", "CategoryName"])
        .agg(Revenue=("Revenue", "sum"),
             UnitsSold=("Quantity", "sum"),
             Orders=("OrderID", "nunique"))
        .reset_index()
        .sort_values("Revenue", ascending=False)
        .head(n)
    )
    return g


@st.cache_data(show_spinner=False)
def revenue_by_category(fact: pd.DataFrame):
    g = (
        fact.groupby("CategoryName")
        .agg(Revenue=("Revenue", "sum"),
             UnitsSold=("Quantity", "sum"),
             Orders=("OrderID", "nunique"))
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    return g


@st.cache_data(show_spinner=False)
def employee_performance(fact: pd.DataFrame):
    g = (
        fact.groupby("EmployeeName")
        .agg(Revenue=("Revenue", "sum"),
             Orders=("OrderID", "nunique"),
             Units=("Quantity", "sum"),
             Customers=("CustomerID", "nunique"))
        .reset_index()
    )
    g["AvgOrderValue"] = g["Revenue"] / g["Orders"]
    return g.sort_values("Revenue", ascending=False)


@st.cache_data(show_spinner=False)
def customer_segmentation(fact: pd.DataFrame):
    g = (
        fact.groupby(["CustomerID", "CustomerName", "Country"])
        .agg(Revenue=("Revenue", "sum"),
             Orders=("OrderID", "nunique"),
             LastOrder=("OrderDate", "max"))
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    return g


@st.cache_data(show_spinner=False)
def shipper_performance(fact: pd.DataFrame):
    g = (
        fact.groupby("ShipperName")
        .agg(Revenue=("Revenue", "sum"),
             Orders=("OrderID", "nunique"),
             Units=("Quantity", "sum"))
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    return g
