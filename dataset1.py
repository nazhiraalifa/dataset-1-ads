import os
import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ==============================================================================
# KONFIGURASI HALAMAN & STYLE
# ==============================================================================
st.set_page_config(
    page_title="Retail Grocery Analytics — Complete Journey",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sedikit sentuhan CSS agar kartu & KPI terlihat rapi dan modern
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }
        div[data-testid="stMetric"] {
            background-color: #ffffff;
            border: 1px solid #e6e9ef;
            border-radius: 10px;
            padding: 14px 18px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        }
        .prediction-card {
            background: linear-gradient(135deg, #f4faf6 0%, #ffffff 100%);
            border: 1px solid #cde5d5;
            border-left: 5px solid #1b7837;
            border-radius: 10px;
            padding: 18px 22px;
            margin-bottom: 1rem;
        }
        .prediction-card h3 {
            margin: 0 0 6px 0;
            color: #145a28;
        }
        .prediction-card p {
            margin: 4px 0;
            color: #2f3e46;
            font-size: 0.95rem;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# Palet warna konsisten antar grafik
SEGMENT_COLORS = [
    "#1b7837",  # Hijau tua
    "#2b8cbe",  # Biru laut
    "#e69f00",  # Amber
    "#d95f02",  # Oranye terakota
    "#7570b3",  # Ungu lembut
    "#66a61e"   # Hijau zaitun
]

GREEN_CREAM_SCALE = [
    [0.0, "#f7f4e9"],
    [0.35, "#d9f0d3"],
    [0.7, "#5aae61"],
    [1.0, "#1b7837"]
]

def style_plotly(fig, height=400, margin=None):
    """Menerapkan tema transparan agar grafik menyatu mulus dengan kartu putih."""
    if margin is None:
        margin = dict(l=20, r=20, t=45, b=20)
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=margin,
        font=dict(family="Inter, sans-serif", size=12, color="#1f2937"),
        hoverlabel=dict(bgcolor="white", font_size=12, font_family="Inter, sans-serif")
    )
    fig.update_xaxes(showgrid=True, gridcolor="rgba(0,0,0,0.06)", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="rgba(0,0,0,0.06)", zeroline=False)
    return fig


# ==============================================================================
# DATA & MODEL LOADER
# ==============================================================================
def resolve_data_dir():
    """Mencari folder output_artifacts secara otomatis."""
    candidates = [
        "./output_artifacts",
        ".",
        "./data",
        "/content/drive/MyDrive/Dataset 1/output_artifacts"
    ]
    for path in candidates:
        if os.path.exists(os.path.join(path, "clean_households_clustered.csv")):
            return path
    return "./output_artifacts"


@st.cache_data(show_spinner="Memuat dataset analitik...")
def load_datasets(data_dir):
    hh = pd.read_csv(os.path.join(data_dir, "clean_households_clustered.csv"))
    weekly = pd.read_csv(os.path.join(data_dir, "weekly_trends.csv"))
    prod_mix = pd.read_csv(os.path.join(data_dir, "segment_product_mix.csv"))
    camp_mat = pd.read_csv(os.path.join(data_dir, "segment_campaign_matrix.csv"))

    hh["household_id"] = hh["household_id"].astype(str)
    for col in ["age", "income", "household_comp", "dominant_dept", "segment_name"]:
        if col in hh.columns:
            hh[col] = hh[col].fillna("Unknown").astype(str)

    return hh, weekly, prod_mix, camp_mat


@st.cache_resource(show_spinner=False)
def load_models(data_dir):
    scaler_path = os.path.join(data_dir, "scaler.pkl")
    kproto_path = os.path.join(data_dir, "kproto_model.pkl")
    meta_path = os.path.join(data_dir, "simulator_meta.pkl")

    scaler = joblib.load(scaler_path) if os.path.exists(scaler_path) else None
    kproto = joblib.load(kproto_path) if os.path.exists(kproto_path) else None
    meta = joblib.load(meta_path) if os.path.exists(meta_path) else None
    return scaler, kproto, meta


def get_best_campaign_for_segment(camp_mat, segment_name):
    sub = camp_mat[camp_mat["segment_name"] == segment_name]
    if sub.empty:
        return "Type A", 0.0
    best_row = sub.sort_values("redemption_rate", ascending=False).iloc[0]
    return str(best_row["campaign_type"]), float(best_row["redemption_rate"])


# ==============================================================================
# SIDEBAR: NAVIGASI & FILTER GLOBAL
# ==============================================================================
st.sidebar.title("🛒 Retail Analytics")
st.sidebar.caption("Complete Journey — Final Project ADS")

default_dir = resolve_data_dir()
with st.sidebar.expander("⚙️ Lokasi File Artefak", expanded=False):
    data_dir = st.text_input("Path Folder CSV & PKL", value=default_dir)

try:
    hh_df, weekly_df, prod_mix_df, camp_mat_df = load_datasets(data_dir)
    scaler_model, kproto_model, sim_meta = load_models(data_dir)
except FileNotFoundError as e:
    st.error(
        f"File artefak tidak ditemukan di `{data_dir}`. "
        "Pastikan file `clean_households_clustered.csv`, `weekly_trends.csv`, "
        "`segment_product_mix.csv`, dan `segment_campaign_matrix.csv` berada di folder tersebut."
    )
    st.stop()

st.sidebar.divider()
page = st.sidebar.radio(
    "Navigasi Halaman",
    [
        "1. Executive Overview",
        "2. Segment Explorer & Product Mix",
        "3. Campaign & Coupon Deep-Dive",
        "4. What-If Targeting & Household Simulator"
    ]
)

st.sidebar.divider()
st.sidebar.subheader("Filter Global")

all_segments = sorted(hh_df["segment_name"].unique().tolist())
selected_segments = st.sidebar.multiselect(
    "Pilih Segmen Pelanggan",
    options=all_segments,
    default=all_segments
)

all_camp_types = sorted(camp_mat_df["campaign_type"].dropna().unique().tolist())
selected_camp_types = st.sidebar.multiselect(
    "Pilih Tipe Kampanye",
    options=all_camp_types,
    default=all_camp_types
)

if not selected_segments:
    st.warning("Pilih minimal satu segmen pelanggan pada Filter Global di sidebar.")
    st.stop()

# Data terfilter global
hh_filt = hh_df[hh_df["segment_name"].isin(selected_segments)].copy()
prod_filt = prod_mix_df[prod_mix_df["segment_name"].isin(selected_segments)].copy()
camp_filt = camp_mat_df[
    (camp_mat_df["segment_name"].isin(selected_segments)) &
    (camp_mat_df["campaign_type"].isin(selected_camp_types))
].copy()

# Map warna tetap per segmen
seg_color_map = {
    seg: SEGMENT_COLORS[i % len(SEGMENT_COLORS)]
    for i, seg in enumerate(all_segments)
}


# ==============================================================================
# HALAMAN 1 — EXECUTIVE OVERVIEW
# ==============================================================================
if page == "1. Executive Overview":
    st.title("📊 Executive Overview")
    st.caption("Ringkasan performa penjualan ritel, tren mingguan, dan kontribusi omzet antar segmen pelanggan.")

    # Hitung baseline keseluruhan untuk indikator delta
    base_sales = hh_df["monetary"].sum()
    base_hh = hh_df["household_id"].nunique()
    base_disc = hh_df["total_discount"].sum() / (hh_df["monetary"].sum() + hh_df["total_discount"].sum())
    base_red_rate = hh_df["redemption_rate"].mean()

    filt_sales = hh_filt["monetary"].sum()
    filt_hh = hh_filt["household_id"].nunique()
    filt_disc = hh_filt["total_discount"].sum() / max(hh_filt["monetary"].sum() + hh_filt["total_discount"].sum(), 1e-9)
    filt_red_rate = hh_filt["redemption_rate"].mean()

    # Delta: jika semua segmen dipilih, bandingkan paruh kedua vs paruh pertama tren mingguan untuk sales;
    # jika sebagian segmen dipilih, tampilkan selisih terhadap baseline keseluruhan.
    is_all_selected = len(selected_segments) == len(all_segments)
    if is_all_selected and len(weekly_df) >= 4:
        mid = len(weekly_df) // 2
        h1_sales = weekly_df.iloc[:mid]["total_sales"].sum()
        h2_sales = weekly_df.iloc[mid:]["total_sales"].sum()
        sales_delta = f"{((h2_sales - h1_sales) / max(h1_sales, 1e-9)) * 100:+.1f}% (H2 vs H1)"
        hh_delta = f"{hh_df['is_redeemer'].mean() * 100:.1f}% Redeemer"
        disc_delta = f"Avg Basket ${hh_df['avg_basket_value'].mean():.2f}"
        red_delta = f"{hh_df['n_coupons_redeemed'].sum():,} Kupon Ditebus"
    else:
        sales_delta = f"{(filt_sales / max(base_sales, 1e-9)) * 100:.1f}% dari Total"
        hh_delta = f"{(filt_hh / max(base_hh, 1e-9)) * 100:.1f}% dari Total HH"
        disc_delta = f"{(filt_disc - base_disc) * 100:+.2f} pp vs All"
        red_delta = f"{(filt_red_rate - base_red_rate) * 100:+.2f} pp vs All"

    # 4 KPI Cards sejajar
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Penjualan", f"${filt_sales:,.0f}", delta=sales_delta)
    k2.metric("Rumah Tangga Aktif", f"{filt_hh:,}", delta=hh_delta)
    k3.metric("Rasio Diskon", f"{filt_disc * 100:.2f}%", delta=disc_delta, delta_color="off")
    k4.metric("Avg Redemption Rate", f"{filt_red_rate * 100:.2f}%", delta=red_delta)

    st.write("")

    # Grid 2 kolom: Tren Mingguan (kiri lebar) & Donut Omzet (kanan)
    col_left, col_right = st.columns([1.45, 1])

    with col_left:
        with st.container(border=True):
            st.subheader("Tren Penjualan Mingguan")
            metric_choice = st.radio(
                "Metrik Tren",
                ["total_sales", "total_baskets", "active_households"],
                format_func=lambda x: {
                    "total_sales": "Total Penjualan ($)",
                    "total_baskets": "Jumlah Keranjang",
                    "active_households": "Rumah Tangga Aktif"
                }[x],
                horizontal=True,
                label_visibility="collapsed"
            )

            fig_trend = go.Figure()
            fig_trend.add_trace(
                go.Scatter(
                    x=weekly_df["week"],
                    y=weekly_df[metric_choice],
                    mode="lines",
                    fill="tozeroy",
                    line=dict(color="#1b7837", width=2.5),
                    fillcolor="rgba(27, 120, 55, 0.14)",
                    hovertemplate="<b>Minggu %{x}</b><br>Nilai: %{y:,.2f}<extra></extra>"
                )
            )
            fig_trend.update_layout(
                xaxis=dict(
                    title="Minggu ke-",
                    rangeslider=dict(visible=True, thickness=0.08)
                ),
                yaxis=dict(title=metric_choice.replace("_", " ").title())
            )
            style_plotly(fig_trend, height=390)
            st.plotly_chart(fig_trend, use_container_width=True)
            st.caption("Geser range slider di bawah sumbu X untuk melakukan zoom per kuartal (misal 13 minggu).")

    with col_right:
        with st.container(border=True):
            st.subheader("Kontribusi Omzet per Segmen")
            seg_rev = (
                hh_filt.groupby("segment_name", as_index=False)
                .agg(
                    total_sales=("monetary", "sum"),
                    n_households=("household_id", "count"),
                    avg_basket=("avg_basket_value", "mean")
                )
                .sort_values("total_sales", ascending=False)
            )

            fig_donut = px.pie(
                seg_rev,
                names="segment_name",
                values="total_sales",
                hole=0.55,
                color="segment_name",
                color_discrete_map=seg_color_map,
                custom_data=["n_households", "avg_basket"]
            )
            fig_donut.update_traces(
                textposition="inside",
                textinfo="percent",
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Omzet: $%{value:,.0f} (%{percent})<br>"
                    "Rumah Tangga: %{customdata[0][0]:,}<br>"
                    "Avg Basket: $%{customdata[0][1]:,.2f}"
                    "<extra></extra>"
                )
            )
            fig_donut.update_layout(
                legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5)
            )
            style_plotly(fig_donut, height=415)
            fig_donut.update_layout(
                legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5)
            )
            style_plotly(fig_donut, height=415)
            fig_donut.update_layout(
                legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5)
            )
            style_plotly(fig_donut, height=415)
            donut_event = st.plotly_chart(
                fig_donut,
                use_container_width=True,
                on_select="rerun",
                key="overview_donut"
            )
            st.caption("Klik irisan donut untuk memfilter tabel ringkasan di bawah, atau klik legend untuk isolasi segmen.")

    # Tabel Ringkasan Segmen (reaktif terhadap klik di Donut Chart)
    clicked_segments = []
    if donut_event and donut_event.get("selection", {}).get("points"):
        for pt in donut_event["selection"]["points"]:
            lbl = pt.get("label")
            if lbl:
                clicked_segments.append(lbl)

    table_source = hh_filt[hh_filt["segment_name"].isin(clicked_segments)] if clicked_segments else hh_filt

    with st.container(border=True):
        header_txt = (
            f"Ringkasan Metrik Segmen — Terpilih: {', '.join(clicked_segments)}"
            if clicked_segments else "Ringkasan Metrik per Segmen"
        )
        st.subheader(header_txt)
        summary_tbl = (
            table_source.groupby("segment_name", as_index=False)
            .agg(
                Households=("household_id", "count"),
                Total_Sales=("monetary", "sum"),
                Median_Monetary=("monetary", "median"),
                Median_Freq=("frequency", "median"),
                Median_Recency=("recency_days", "median"),
                Avg_Basket=("avg_basket_value", "mean"),
                Avg_Disc_Ratio=("disc_ratio", "mean"),
                Redeemer_Pct=("is_redeemer", "mean")
            )
        )
        summary_tbl["Avg_Disc_Ratio"] = summary_tbl["Avg_Disc_Ratio"] * 100
        summary_tbl["Redeemer_Pct"] = summary_tbl["Redeemer_Pct"] * 100

        st.dataframe(
            summary_tbl,
            use_container_width=True,
            hide_index=True,
            column_config={
                "segment_name": "Segmen",
                "Total_Sales": st.column_config.NumberColumn("Total Sales", format="$%,.0f"),
                "Median_Monetary": st.column_config.NumberColumn("Med. Monetary", format="$%,.0f"),
                "Avg_Basket": st.column_config.NumberColumn("Avg Basket", format="$%.2f"),
                "Avg_Disc_Ratio": st.column_config.NumberColumn("Avg Diskon (%)", format="%.2f%%"),
                "Redeemer_Pct": st.column_config.NumberColumn("Redeemer (%)", format="%.1f%%")
            }
        )


# ==============================================================================
# HALAMAN 2 — SEGMENT EXPLORER & PRODUCT MIX
# ==============================================================================
elif page == "2. Segment Explorer & Product Mix":
    st.title("🧭 Segment Explorer & Product Mix")
    st.caption("Eksplorasi distribusi klaster dalam ruang PCA/RFM, perbandingan head-to-head antar segmen, dan preferensi produk.")

    axis_options = {
        "pca_1": "PCA 1",
        "pca_2": "PCA 2",
        "pca_3": "PCA 3",
        "recency_days": "Recency (Hari)",
        "frequency": "Frequency (Baskets)",
        "monetary": "Monetary ($)",
        "avg_basket_value": "Avg Basket Value ($)",
        "disc_ratio": "Rasio Diskon",
        "redemption_rate": "Redemption Rate",
        "private_brand_ratio": "Private Brand Ratio"
    }
    available_axes = [k for k in axis_options if k in hh_filt.columns]

    # Baris 1: Scatter Plot 2D/3D + Radar Chart
    col_sc, col_rad = st.columns([1.3, 1])

    with col_sc:
        with st.container(border=True):
            st.subheader("Scatter Plot Klaster (2D / 3D)")
            c1, c2, c3, c4 = st.columns([1, 1, 1, 0.9])
            x_axis = c1.selectbox("Sumbu X", available_axes, index=0, format_func=lambda k: axis_options[k])
            y_axis = c2.selectbox("Sumbu Y", available_axes, index=min(1, len(available_axes)-1), format_func=lambda k: axis_options[k])
            z_axis = c3.selectbox("Sumbu Z (3D)", available_axes, index=min(2, len(available_axes)-1), format_func=lambda k: axis_options[k])
            mode_dim = c4.radio("Dimensi", ["2D", "3D"], horizontal=True)

            if mode_dim == "2D":
                fig_sc = px.scatter(
                    hh_filt,
                    x=x_axis,
                    y=y_axis,
                    color="segment_name",
                    color_discrete_map=seg_color_map,
                    hover_name="household_id",
                    hover_data={
                        "segment_name": True,
                        "monetary": ":$,.0f",
                        "frequency": ":,",
                        "avg_basket_value": ":$.2f",
                        "disc_ratio": ":.1%"
                    },
                    opacity=0.75
                )
                fig_sc.update_layout(
                    xaxis_title=axis_options[x_axis],
                    yaxis_title=axis_options[y_axis],
                    legend_title="Segmen"
                )
                style_plotly(fig_sc, height=430)
                sc_event = st.plotly_chart(
                    fig_sc,
                    use_container_width=True,
                    on_select="rerun",
                    key="explorer_scatter_2d"
                )
            else:
                fig_sc = px.scatter_3d(
                    hh_filt,
                    x=x_axis,
                    y=y_axis,
                    z=z_axis,
                    color="segment_name",
                    color_discrete_map=seg_color_map,
                    hover_name="household_id",
                    hover_data={"monetary": ":$,.0f", "frequency": ":,"},
                    opacity=0.75
                )
                fig_sc.update_traces(marker=dict(size=4))
                fig_sc.update_layout(
                    scene=dict(
                        xaxis_title=axis_options[x_axis],
                        yaxis_title=axis_options[y_axis],
                        zaxis_title=axis_options[z_axis],
                        bgcolor="rgba(0,0,0,0)"
                    ),
                    legend_title="Segmen"
                )
                style_plotly(fig_sc, height=430)
                sc_event = None
                st.plotly_chart(fig_sc, use_container_width=True)

    with col_rad:
        with st.container(border=True):
            st.subheader("Radar Chart: Komparasi Head-to-Head")
            r1, r2 = st.columns(2)
            seg_a = r1.selectbox("Segmen A", all_segments, index=0, key="radar_a")
            default_b = 1 if len(all_segments) > 1 else 0
            seg_b = r2.selectbox("Segmen B", all_segments, index=default_b, key="radar_b")

            radar_metrics = [
                "monetary", "frequency", "avg_basket_value",
                "disc_ratio", "redemption_rate", "private_brand_ratio"
            ]
            radar_labels = [
                "Monetary", "Frequency", "Avg Basket",
                "Disc Ratio", "Redemption Rate", "Private Brand"
            ]

            # Normalisasi 0-100 berdasarkan mean per segmen pada seluruh data agar skala adil
            seg_means = hh_df.groupby("segment_name")[radar_metrics].mean()
            min_vals = seg_means.min()
            max_vals = seg_means.max()
            denom = (max_vals - min_vals).replace(0, 1)
            seg_norm = ((seg_means - min_vals) / denom) * 100

            fig_radar = go.Figure()
            for seg_choice in [seg_a, seg_b]:
                vals = seg_norm.loc[seg_choice, radar_metrics].tolist()
                raw_vals = seg_means.loc[seg_choice, radar_metrics].tolist()
                fig_radar.add_trace(
                    go.Scatterpolar(
                        r=vals + [vals[0]],
                        theta=radar_labels + [radar_labels[0]],
                        fill="toself",
                        name=seg_choice,
                        line=dict(color=seg_color_map.get(seg_choice, "#1b7837"), width=2.5),
                        opacity=0.65,
                        customdata=raw_vals + [raw_vals[0]],
                        hovertemplate="<b>%{theta}</b><br>Skor Relatif: %{r:.1f}/100<br>Nilai Aktual: %{customdata:.3f}<extra></extra>"
                    )
                )

            fig_radar.update_layout(
                polar=dict(
                    bgcolor="rgba(0,0,0,0)",
                    radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(0,0,0,0.08)")
                ),
                legend=dict(orientation="h", yanchor="bottom", y=-0.18, xanchor="center", x=0.5)
            )
            style_plotly(fig_radar, height=430)
            st.plotly_chart(fig_radar, use_container_width=True)

    # Jika ada titik yang dipilih di Scatter 2D, tampilkan tabel household terpilih
    if sc_event and sc_event.get("selection", {}).get("points"):
        selected_ids = [
            str(pt["hovertext"]) for pt in sc_event["selection"]["points"] if pt.get("hovertext")
        ]
        if selected_ids:
            with st.container(border=True):
                st.subheader(f"Detail Rumah Tangga Terpilih dari Scatter ({len(selected_ids)} HH)")
                cols_show = [
                    c for c in [
                        "household_id", "segment_name", "monetary", "frequency",
                        "recency_days", "avg_basket_value", "disc_ratio", "age", "income", "dominant_dept"
                    ] if c in hh_filt.columns
                ]
                st.dataframe(
                    hh_filt[hh_filt["household_id"].isin(selected_ids)][cols_show],
                    use_container_width=True,
                    hide_index=True
                )

    # Baris 2: Horizontal Stacked Bar — Departemen & Private vs National Brand
    col_dept, col_brand = st.columns([1.35, 1])

    with col_dept:
        with st.container(border=True):
            st.subheader("Komposisi Departemen per Segmen")
            top_n_dept = (
                prod_filt.groupby("department")["total_sales"]
                .sum()
                .sort_values(ascending=False)
                .head(6)
                .index.tolist()
            )
            dept_grouped = prod_filt.copy()
            dept_grouped["dept_group"] = np.where(
                dept_grouped["department"].isin(top_n_dept),
                dept_grouped["department"],
                "OTHERS"
            )
            dept_agg = (
                dept_grouped.groupby(["segment_name", "dept_group"], as_index=False)["sales_share"]
                .sum()
            )
            dept_agg["sales_share_pct"] = dept_agg["sales_share"] * 100

            fig_dept = px.bar(
                dept_agg,
                y="segment_name",
                x="sales_share_pct",
                color="dept_group",
                orientation="h",
                barmode="stack",
                color_discrete_sequence=px.colors.qualitative.Set2,
                labels={"sales_share_pct": "Proporsi Penjualan (%)", "segment_name": "", "dept_group": "Departemen"}
            )
            fig_dept.update_traces(
                hovertemplate="<b>%{y}</b><br>Departemen: %{fullData.name}<br>Porsi: %{x:.1f}%<extra></extra>"
            )
            fig_dept.update_layout(
                xaxis=dict(range=[0, 100]),
                legend=dict(orientation="h", yanchor="bottom", y=-0.28, xanchor="center", x=0.5)
            )
            style_plotly(fig_dept, height=370)
            st.plotly_chart(fig_dept, use_container_width=True)

    with col_brand:
        with st.container(border=True):
            st.subheader("Private vs National Brand per Segmen")
            brand_seg = (
                hh_filt.groupby("segment_name", as_index=False)["private_brand_ratio"]
                .mean()
            )
            brand_seg["Private Brand"] = brand_seg["private_brand_ratio"] * 100
            brand_seg["National Brand"] = (1 - brand_seg["private_brand_ratio"]) * 100

            brand_melt = brand_seg.melt(
                id_vars="segment_name",
                value_vars=["Private Brand", "National Brand"],
                var_name="Tipe Brand",
                value_name="Proporsi (%)"
            )

            fig_brand = px.bar(
                brand_melt,
                y="segment_name",
                x="Proporsi (%)",
                color="Tipe Brand",
                orientation="h",
                barmode="stack",
                color_discrete_map={"Private Brand": "#1b7837", "National Brand": "#a6bddb"},
                labels={"segment_name": ""}
            )
            fig_brand.update_traces(
                texttemplate="%{x:.1f}%",
                textposition="inside",
                hovertemplate="<b>%{y}</b><br>%{fullData.name}: %{x:.1f}%<extra></extra>"
            )
            fig_brand.update_layout(
                xaxis=dict(range=[0, 100]),
                legend=dict(orientation="h", yanchor="bottom", y=-0.28, xanchor="center", x=0.5)
            )
            style_plotly(fig_brand, height=370)
            st.plotly_chart(fig_brand, use_container_width=True)


# ==============================================================================
# HALAMAN 3 — CAMPAIGN & COUPON DEEP-DIVE
# ==============================================================================
elif page == "3. Campaign & Coupon Deep-Dive":
    st.title("🎯 Campaign & Coupon Deep-Dive")
    st.caption("Evaluasi efektivitas kampanye per segmen, hubungan diskon terhadap ukuran keranjang, dan ekspor target audiens.")

    col_hm, col_tr = st.columns([1.05, 1.15])

    with col_hm:
        with st.container(border=True):
            st.subheader("Heatmap Efektivitas: Segmen × Campaign Type")
            if camp_filt.empty:
                st.info("Tidak ada data kampanye untuk kombinasi filter saat ini.")
            else:
                pivot_hm = camp_filt.pivot(
                    index="segment_name",
                    columns="campaign_type",
                    values="redemption_rate"
                ).fillna(0) * 100

                z_vals = pivot_hm.values
                text_vals = [[f"{v:.2f}%" for v in row] for row in z_vals]

                fig_hm = go.Figure(
                    data=go.Heatmap(
                        z=z_vals,
                        x=pivot_hm.columns.tolist(),
                        y=pivot_hm.index.tolist(),
                        text=text_vals,
                        texttemplate="%{text}",
                        textfont={"size": 13},
                        colorscale=GREEN_CREAM_SCALE,
                        colorbar=dict(title="Redemption (%)"),
                        hovertemplate="Segmen: <b>%{y}</b><br>Tipe Kampanye: <b>%{x}</b><br>Redemption Rate: <b>%{z:.2f}%</b><extra></extra>"
                    )
                )
                fig_hm.update_layout(
                    xaxis_title="Tipe Kampanye",
                    yaxis_title=""
                )
                style_plotly(fig_hm, height=400)
                st.plotly_chart(fig_hm, use_container_width=True)

    with col_tr:
        with st.container(border=True):
            st.subheader("Rasio Diskon vs Avg Basket Value (+ Garis Tren)")
            fig_disc = px.scatter(
                hh_filt,
                x="disc_ratio",
                y="avg_basket_value",
                color="segment_name",
                color_discrete_map=seg_color_map,
                hover_name="household_id",
                hover_data={"monetary": ":$,.0f", "frequency": ":,", "redeem_prob": ":.1%"} if "redeem_prob" in hh_filt.columns else {"monetary": ":$,.0f"},
                opacity=0.68,
                labels={"disc_ratio": "Rasio Diskon", "avg_basket_value": "Avg Basket Value ($)", "segment_name": "Segmen"}
            )

            # Hitung garis tren linear (OLS) menggunakan NumPy agar bebas ketergantungan statsmodels di runtime
            valid_xy = hh_filt[["disc_ratio", "avg_basket_value"]].dropna()
            if len(valid_xy) >= 2:
                slope, intercept = np.polyfit(valid_xy["disc_ratio"], valid_xy["avg_basket_value"], 1)
                x_line = np.linspace(valid_xy["disc_ratio"].min(), valid_xy["disc_ratio"].max(), 50)
                y_line = slope * x_line + intercept
                corr_r = valid_xy["disc_ratio"].corr(valid_xy["avg_basket_value"])
                fig_disc.add_trace(
                    go.Scatter(
                        x=x_line,
                        y=y_line,
                        mode="lines",
                        name=f"Garis Tren (r = {corr_r:.2f})",
                        line=dict(color="#1f2937", width=2.2, dash="dash"),
                        hovertemplate="Tren Linear<br>Diskon: %{x:.2%}<br>Estimasi Basket: $%{y:.2f}<extra></extra>"
                    )
                )

            fig_disc.update_xaxes(tickformat=".0%")
            style_plotly(fig_disc, height=400)
            disc_event = st.plotly_chart(
                fig_disc,
                use_container_width=True,
                on_select="rerun",
                key="campaign_scatter"
            )

    # Ekspor Daftar Target Household_ID Siap Kirim Kampanye
    with st.container(border=True):
        st.subheader("📤 Ekspor Daftar Target Kampanye (`household_id`)")

        c_exp1, c_exp2, c_exp3 = st.columns([1.4, 1, 1])
        export_segs = c_exp1.multiselect(
            "Filter Segmen Target",
            options=all_segments,
            default=selected_segments,
            key="export_segs"
        )

        min_prob = 0.0
        if "redeem_prob" in hh_df.columns:
            min_prob = c_exp2.slider("Minimal Probabilitas Redeem", 0.0, 1.0, 0.25, 0.05)

        only_non_hibernating = c_exp3.checkbox("Prioritaskan Recency <= 60 hari", value=False)

        target_df = hh_df[hh_df["segment_name"].isin(export_segs)].copy()
        if "redeem_prob" in target_df.columns:
            target_df = target_df[target_df["redeem_prob"] >= min_prob]
        if only_non_hibernating:
            target_df = target_df[target_df["recency_days"] <= 60]

        # Jika user memilih titik di scatter plot di atas, persempit ke titik tersebut
        if disc_event and disc_event.get("selection", {}).get("points"):
            picked_ids = [
                str(pt["hovertext"]) for pt in disc_event["selection"]["points"] if pt.get("hovertext")
            ]
            if picked_ids:
                target_df = target_df[target_df["household_id"].isin(picked_ids)]
                st.caption(f"Menampilkan {len(target_df)} rumah tangga hasil seleksi langsung dari grafik scatter.")

        # Tambahkan rekomendasi campaign_type per household berdasarkan segmennya
        best_camp_map = {
            seg: get_best_campaign_for_segment(camp_mat_df, seg)[0]
            for seg in all_segments
        }
        target_df["recommended_campaign"] = target_df["segment_name"].map(best_camp_map)

        export_cols = [
            c for c in [
                "household_id", "segment_name", "recommended_campaign",
                "redeem_prob", "monetary", "frequency", "recency_days",
                "avg_basket_value", "disc_ratio", "age", "income"
            ] if c in target_df.columns
        ]
        target_export = target_df[export_cols].sort_values(
            by="redeem_prob" if "redeem_prob" in export_cols else "monetary",
            ascending=False
        )

        col_info, col_dl = st.columns([2, 1])
        col_info.markdown(f"**Total audiens siap kirim:** `{len(target_export):,}` rumah tangga")
        csv_bytes = target_export.to_csv(index=False).encode("utf-8")
        col_dl.download_button(
            label="⬇️ Download Daftar Target (.csv)",
            data=csv_bytes,
            file_name="target_households_campaign.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.dataframe(target_export.head(100), use_container_width=True, hide_index=True)


# ==============================================================================
# HALAMAN 4 — WHAT-IF TARGETING & HOUSEHOLD SIMULATOR
# ==============================================================================
elif page == "4. What-If Targeting & Household Simulator":
    st.title("🧪 What-If Targeting & Household Simulator")
    st.caption("Simulasikan prediksi segmen untuk profil pelanggan tertentu dan bandingkan efisiensi strategi Targeted vs Mass Blast.")

    tab_lookup, tab_sim = st.tabs(["Household Lookup & Scoring", "Targeting Simulator"])

    # --------------------------------------------------------------------------
    # TAB 1: HOUSEHOLD LOOKUP & SCORING
    # --------------------------------------------------------------------------
    with tab_lookup:
        mode_input = st.radio(
            "Mode Input Pelanggan",
            ["Pilih Household Eksisting", "Simulasi Manual (What-If Slider)"],
            horizontal=True
        )

        col_in, col_out = st.columns([1.15, 1])

        if mode_input == "Pilih Household Eksisting":
            with col_in:
                with st.container(border=True):
                    st.subheader("Cari `household_id`")
                    hh_list = hh_df["household_id"].tolist()
                    selected_hh_id = st.selectbox("Pilih Household ID", hh_list, index=0)
                    row = hh_df[hh_df["household_id"] == selected_hh_id].iloc[0]

                    m1, m2 = st.columns(2)
                    m1.metric("Recency", f"{int(row['recency_days'])} hari")
                    m2.metric("Frequency", f"{int(row['frequency'])} baskets")
                    m3, m4 = st.columns(2)
                    m3.metric("Monetary", f"${row['monetary']:,.2f}")
                    m4.metric("Disc Ratio", f"{row['disc_ratio'] * 100:.1f}%")

                    st.caption(
                        f"Demografi: Usia `{row.get('age', 'Unknown')}` | Income `{row.get('income', 'Unknown')}` | "
                        f"Komposisi `{row.get('household_comp', 'Unknown')}` | Dept Dominan `{row.get('dominant_dept', 'UNKNOWN')}`"
                    )

            pred_segment = row["segment_name"]
            pred_prob = float(row["redeem_prob"]) if "redeem_prob" in row else float(row["redemption_rate"])
            rec_camp, rec_rate = get_best_campaign_for_segment(camp_mat_df, pred_segment)

        else:
            with col_in:
                with st.container(border=True):
                    st.subheader("Geser Profil Pelanggan (What-If)")
                    in_recency = st.slider(
                        "Recency (Hari sejak belanja terakhir)",
                        min_value=0,
                        max_value=int(max(hh_df["recency_days"].max(), 365)),
                        value=int(hh_df["recency_days"].median())
                    )
                    in_freq = st.slider(
                        "Frequency (Jumlah kunjungan / baskets)",
                        min_value=1,
                        max_value=int(max(hh_df["frequency"].quantile(0.98), 100)),
                        value=int(hh_df["frequency"].median())
                    )
                    in_monetary = st.slider(
                        "Monetary (Total nilai belanja $)",
                        min_value=10.0,
                        max_value=float(round(hh_df["monetary"].quantile(0.98), 0)),
                        value=float(round(hh_df["monetary"].median(), 0)),
                        step=10.0
                    )
                    in_disc = st.slider(
                        "Disc Ratio (Proporsi diskon)",
                        min_value=0.0,
                        max_value=0.60,
                        value=float(round(hh_df["disc_ratio"].median(), 2)),
                        step=0.01
                    )

                    with st.expander("Parameter Tambahan (Opsional)", expanded=False):
                        in_red_rate = st.slider("Histori Redemption Rate", 0.0, 2.0, float(round(hh_df["redemption_rate"].median(), 2)), 0.05)
                        in_priv_ratio = st.slider("Private Brand Ratio", 0.0, 1.0, float(round(hh_df["private_brand_ratio"].median(), 2)), 0.05)
                        in_age = st.selectbox("Age", sorted(hh_df["age"].unique().tolist()))
                        in_income = st.selectbox("Income", sorted(hh_df["income"].unique().tolist()))
                        in_comp = st.selectbox("Household Comp", sorted(hh_df["household_comp"].unique().tolist()))
                        in_dept = st.selectbox("Dominant Dept", sorted(hh_df["dominant_dept"].unique().tolist()))

            in_abv = in_monetary / max(in_freq, 1)

            # Prediksi menggunakan model K-Prototypes (.pkl) jika tersedia
            if scaler_model is not None and kproto_model is not None and sim_meta is not None:
                num_vals = pd.DataFrame([{
                    "recency_days": in_recency,
                    "frequency": in_freq,
                    "monetary": in_monetary,
                    "avg_basket_value": in_abv,
                    "disc_ratio": in_disc,
                    "redemption_rate": in_red_rate,
                    "private_brand_ratio": in_priv_ratio
                }])[sim_meta["num_cluster_cols"]]
                num_scaled = scaler_model.transform(np.log1p(num_vals.clip(lower=0)))
                cat_vals = np.array([[in_age, in_income, in_comp, in_dept]], dtype=object)
                X_input = np.hstack([num_scaled, cat_vals])
                cluster_pred = int(kproto_model.predict(X_input, categorical=sim_meta["cat_indices"])[0])
                pred_segment = sim_meta["segment_map"].get(cluster_pred, f"Cluster {cluster_pred}")
            else:
                # Fallback nearest-centroid berbasis RFM jika file .pkl belum diletakkan di folder
                centroids = hh_df.groupby("segment_name")[["recency_days", "frequency", "monetary", "disc_ratio"]].median()
                norm_c = (centroids - centroids.min()) / (centroids.max() - centroids.min()).replace(0, 1)
                user_vec = pd.Series(
                    {"recency_days": in_recency, "frequency": in_freq, "monetary": in_monetary, "disc_ratio": in_disc}
                )
                norm_u = (user_vec - centroids.min()) / (centroids.max() - centroids.min()).replace(0, 1)
                dists = ((norm_c - norm_u) ** 2).sum(axis=1)
                pred_segment = dists.idxmin()

            # Estimasi probabilitas redeem dari rata-rata segmen hasil prediksi
            seg_sub = hh_df[hh_df["segment_name"] == pred_segment]
            pred_prob = float(seg_sub["redeem_prob"].mean()) if "redeem_prob" in seg_sub.columns else float(seg_sub["is_redeemer"].mean())
            rec_camp, rec_rate = get_best_campaign_for_segment(camp_mat_df, pred_segment)

        with col_out:
            with st.container(border=True):
                st.subheader("Hasil Prediksi & Rekomendasi Aksi")
                st.markdown(
                    f"""
                    <div class="prediction-card">
                        <h3>🏷️ {pred_segment}</h3>
                        <p><b>Rekomendasi Kampanye Utama:</b> <code>{rec_camp}</code> (Histori Redemption Rate: <b>{rec_rate*100:.2f}%</b>)</p>
                        <p><b>Estimasi Probabilitas Penebusan Kupon:</b> <b>{pred_prob*100:.1f}%</b></p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                # Gauge Chart Probabilitas Redeem (Plotly)
                fig_gauge = go.Figure(
                    go.Indicator(
                        mode="gauge+number",
                        value=pred_prob * 100,
                        number={"suffix": "%", "font": {"size": 28}},
                        title={"text": "Skor Propensity Penebusan Kupon"},
                        gauge={
                            "axis": {"range": [0, 100]},
                            "bar": {"color": "#1b7837"},
                            "bgcolor": "#f3f4f6",
                            "steps": [
                                {"range": [0, 30], "color": "#f7f4e9"},
                                {"range": [30, 65], "color": "#d9f0d3"},
                                {"range": [65, 100], "color": "#a1d99b"}
                            ]
                        }
                    )
                )
                style_plotly(fig_gauge, height=270, margin=dict(l=20, r=20, t=50, b=10))
                st.plotly_chart(fig_gauge, use_container_width=True)

    # --------------------------------------------------------------------------
    # TAB 2: TARGETING SIMULATOR (TARGETED VS MASS BLAST)
    # --------------------------------------------------------------------------
    with tab_sim:
        st.info(
            "ℹ️ **Catatan Simulasi:** Seluruh proyeksi jangkauan, penghematan beban diskon, dan estimasi penjualan "
            "di bawah ini merupakan **simulasi berbasis data historis** (*avg_basket_value* dan *disc_ratio* per segmen), "
            "bukan jaminan realisasi aktual di masa mendatang."
        )

        col_ctrl, col_res = st.columns([1, 1.45])

        with col_ctrl:
            with st.container(border=True):
                st.subheader("Parameter Simulasi Kampanye")
                default_target_segs = [
                    s for s in all_segments if ("Loyal" in s or "Promo" in s)
                ] or all_segments[:2]

                sim_segs = st.multiselect(
                    "Pilih Kombinasi Segmen Target",
                    options=all_segments,
                    default=default_target_segs,
                    key="sim_target_segs"
                )
                resp_rate_target = st.slider(
                    "Asumsi Response Rate — Targeted (%)",
                    min_value=1.0,
                    max_value=50.0,
                    value=15.0,
                    step=0.5
                ) / 100.0
                resp_rate_mass = st.slider(
                    "Asumsi Response Rate — Mass Blast (%)",
                    min_value=1.0,
                    max_value=30.0,
                    value=6.0,
                    step=0.5
                ) / 100.0
                coupon_cost_per_hh = st.slider(
                    "Biaya Distribusi / Operasional per Rumah Tangga ($)",
                    min_value=0.0,
                    max_value=5.0,
                    value=0.50,
                    step=0.10
                )

        if not sim_segs:
            st.warning("Pilih minimal satu segmen target untuk menjalankan simulasi.")
        else:
            # Perhitungan Mass Blast (seluruh rumah tangga)
            n_mass = len(hh_df)
            avg_abv_mass = hh_df["avg_basket_value"].mean()
            avg_disc_mass = hh_df["disc_ratio"].mean()

            mass_responders = n_mass * resp_rate_mass
            mass_est_sales = mass_responders * avg_abv_mass
            mass_disc_burden = (mass_est_sales * avg_disc_mass) + (n_mass * coupon_cost_per_hh)

            # Perhitungan Targeted (hanya segmen terpilih)
            target_pool = hh_df[hh_df["segment_name"].isin(sim_segs)]
            n_target = len(target_pool)
            avg_abv_target = target_pool["avg_basket_value"].mean()
            avg_disc_target = target_pool["disc_ratio"].mean()

            target_responders = n_target * resp_rate_target
            target_est_sales = target_responders * avg_abv_target
            target_disc_burden = (target_est_sales * avg_disc_target) + (n_target * coupon_cost_per_hh)

            savings_burden = mass_disc_burden - target_disc_burden
            reach_reduction = ((n_mass - n_target) / max(n_mass, 1)) * 100
            sales_diff_pct = ((target_est_sales - mass_est_sales) / max(mass_est_sales, 1e-9)) * 100

            with col_res:
                with st.container(border=True):
                    st.subheader("Perbandingan Targeted vs Mass Blast")
                    s1, s2, s3 = st.columns(3)
                    s1.metric(
                        "Jangkauan (Targeted)",
                        f"{n_target:,} HH",
                        delta=f"-{reach_reduction:.1f}% vs Mass ({n_mass:,})",
                        delta_color="normal"
                    )
                    s2.metric(
                        "Penghematan Beban Diskon & Biaya",
                        f"${savings_burden:,.0f}",
                        delta=f"Targeted: ${target_disc_burden:,.0f}"
                    )
                    s3.metric(
                        "Estimasi Penjualan (Targeted)",
                        f"${target_est_sales:,.0f}",
                        delta=f"{sales_diff_pct:+.1f}% vs Mass (${mass_est_sales:,.0f})"
                    )

                    comp_df = pd.DataFrame({
                        "Metrik": ["Estimasi Penjualan ($)", "Estimasi Penjualan ($)", "Beban Diskon & Biaya ($)", "Beban Diskon & Biaya ($)"],
                        "Strategi": ["Targeted", "Mass Blast", "Targeted", "Mass Blast"],
                        "Nilai": [target_est_sales, mass_est_sales, target_disc_burden, mass_disc_burden]
                    })

                    fig_sim = px.bar(
                        comp_df,
                        x="Metrik",
                        y="Nilai",
                        color="Strategi",
                        barmode="group",
                        text_auto="$,.0f",
                        color_discrete_map={"Targeted": "#1b7837", "Mass Blast": "#9ca3af"}
                    )
                    fig_sim.update_layout(
                        xaxis_title="",
                        yaxis_title="Nilai ($)",
                        legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5)
                    )
                    style_plotly(fig_sim, height=330)
                    st.plotly_chart(fig_sim, use_container_width=True)
