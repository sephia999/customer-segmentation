import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================================
# PAGE CONFIGURATION
# =====================================================
st.set_page_config(
    page_title="Telco Customer Segmentation",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Telco Customer Segmentation Dashboard")
st.caption(
    "Dashboard interaktif untuk mengeksplorasi hasil customer segmentation "
    "menggunakan K-Means pada dataset Telco Customer Churn."
)

# =====================================================
# LOAD DATA
# File CSV harus berada satu folder dengan app.py
# =====================================================
@st.cache_data
def load_data():
    customers = pd.read_csv("customer_segmentation_result.csv")
    summary = pd.read_csv("cluster_summary.csv")

    # Normalisasi nama kolom cluster agar konsisten
    customers["Cluster"] = customers["Cluster"].astype(str)
    if "Cluster" in summary.columns:
        summary["Cluster"] = summary["Cluster"].astype(str)
    else:
        # cluster_summary.csv dari notebook menyimpan Cluster sebagai index
        first_col = summary.columns[0]
        summary = summary.rename(columns={first_col: "Cluster"})
        summary["Cluster"] = summary["Cluster"].astype(str)

    return customers, summary


try:
    df, cluster_summary = load_data()
except FileNotFoundError as e:
    st.error(
        "File data belum ditemukan. Pastikan "
        "`customer_segmentation_result.csv` dan `cluster_summary.csv` "
        "sudah di-upload ke repository GitHub yang sama dengan `app.py`."
    )
    st.stop()

required_columns = {"Cluster", "Churn"}
missing_columns = required_columns - set(df.columns)
if missing_columns:
    st.error(f"Kolom wajib tidak ditemukan pada CSV: {', '.join(missing_columns)}")
    st.stop()

# =====================================================
# SIDEBAR FILTER
# =====================================================
st.sidebar.header("Filter Dashboard")

cluster_options = sorted(df["Cluster"].dropna().unique().tolist())
selected_clusters = st.sidebar.multiselect(
    "Pilih Cluster",
    options=cluster_options,
    default=cluster_options
)

churn_options = sorted(df["Churn"].dropna().unique().tolist())
selected_churn = st.sidebar.multiselect(
    "Status Churn",
    options=churn_options,
    default=churn_options
)

filtered_df = df[
    df["Cluster"].isin(selected_clusters)
    & df["Churn"].isin(selected_churn)
].copy()

st.sidebar.markdown("---")
st.sidebar.caption("Sumber: Telco Customer Churn Dataset")
st.sidebar.caption("Metode segmentasi: K-Means (K=3 pada notebook analisis)")

# =====================================================
# OVERVIEW / KPI
# =====================================================
st.header("1. Customer Overview")

total_customers = len(filtered_df)
total_clusters = filtered_df["Cluster"].nunique()

avg_monthly = (
    filtered_df["MonthlyCharges"].mean()
    if total_customers and "MonthlyCharges" in filtered_df.columns
    else 0
)

churn_rate = (
    filtered_df["Churn"].eq("Yes").mean() * 100
    if total_customers
    else 0
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Customers", f"{total_customers:,}")
k2.metric("Clusters Shown", total_clusters)
k3.metric("Average Monthly Charges", f"${avg_monthly:,.2f}")
k4.metric("Churn Rate", f"{churn_rate:.2f}%")

if total_customers == 0:
    st.warning("Tidak ada pelanggan yang sesuai dengan filter. Ubah pilihan filter di sidebar.")
    st.stop()

# =====================================================
# CUSTOMER DISTRIBUTION
# =====================================================
st.markdown("---")
st.header("2. Customer Distribution")

left, right = st.columns(2)

with left:
    cluster_counts = (
        filtered_df["Cluster"]
        .value_counts()
        .sort_index()
        .rename_axis("Cluster")
        .reset_index(name="Customers")
    )
    fig_cluster = px.pie(
        cluster_counts,
        names="Cluster",
        values="Customers",
        hole=0.48,
        title="Customer Distribution by Cluster"
    )
    st.plotly_chart(fig_cluster, use_container_width=True)

with right:
    churn_counts = (
        filtered_df["Churn"]
        .value_counts()
        .rename_axis("Churn")
        .reset_index(name="Customers")
    )
    fig_churn = px.bar(
        churn_counts,
        x="Churn",
        y="Customers",
        color="Churn",
        text="Customers",
        title="Customer Distribution by Churn Status"
    )
    fig_churn.update_layout(showlegend=False)
    st.plotly_chart(fig_churn, use_container_width=True)

# =====================================================
# EXPLORATORY DATA ANALYSIS
# =====================================================
st.markdown("---")
st.header("3. Exploratory Data Analysis")

eda_left, eda_right = st.columns(2)

with eda_left:
    if "tenure" in filtered_df.columns:
        fig_tenure = px.histogram(
            filtered_df,
            x="tenure",
            nbins=30,
            title="Distribution of Customer Tenure",
            labels={"tenure": "Tenure (Months)"}
        )
        st.plotly_chart(fig_tenure, use_container_width=True)

with eda_right:
    if "MonthlyCharges" in filtered_df.columns:
        fig_monthly = px.histogram(
            filtered_df,
            x="MonthlyCharges",
            nbins=30,
            title="Distribution of Monthly Charges"
        )
        st.plotly_chart(fig_monthly, use_container_width=True)

if "Contract" in filtered_df.columns:
    contract_counts = (
        filtered_df["Contract"]
        .value_counts()
        .rename_axis("Contract")
        .reset_index(name="Customers")
    )
    fig_contract = px.bar(
        contract_counts,
        x="Contract",
        y="Customers",
        color="Contract",
        text="Customers",
        title="Customer Distribution by Contract Type"
    )
    fig_contract.update_layout(showlegend=False)
    st.plotly_chart(fig_contract, use_container_width=True)

# =====================================================
# CLUSTER PROFILING
# =====================================================
st.markdown("---")
st.header("4. Cluster Profiling")
st.write(
    "Bagian ini membandingkan karakteristik numerik pelanggan pada setiap cluster. "
    "Nilai yang ditampilkan merupakan rata-rata dari data yang sedang terpilih."
)

numeric_profile_columns = [
    col for col in ["tenure", "MonthlyCharges", "TotalCharges"]
    if col in filtered_df.columns
]

if numeric_profile_columns:
    profile = (
        filtered_df.groupby("Cluster")[numeric_profile_columns]
        .mean()
        .round(2)
        .reset_index()
    )
    st.subheader("Average Customer Characteristics")
    st.dataframe(profile, use_container_width=True, hide_index=True)

    selected_metric = st.selectbox(
        "Pilih variabel untuk dibandingkan",
        options=numeric_profile_columns
    )
    fig_profile = px.bar(
        profile,
        x="Cluster",
        y=selected_metric,
        color="Cluster",
        text_auto=".2f",
        title=f"Average {selected_metric} by Cluster"
    )
    st.plotly_chart(fig_profile, use_container_width=True)

# Tabel ringkasan dari output notebook
st.subheader("Cluster Summary")
st.dataframe(cluster_summary, use_container_width=True, hide_index=True)

# =====================================================
# CHURN ANALYSIS BY CLUSTER
# =====================================================
st.markdown("---")
st.header("5. Churn Analysis by Cluster")

churn_by_cluster = (
    filtered_df.groupby("Cluster")["Churn"]
    .apply(lambda values: values.eq("Yes").mean() * 100)
    .reset_index(name="Churn Rate (%)")
)

fig_churn_cluster = px.bar(
    churn_by_cluster,
    x="Cluster",
    y="Churn Rate (%)",
    color="Cluster",
    text_auto=".2f",
    title="Churn Rate by Cluster"
)
fig_churn_cluster.update_layout(yaxis_title="Churn Rate (%)")
st.plotly_chart(fig_churn_cluster, use_container_width=True)

# =====================================================
# CATEGORICAL PROFILE
# =====================================================
st.markdown("---")
st.header("6. Categorical Characteristics by Cluster")

categorical_candidates = [
    col for col in [
        "gender", "Partner", "Dependents", "PhoneService",
        "InternetService", "OnlineSecurity", "OnlineBackup",
        "DeviceProtection", "TechSupport", "StreamingTV",
        "StreamingMovies", "Contract", "PaperlessBilling",
        "PaymentMethod", "SeniorCitizen"
    ]
    if col in filtered_df.columns
]

if categorical_candidates:
    selected_category = st.selectbox(
        "Pilih variabel kategorik",
        options=categorical_candidates
    )

    categorical_profile = pd.crosstab(
        filtered_df["Cluster"],
        filtered_df[selected_category],
        normalize="index"
    ).mul(100).round(2)

    st.write("Persentase kategori pada setiap cluster (%)")
    st.dataframe(categorical_profile, use_container_width=True)

    categorical_long = (
        categorical_profile
        .reset_index()
        .melt(id_vars="Cluster", var_name=selected_category, value_name="Percentage")
    )
    fig_category = px.bar(
        categorical_long,
        x="Cluster",
        y="Percentage",
        color=selected_category,
        barmode="stack",
        title=f"{selected_category} Composition by Cluster"
    )
    st.plotly_chart(fig_category, use_container_width=True)

# =====================================================
# CUSTOMER EXPLORER & DOWNLOAD
# =====================================================
st.markdown("---")
st.header("7. Customer Explorer")
st.write("Lihat data pelanggan berdasarkan filter yang dipilih.")

st.dataframe(filtered_df, use_container_width=True, hide_index=True)

csv_data = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Filtered Customer Data",
    data=csv_data,
    file_name="filtered_customer_segmentation.csv",
    mime="text/csv"
)

st.markdown("---")
st.caption("Telco Customer Segmentation | K-Means Clustering | Streamlit")
