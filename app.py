import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO

# ------------------------------------------------
# PAGE CONFIG
# ------------------------------------------------

st.set_page_config(
    page_title="Retail Sales Data Cleaning Dashboard",
    page_icon="📊",
    layout="wide"
)

# ------------------------------------------------
# TITLE
# ------------------------------------------------

st.title("📊 Retail Sales Data Cleaning & Reporting Dashboard")
st.markdown("Automated Data Cleaning, Reporting and Business Insights")

# ------------------------------------------------
# FILE UPLOAD
# ------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload Retail Sales Dataset",
    type=["xlsx", "csv"]
)

if uploaded_file:

    # -----------------------------
    # READ FILE
    # -----------------------------

    if uploaded_file.name.endswith(".xlsx"):
        df = pd.read_excel(uploaded_file)
    else:
        df = pd.read_csv(uploaded_file)

    # -----------------------------
    # DATA PREVIEW
    # -----------------------------

    st.subheader("📄 Dataset Preview")

    st.dataframe(df.head())

    # -----------------------------
    # DATA QUALITY METRICS
    # -----------------------------

    total_rows = len(df)
    total_columns = len(df.columns)
    missing_values = df.isnull().sum().sum()
    duplicate_rows = df.duplicated().sum()

    st.subheader("📌 Data Quality Report")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Rows", total_rows)
    c2.metric("Columns", total_columns)
    c3.metric("Missing Values", missing_values)
    c4.metric("Duplicates", duplicate_rows)

    st.divider()

    # -----------------------------
    # MISSING VALUE REPORT
    # -----------------------------

    st.subheader("🔍 Missing Values Report")

    missing_report = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isnull().sum().values
    })

    st.dataframe(missing_report)

    # -----------------------------
    # CLEANING
    # -----------------------------

    cleaned_df = df.copy()

    numeric_cols = cleaned_df.select_dtypes(include=np.number).columns

    categorical_cols = cleaned_df.select_dtypes(
        include=['object']
    ).columns

    for col in numeric_cols:
        cleaned_df[col] = cleaned_df[col].fillna(
            cleaned_df[col].mean()
        )

    for col in categorical_cols:
        cleaned_df[col] = cleaned_df[col].fillna("Unknown")
        cleaned_df[col] = cleaned_df[col].astype(str).str.strip()

    before = len(cleaned_df)

    cleaned_df.drop_duplicates(inplace=True)

    after = len(cleaned_df)

    removed_duplicates = before - after

    st.success("✅ Missing Values Handled")
    st.success(f"✅ Duplicates Removed : {removed_duplicates}")

    st.divider()

    # -----------------------------
    # CLEANED DATA
    # -----------------------------

    st.subheader("🧹 Cleaned Dataset")

    st.dataframe(cleaned_df.head())

    # -----------------------------
    # KPI SECTION
    # -----------------------------

    st.subheader("📈 Business KPIs")

    total_sales = cleaned_df["Total_Sales"].sum()
    total_revenue = cleaned_df["Revenue"].sum()
    total_units = cleaned_df["Units_Sold"].sum()
    avg_rating = cleaned_df["Store_Rating"].mean()

    k1, k2, k3, k4 = st.columns(4)

    k1.metric(
        "Total Sales",
        f"{total_sales:,.0f}"
    )

    k2.metric(
        "Revenue",
        f"₹{total_revenue:,.0f}"
    )

    k3.metric(
        "Units Sold",
        f"{total_units:,.0f}"
    )

    k4.metric(
        "Store Rating",
        f"{avg_rating:.2f}"
    )

    st.divider()

    # -----------------------------
    # VISUAL REPORTS
    # -----------------------------

    st.subheader("📊 Automated Visual Reports")

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "Revenue by Region",
            "Category Analysis",
            "Payment Mode",
            "Store Performance",
            "Correlation Heatmap"
        ]
    )

    # ---------------------------------
    # REGION ANALYSIS
    # ---------------------------------

    with tab1:

        region_sales = cleaned_df.groupby(
            "Region"
        )["Revenue"].sum()

        fig, ax = plt.subplots(figsize=(8,4))

        region_sales.plot(
            kind="bar",
            ax=ax
        )

        plt.title("Revenue by Region")

        st.pyplot(fig)

    # ---------------------------------
    # CATEGORY ANALYSIS
    # ---------------------------------

    with tab2:

        category_sales = cleaned_df.groupby(
            "Product_Category"
        )["Revenue"].sum()

        fig, ax = plt.subplots(figsize=(8,4))

        category_sales.plot(
            kind="bar",
            ax=ax
        )

        plt.title("Revenue by Product Category")

        st.pyplot(fig)

    # ---------------------------------
    # PAYMENT MODE
    # ---------------------------------

    with tab3:

        payment = cleaned_df[
            "Payment_Mode"
        ].value_counts()

        fig, ax = plt.subplots(figsize=(8,4))

        payment.plot(
            kind="bar",
            ax=ax
        )

        plt.title("Payment Mode Usage")

        st.pyplot(fig)

    # ---------------------------------
    # STORE PERFORMANCE
    # ---------------------------------

    with tab4:

        store_sales = cleaned_df.groupby(
            "Store_Location"
        )["Revenue"].sum()

        fig, ax = plt.subplots(figsize=(8,4))

        store_sales.plot(
            kind="bar",
            ax=ax
        )

        plt.title("Store Performance")

        st.pyplot(fig)

    # ---------------------------------
    # HEATMAP
    # ---------------------------------

    with tab5:

        numeric_df = cleaned_df.select_dtypes(
            include=np.number
        )

        fig, ax = plt.subplots(figsize=(10,6))

        sns.heatmap(
            numeric_df.corr(),
            annot=True,
            cmap="coolwarm",
            ax=ax
        )

        plt.title("Correlation Heatmap")

        st.pyplot(fig)

    st.divider()

    # -----------------------------
    # SUMMARY REPORT
    # -----------------------------

    st.subheader("📋 Automated Summary Report")

    summary = pd.DataFrame({
        "Metric":[
            "Rows",
            "Columns",
            "Missing Values",
            "Duplicates"
        ],
        "Value":[
            len(cleaned_df),
            len(cleaned_df.columns),
            cleaned_df.isnull().sum().sum(),
            cleaned_df.duplicated().sum()
        ]
    })

    st.table(summary)

    # -----------------------------
    # DOWNLOAD CSV
    # -----------------------------

    csv = cleaned_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇ Download Cleaned CSV",
        csv,
        "Cleaned_Retail_Data.csv",
        "text/csv"
    )

    # -----------------------------
    # DOWNLOAD EXCEL REPORT
    # -----------------------------

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        cleaned_df.to_excel(
            writer,
            sheet_name="Cleaned Data",
            index=False
        )

        summary.to_excel(
            writer,
            sheet_name="Summary",
            index=False
        )

    st.download_button(
        "⬇ Download Excel Report",
        excel_buffer.getvalue(),
        "Retail_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

else:

    st.info(
        "📂 Upload Retail_Sales_Dataset.xlsx to begin analysis"
    )