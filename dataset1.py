import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ==============================================================================
# KONFIGURASI HALAMAN
# ==============================================================================
st.set_page_config(
    page_title="Fresh Market Analytics",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==============================================================================
# PALET WARNA & STYLING CSS KUSTOM
# ==============================================================================
SEGMENT_PALETTE = ["#2D6A4F", "#E9C46A", "#E76F51", "#264653"]

GREEN_CREAM_SCALE = [
    [0.0, "#F6F8F6"],
    [0.35, "#D8E8D8"],
    [0.70, "#52B788"],
    [1.0, "#1B4332"],
]

st.markdown(
    """
    <style>
        /* Sembunyikan sidebar sepenuhnya */
        [data-testid="stSidebar"],
        [data-testid="collapsedControl"] {
            display: none !important;
        }

        /* Latar belakang gradasi warm off-white ke soft sage */
        .stApp {
            background: linear-gradient(180deg, #F6F8F6 0%, #ECF1EC 100%);
        }

        .block-container {
            padding-top: 1.25rem;
            padding-bottom: 2.5rem;
            max-width: 1400px;
        }

        /* Hero Banner gradasi hijau hutan */
        .hero-banner {
            background: linear-gradient(135deg, #132A13 0%, #1B4332 50%, #2D6A4F 100%);
            color: #FFFFFF;
            padding: 1.45rem 1.9rem;
            border-radius: 18px;
            box-shadow: 0 8px 24px rgba(19, 42, 19, 0.14);
            margin-bottom: 1rem;
        }
        .hero-banner h1 {
            margin: 0;
            font-size: 1.85rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #FFFFFF;
        }
        .hero-banner p {
            margin: 0.35rem 0 0 0;
            font-size: 0.95rem;
            color: #D8F3DC;
        }

        /* Tombol Popover Filter di pojok kanan atas */
        div[data-testid="stPopover"] > button {
            background-color: #FFFFFF;
            border: 1px solid #C8D6C8;
            border-radius: 12px;
            color: #1B4332;
            font-weight: 600;
            padding: 0.55rem 1rem;
            box-shadow: 0 4px 12px rgba(27, 67, 50, 0.08);
            width: 100%;
            margin-top: 1.3rem;
        }
        div[data-testid="stPopover"] > button:hover {
            border-color: #2D6A4F;
            background-color: #F0F6F1;
        }

        /* Styling navigasi st.tabs horizontal */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background-color: rgba(255, 255, 255, 0.72);
            padding: 6px;
            border-radius: 14px;
            border: 1px solid #DCE5DC;
            margin-bottom: 1.1rem;
        }
        .stTabs [data-baseweb="tab"] {
            height: 42px;
            border-radius: 10px;
            padding: 0 18px;
            font-weight: 600;
            font-size: 0.92rem;
            color: #264653;
            background-color: transparent;
            border: none;
        }
        .stTabs [aria-selected="true"] {
            background-color: #1B4332 !important;
            color: #FFFFFF !important;
            box-shadow: 0 3px 10px rgba(27, 67, 50, 0.22);
        }
        .stTabs [data-baseweb="tab-highlight"] {
            display: none;
        }

        /* Kartu grafik putih bersih */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: rgba(255, 255, 255, 0.94);
            border: 1px solid #DCE5DC !important;
            border-radius: 16px !important;
            box-shadow: 0 4px 16px rgba(19, 42, 19, 0.04);
            padding: 0.45rem 0.65rem;
        }

        /* KPI Cards kustom */
        .kpi-card {
            background: #FFFFFF;
            border-radius: 16px;
            padding: 1.15rem 1.35rem;
            border: 1px solid #E1EAE1;
            border-top: 4px solid var(--accent, #2D6A4F);
            box-shadow: 0 4px 14px rgba(19, 42, 19, 0.05);
            transition: transform 0.18s ease, box-shadow 0.18s ease;
            margin-bottom: 0.85rem;
        }
        .kpi-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 10px 22px rgba(19, 42, 19, 0.09);
        }
        .kpi-label {
            font-size: 0.8rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #52796F;
            margin-bottom: 0.35rem;
        }
        .kpi-value {
            font-size: 1.75rem;
            font-weight: 700;
            color: #132A13;
            line-height: 1.15;
        }
        .kpi-sub {
            font-size: 0.82rem;
            color: #6B7280;
            margin-top: 0.35rem;
        }

        /* Kotak Insight / Key Takeaway */
        .insight-box {
            background: linear-gradient(135deg, #FFFFFF 0%, #F1F7F2 100%);
            border-left: 5px solid #2D6A4F;
            border-top: 1px solid #D8E6D9;
            border-right: 1px solid #D8E6D9;
            border-bottom: 1px solid #D8E6D9;
            border-radius: 12px;
            padding: 0.95rem 1.25rem;
            margin-top: 0.6rem;
            margin-bottom: 1rem;
            color: #1F2937;
            font-size: 0.93rem;
            line-height: 1.5;
        }
        .insight-box strong {
            color: #1B4332;
        }

        /* Kartu Prediksi Simulator */
        .pred-card {
            background: linear-gradient(135deg, #F0F7F2 0%, #FFFFFF 100%);
            border: 1px solid #B7E4C7;
            border-left: 6px solid #2D6A4F;
            border-radius: 16px;
            padding: 1.25rem 1.5rem;
            box-shadow: 0 4px 14px rgba(19, 42, 19, 0.05);
            margin-bottom: 1rem;
        }
        .pred-card h3 {
            margin: 0 0 0.4rem 0;
            color: #132A13;
        }
        .pred-card p {
            margin: 0.25rem 0;
            color: #264653;
            font-size: 0.94rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# FUNGSI BANTU
# ==============================================================================
def fmt_currency_short(val: float) -> str:
    """Format angka uang menjadi ringkas ($M / $K)."""
    abs_val = abs(val)
    if abs_val >= 1_000_000:
        return f"${val / 1_000_000:.2f}M"
    if abs_val >= 1_000:
        return f"${val / 1_000:.1f}K"
    return f"${val:,.0f}"


def style_plotly(fig, height=390, margin=None):
    """Latar transparan agar grafik menyatu mulus dengan kartu putih."""
    if margin is None:
        margin = dict(l=18, r=18, t=42, b=18)
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=margin,
        font=dict(family="Inter, sans-serif", size=12, color="#1F2937"),
        hoverlabel=dict(bgcolor="#FFFFFF", font_size=12, font_family="Inter, sans-serif"),
    )
    fig.update_xaxes(showgrid=True, gridcolor="rgba(19,42,19,0.06)", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="rgba(19,42,19,0.06)", zeroline=False)
    return fig


def render_kpi_card(label: str, value: str, sub: str, accent: str = "#2D6A4F"):
    st.markdown(
        f"""
        <div class="kpi-card" style="--accent: {accent};">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_insight(text: str):
    st.markdown(f'<div class="insight-box">💡 <strong>Key Takeaway:</strong> {text}</div>', unsafe_allow_html=True)


# ==============================================================================
# LOAD DATA (DENGAN @st.cache_data)
# ==============================================================================
@st.cache_data(show_spinner="Memuat data Fresh Market Analytics...")
def load_all_data():
    base_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

    hh = pd.read_csv(os.path.join(base_dir, "clean_households_clustered.csv"))
    weekly = pd.read_csv(os.path.join(base_dir, "weekly_trends.csv"))
    prod_mix = pd.read_csv(os.path.join(base_dir, "segment_product_mix.csv"))
    camp_mat = pd.read_csv(os.path.join(base_dir, "segment_campaign_matrix.csv"))

    hh["household_id"] = hh["household_id"].astype(str)
    hh["segment_name"] = hh["segment_name"].fillna("Unknown").astype(str)
    weekly["segment_name"] = weekly["segment_name"].fillna("Unknown").astype(str)
    prod_mix["segment_name"] = prod_mix["segment_name"].fillna("Unknown").astype(str)
    prod_mix["department"] = prod_mix["department"].fillna("UNKNOWN").astype(str)
    prod_mix["brand"] = prod_mix["brand"].fillna("National").astype(str)
    camp_mat["segment_name"] = camp_mat["segment_name"].fillna("Unknown").astype(str)
    camp_mat["campaign_type"] = camp_mat["campaign_type"].fillna("Unknown").astype(str)

    return hh, weekly, prod_mix, camp_mat


try:
    hh_df, weekly_df, prod_mix_df, camp_mat_df = load_all_data()
except FileNotFoundError as exc:
    st.error(
        f"File CSV tidak ditemukan di direktori yang sama dengan `app.py`: {exc}\n\n"
        "Pastikan 4 file berikut berada sejajar dengan `app.py`: "
        "`clean_households_clustered.csv`, `weekly_trends.csv`, "
        "`segment_product_mix.csv`, dan `segment_campaign_matrix.csv`."
    )
    st.stop()

all_segments = sorted(hh_df["segment_name"].unique().tolist())
all_camp_types = sorted(camp_mat_df["campaign_type"].unique().tolist())

seg_color_map = {
    seg: SEGMENT_PALETTE[i % len(SEGMENT_PALETTE)]
    for i, seg in enumerate(all_segments)
}


# ==============================================================================
# HERO BANNER + POPOVER FILTER COMPACT
# ==============================================================================
h_col1, h_col2 = st.columns([5.2, 1.1])

with h_col1:
    st.markdown(
        """
        <div class="hero-banner">
            <h1>🌿 Fresh Market Analytics</h1>
            <p>Segmentasi Pelanggan Ritel Grocery (K-Prototypes) &amp; Evaluasi Efektivitas Kampanye Promosi</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with h_col2:
    with st.popover("⚙️ Filter Data", use_container_width=True):
        st.markdown("**Filter Global Dashboard**")
        selected_segments = st.multiselect(
            "Segmen Pelanggan (`segment_name`)",
            options=all_segments,
            default=all_segments,
        )
        selected_campaigns = st.multiselect(
            "Tipe Kampanye (`campaign_type`)",
            options=all_camp_types,
            default=all_camp_types,
        )

if not selected_segments:
    st.warning("Pilih minimal 1 segmen pada tombol **⚙️ Filter Data** di pojok kanan atas.")
    st.stop()

if not selected_campaigns:
    st.warning("Pilih minimal 1 tipe kampanye pada tombol **⚙️ Filter Data** di pojok kanan atas.")
    st.stop()

# Data terfilter global
hh_filt = hh_df[hh_df["segment_name"].isin(selected_segments)].copy()
weekly_filt = weekly_df[weekly_df["segment_name"].isin(selected_segments)].copy()
prod_filt = prod_mix_df[prod_mix_df["segment_name"].isin(selected_segments)].copy()
camp_filt = camp_mat_df[
    (camp_mat_df["segment_name"].isin(selected_segments))
    & (camp_mat_df["campaign_type"].isin(selected_campaigns))
].copy()


def best_campaign_for_segment(seg_name: str):
    sub = camp_mat_df[camp_mat_df["segment_name"] == seg_name]
    if sub.empty:
        return "Type A", 0.0
    best = sub.sort_values("redemption_rate", ascending=False).iloc[0]
    return str(best["campaign_type"]), float(best["redemption_rate"])


# ==============================================================================
# NAVIGASI 4 TAB UTAMA
# ==============================================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Executive Overview",
    "🧩 Segment Explorer & Product Mix",
    "🎯 Campaign & Coupon Deep-Dive",
    "⚡ What-If Targeting & Household Simulator",
])

# ==============================================================================
# TAB 1 — EXECUTIVE OVERVIEW
# ==============================================================================
with tab1:
    total_sales = hh_filt["monetary"].sum()
    active_hh = hh_filt["household_id"].nunique()
    total_baskets_w = weekly_filt["n_baskets"].sum()
    total_disc_w = weekly_filt["total_discount"].sum()
    total_sales_w = weekly_filt["sales_value"].sum()
    disc_pct = (total_disc_w / max(total_sales_w, 1e-9)) * 100
    avg_red_pct = hh_filt["redemption_rate"].mean() * 100
    share_hh_pct = (active_hh / max(hh_df["household_id"].nunique(), 1)) * 100
    redeemer_share_pct = hh_filt["is_redeemer"].mean() * 100

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Total Penjualan",
            fmt_currency_short(total_sales),
            f"{total_baskets_w:,.0f} keranjang belanja",
            accent="#2D6A4F",
        )
    with c2:
        render_kpi_card(
            "Rumah Tangga Aktif",
            f"{active_hh:,}",
            f"{share_hh_pct:.1f}% dari total populasi",
            accent="#264653",
        )
    with c3:
        render_kpi_card(
            "Rasio Diskon vs Omzet",
            f"{disc_pct:.2f}%",
            f"Total diskon {fmt_currency_short(total_disc_w)}",
            accent="#E9C46A",
        )
    with c4:
        render_kpi_card(
            "Rata-rata Redemption Rate",
            f"{avg_red_pct:.2f}%",
            f"{redeemer_share_pct:.1f}% rumah tangga redeemer",
            accent="#E76F51",
        )

    col_left, col_right = st.columns([1.6, 1])

    with col_left:
        with st.container(border=True):
            st.markdown("#### Tren Penjualan Mingguan")
            weekly_agg = (
                weekly_filt.groupby("week", as_index=False)
                .agg(
                    sales_value=("sales_value", "sum"),
                    total_discount=("total_discount", "sum"),
                    n_baskets=("n_baskets", "sum"),
                )
                .sort_values("week")
            )

            fig_trend = go.Figure()
            fig_trend.add_trace(
                go.Scatter(
                    x=weekly_agg["week"],
                    y=weekly_agg["sales_value"],
                    mode="lines",
                    name="Penjualan Mingguan",
                    fill="tozeroy",
                    line=dict(color="#2D6A4F", width=2.6),
                    fillcolor="rgba(45, 106, 79, 0.14)",
                    customdata=np.stack(
                        [weekly_agg["n_baskets"], weekly_agg["total_discount"]], axis=-1
                    ),
                    hovertemplate=(
                        "<b>Minggu %{x}</b><br>"
                        "Penjualan: $%{y:,.0f}<br>"
                        "Keranjang: %{customdata[0]:,.0f}<br>"
                        "Total Diskon: $%{customdata[1]:,.0f}"
                        "<extra></extra>"
                    ),
                )
            )
            fig_trend.update_layout(
                xaxis=dict(
                    title="Minggu ke-",
                    rangeslider=dict(visible=True, thickness=0.09),
                ),
                yaxis=dict(title="Penjualan ($)"),
            )
            style_plotly(fig_trend, height=390)
            st.plotly_chart(fig_trend, use_container_width=True)

    with col_right:
        with st.container(border=True):
            st.markdown("#### Kontribusi Omzet per Segmen")
            seg_rev = (
                hh_filt.groupby("segment_name", as_index=False)
                .agg(
                    total_sales=("monetary", "sum"),
                    n_hh=("household_id", "count"),
                    avg_basket=("avg_basket_value", "mean"),
                )
                .sort_values("total_sales", ascending=False)
            )

            # Gunakan list untuk hover_data + hovertemplate agar bebas AttributeError di Plotly
            fig_donut = px.pie(
                seg_rev,
                names="segment_name",
                values="total_sales",
                hole=0.56,
                color="segment_name",
                color_discrete_map=seg_color_map,
                hover_data=["n_hh", "avg_basket"],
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
                ),
            )
            fig_donut.update_layout(
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.22,
                    xanchor="center",
                    x=0.5,
                )
            )
            style_plotly(fig_donut, height=390)
            st.plotly_chart(fig_donut, use_container_width=True)

    # Insight dinamis Tab 1
    top_seg_row = seg_rev.iloc[0]
    top_seg_share = (top_seg_row["total_sales"] / max(total_sales, 1e-9)) * 100
    peak_week_row = weekly_agg.sort_values("sales_value", ascending=False).iloc[0]
    render_insight(
        f"Segmen <b>{top_seg_row['segment_name']}</b> menyumbang <b>{top_seg_share:.1f}%</b> "
        f"({fmt_currency_short(top_seg_row['total_sales'])}) dari total penjualan terfilter. "
        f"Puncak penjualan tercatat pada <b>Minggu ke-{int(peak_week_row['week'])}</b> "
        f"({fmt_currency_short(peak_week_row['sales_value'])}); fokuskan retensi pada segmen inti sembari menjaga efisiensi diskon di luar periode puncak."
    )


# ==============================================================================
# TAB 2 — SEGMENT EXPLORER & PRODUCT MIX
# ==============================================================================
with tab2:
    axis_map = {
        "pca_1": "PCA 1",
        "pca_2": "PCA 2",
        "pca_3": "PCA 3",
        "recency_days": "Recency (Hari)",
        "frequency": "Frequency (Baskets)",
        "monetary": "Monetary ($)",
    }
    axis_keys = [k for k in axis_map if k in hh_filt.columns]

    # Baris 1: Peta Klaster 2D/3D + Radar Chart
    col_sc, col_rad = st.columns([1.25, 1])

    with col_sc:
        with st.container(border=True):
            st.markdown("#### Peta Persebaran Klaster (PCA / RFM)")
            a1, a2, a3, a4 = st.columns([1, 1, 1, 0.9])
            x_col = a1.selectbox("Sumbu X", axis_keys, index=0, format_func=lambda k: axis_map[k])
            y_col = a2.selectbox("Sumbu Y", axis_keys, index=min(1, len(axis_keys) - 1), format_func=lambda k: axis_map[k])
            z_col = a3.selectbox("Sumbu Z (3D)", axis_keys, index=min(2, len(axis_keys) - 1), format_func=lambda k: axis_map[k])
            dim_mode = a4.radio("Mode", ["2D", "3D"], horizontal=True)

            if dim_mode == "2D":
                fig_sc = px.scatter(
                    hh_filt,
                    x=x_col,
                    y=y_col,
                    color="segment_name",
                    color_discrete_map=seg_color_map,
                    custom_data=["household_id", "monetary", "frequency", "disc_ratio"],
                    opacity=0.75,
                )
                fig_sc.update_traces(
                    marker=dict(size=6),
                    hovertemplate=(
                        "<b>HH ID: %{customdata[0]}</b><br>"
                        f"{axis_map[x_col]}: %{{x:,.2f}}<br>"
                        f"{axis_map[y_col]}: %{{y:,.2f}}<br>"
                        "Monetary: $%{customdata[1]:,.0f} | Freq: %{customdata[2]:,}<br>"
                        "Diskon: %{customdata[3]:.1%}"
                        "<extra></extra>"
                    ),
                )
                fig_sc.update_layout(
                    xaxis_title=axis_map[x_col],
                    yaxis_title=axis_map[y_col],
                    legend=dict(title="", orientation="h", yanchor="bottom", y=-0.24, xanchor="center", x=0.5),
                )
            else:
                fig_sc = px.scatter_3d(
                    hh_filt,
                    x=x_col,
                    y=y_col,
                    z=z_col,
                    color="segment_name",
                    color_discrete_map=seg_color_map,
                    hover_name="household_id",
                    opacity=0.75,
                )
                fig_sc.update_traces(marker=dict(size=3.5))
                fig_sc.update_layout(
                    scene=dict(
                        xaxis_title=axis_map[x_col],
                        yaxis_title=axis_map[y_col],
                        zaxis_title=axis_map[z_col],
                        bgcolor="rgba(0,0,0,0)",
                    ),
                    legend=dict(title="", orientation="h", yanchor="bottom", y=-0.05, xanchor="center", x=0.5),
                )

            style_plotly(fig_sc, height=400)
            st.plotly_chart(fig_sc, use_container_width=True)

    with col_rad:
        with st.container(border=True):
            st.markdown("#### Komparasi Profil Segmen (Radar Chart)")
            r1, r2 = st.columns(2)
            seg_a = r1.selectbox("Segmen A", all_segments, index=0, key="radar_seg_a")
            seg_b = r2.selectbox("Segmen B", all_segments, index=min(1, len(all_segments) - 1), key="radar_seg_b")

            radar_cols = [
                "monetary",
                "frequency",
                "avg_basket_value",
                "disc_ratio",
                "redemption_rate",
                "private_brand_ratio",
            ]
            radar_labels = [
                "Monetary",
                "Frequency",
                "Avg Basket",
                "Disc Ratio",
                "Redemption",
                "Private Brand",
            ]

            seg_means = hh_df.groupby("segment_name")[radar_cols].mean()
            denom = (seg_means.max() - seg_means.min()).replace(0, 1)
            seg_norm = ((seg_means - seg_means.min()) / denom) * 100

            fig_radar = go.Figure()
            for s_name in [seg_a, seg_b]:
                r_vals = seg_norm.loc[s_name, radar_cols].tolist()
                raw_vals = seg_means.loc[s_name, radar_cols].tolist()
                fig_radar.add_trace(
                    go.Scatterpolar(
                        r=r_vals + [r_vals[0]],
                        theta=radar_labels + [radar_labels[0]],
                        fill="toself",
                        name=s_name,
                        line=dict(color=seg_color_map.get(s_name, "#2D6A4F"), width=2.4),
                        opacity=0.65,
                        customdata=raw_vals + [raw_vals[0]],
                        hovertemplate=(
                            "<b>%{theta}</b><br>"
                            "Skor Relatif: %{r:.1f}/100<br>"
                            "Rata-rata Aktual: %{customdata:,.3f}"
                            "<extra></extra>"
                        ),
                    )
                )

            fig_radar.update_layout(
                polar=dict(
                    bgcolor="rgba(0,0,0,0)",
                    radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(19,42,19,0.1)"),
                ),
                legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
            )
            style_plotly(fig_radar, height=400)
            st.plotly_chart(fig_radar, use_container_width=True)

    # Baris 2: Horizontal Stacked Bar — Top Departemen & Private vs National Brand
    col_dept, col_brand = st.columns([1.3, 1])

    with col_dept:
        with st.container(border=True):
            st.markdown("#### Komposisi Top Departemen per Segmen")
            top_depts = (
                prod_filt.groupby("department")["sales_value"]
                .sum()
                .sort_values(ascending=False)
                .head(5)
                .index.tolist()
            )
            pm_tmp = prod_filt.copy()
            pm_tmp["dept_group"] = np.where(pm_tmp["department"].isin(top_depts), pm_tmp["department"], "OTHERS")
            dept_agg = pm_tmp.groupby(["segment_name", "dept_group"], as_index=False)["sales_value"].sum()
            dept_totals = dept_agg.groupby("segment_name")["sales_value"].transform("sum")
            dept_agg["share_pct"] = (dept_agg["sales_value"] / dept_totals.replace(0, 1)) * 100

            fig_dept = px.bar(
                dept_agg,
                y="segment_name",
                x="share_pct",
                color="dept_group",
                orientation="h",
                barmode="stack",
                color_discrete_sequence=["#2D6A4F", "#52B788", "#E9C46A", "#E76F51", "#264653", "#A8B8AC"],
                labels={"share_pct": "Porsi Penjualan (%)", "segment_name": "", "dept_group": "Departemen"},
            )
            fig_dept.update_traces(
                hovertemplate="<b>%{y}</b><br>%{fullData.name}: %{x:.1f}%<extra></extra>"
            )
            fig_dept.update_layout(
                xaxis=dict(range=[0, 100]),
                legend=dict(orientation="h", yanchor="bottom", y=-0.30, xanchor="center", x=0.5),
            )
            style_plotly(fig_dept, height=340)
            st.plotly_chart(fig_dept, use_container_width=True)

    with col_brand:
        with st.container(border=True):
            st.markdown("#### Rasio Private vs National Brand")
            bm_tmp = prod_filt.copy()
            bm_tmp["brand_group"] = np.where(
                bm_tmp["brand"].str.lower().str.contains("private", na=False),
                "Private Brand",
                "National Brand",
            )
            brand_agg = bm_tmp.groupby(["segment_name", "brand_group"], as_index=False)["sales_value"].sum()
            brand_totals = brand_agg.groupby("segment_name")["sales_value"].transform("sum")
            brand_agg["share_pct"] = (brand_agg["sales_value"] / brand_totals.replace(0, 1)) * 100

            fig_brand = px.bar(
                brand_agg,
                y="segment_name",
                x="share_pct",
                color="brand_group",
                orientation="h",
                barmode="stack",
                color_discrete_map={"Private Brand": "#2D6A4F", "National Brand": "#E9C46A"},
                labels={"share_pct": "Porsi Penjualan (%)", "segment_name": "", "brand_group": "Merek"},
            )
            fig_brand.update_traces(
                texttemplate="%{x:.1f}%",
                textposition="inside",
                hovertemplate="<b>%{y}</b><br>%{fullData.name}: %{x:.1f}%<extra></extra>",
            )
            fig_brand.update_layout(
                xaxis=dict(range=[0, 100]),
                legend=dict(orientation="h", yanchor="bottom", y=-0.30, xanchor="center", x=0.5),
            )
            style_plotly(fig_brand, height=340)
            st.plotly_chart(fig_brand, use_container_width=True)

    # Insight dinamis Tab 2
    priv_only = brand_agg[brand_agg["brand_group"] == "Private Brand"]
    if not priv_only.empty:
        top_priv_seg = priv_only.sort_values("share_pct", ascending=False).iloc[0]
        priv_text = (
            f"Segmen <b>{top_priv_seg['segment_name']}</b> memiliki adopsi <b>Private Brand</b> tertinggi "
            f"(<b>{top_priv_seg['share_pct']:.1f}%</b>), menjadikannya target utama promosi merek toko bermargin tinggi."
        )
    else:
        priv_text = "Gunakan perbandingan Radar Chart dan departemen dominan untuk membedakan paket penawaran tiap segmen."

    dom_dept_top = top_depts[0] if top_depts else "utama"
    render_insight(
        f"Departemen <b>{dom_dept_top}</b> mendominasi keranjang belanja pada segmen terpilih. {priv_text}"
    )


# ==============================================================================
# TAB 3 — CAMPAIGN & COUPON DEEP-DIVE
# ==============================================================================
with tab3:
    col_hm, col_sc_disc = st.columns([1.05, 1.15])

    with col_hm:
        with st.container(border=True):
            st.markdown("#### Heatmap Efektivitas (`segment_name × campaign_type`)")
            pivot_hm = (
                camp_filt.pivot(index="segment_name", columns="campaign_type", values="redemption_rate")
                .fillna(0)
                * 100
            )
            z_vals = pivot_hm.values
            text_vals = [[f"{v:.2f}%" for v in row] for row in z_vals]

            fig_hm = go.Figure(
                data=go.Heatmap(
                    z=z_vals,
                    x=pivot_hm.columns.tolist(),
                    y=pivot_hm.index.tolist(),
                    text=text_vals,
                    texttemplate="%{text}",
                    textfont=dict(size=13, color="#132A13"),
                    colorscale=GREEN_CREAM_SCALE,
                    colorbar=dict(title="Redemption (%)"),
                    hovertemplate=(
                        "Segmen: <b>%{y}</b><br>"
                        "Tipe Kampanye: <b>%{x}</b><br>"
                        "Redemption Rate: <b>%{z:.2f}%</b>"
                        "<extra></extra>"
                    ),
                )
            )
            fig_hm.update_layout(xaxis_title="Tipe Kampanye", yaxis_title="")
            style_plotly(fig_hm, height=390)
            st.plotly_chart(fig_hm, use_container_width=True)

    with col_sc_disc:
        with st.container(border=True):
            st.markdown("#### Rasio Diskon vs Avg Basket Value")
            fig_disc = px.scatter(
                hh_filt,
                x="disc_ratio",
                y="avg_basket_value",
                color="segment_name",
                color_discrete_map=seg_color_map,
                custom_data=["household_id", "monetary", "frequency"],
                opacity=0.68,
                labels={"disc_ratio": "Rasio Diskon", "avg_basket_value": "Avg Basket Value ($)", "segment_name": ""},
            )
            fig_disc.update_traces(
                marker=dict(size=6),
                hovertemplate=(
                    "<b>HH ID: %{customdata[0]}</b><br>"
                    "Rasio Diskon: %{x:.1%}<br>"
                    "Avg Basket: $%{y:,.2f}<br>"
                    "Monetary: $%{customdata[1]:,.0f} | Freq: %{customdata[2]:,}"
                    "<extra></extra>"
                ),
            )

            valid_xy = hh_filt[["disc_ratio", "avg_basket_value"]].dropna()
            corr_val = 0.0
            if len(valid_xy) >= 2:
                slope, intercept = np.polyfit(valid_xy["disc_ratio"], valid_xy["avg_basket_value"], 1)
                x_line = np.linspace(valid_xy["disc_ratio"].min(), valid_xy["disc_ratio"].max(), 50)
                y_line = slope * x_line + intercept
                corr_val = float(valid_xy["disc_ratio"].corr(valid_xy["avg_basket_value"]))
                fig_disc.add_trace(
                    go.Scatter(
                        x=x_line,
                        y=y_line,
                        mode="lines",
                        name=f"Tren Linear (r = {corr_val:.2f})",
                        line=dict(color="#132A13", width=2.2, dash="dash"),
                        hovertemplate="Tren Linear<br>Diskon: %{x:.1%}<br>Estimasi Basket: $%{y:,.2f}<extra></extra>",
                    )
                )

            fig_disc.update_xaxes(tickformat=".0%")
            fig_disc.update_layout(
                legend=dict(orientation="h", yanchor="bottom", y=-0.24, xanchor="center", x=0.5)
            )
            style_plotly(fig_disc, height=390)
            st.plotly_chart(fig_disc, use_container_width=True)

    # Insight dinamis Tab 3
    best_pair = camp_filt.sort_values("redemption_rate", ascending=False).iloc[0]
    render_insight(
        f"Kombinasi paling efektif adalah <b>{best_pair['segment_name']} × {best_pair['campaign_type']}</b> "
        f"dengan <i>redemption rate</i> <b>{best_pair['redemption_rate']*100:.2f}%</b> "
        f"({int(best_pair['redeemed_hh']):,} dari {int(best_pair['targeted_hh']):,} rumah tangga). "
        f"Korelasi antara rasio diskon dan nilai keranjang tercatat <b>r = {corr_val:.2f}</b>."
    )

    # Panel Ekspor Target Audiens
    with st.container(border=True):
        st.markdown("#### 📥 Ekspor Daftar Target `household_id` Siap Eksekusi")
        e1, e2 = st.columns([2.2, 1])
        export_segs = e1.multiselect(
            "Pilih Segmen Target Kampanye",
            options=all_segments,
            default=selected_segments,
            key="export_target_segs",
        )
        export_df = hh_df[hh_df["segment_name"].isin(export_segs)].copy()
        export_df["recommended_campaign"] = export_df["segment_name"].apply(lambda s: best_campaign_for_segment(s)[0])
        export_cols = [
            c for c in [
                "household_id",
                "segment_name",
                "recommended_campaign",
                "pred_redeem_prob",
                "monetary",
                "frequency",
                "recency_days",
                "avg_basket_value",
                "disc_ratio",
            ]
            if c in export_df.columns
        ]
        export_ready = export_df[export_cols].sort_values(
            by="pred_redeem_prob" if "pred_redeem_prob" in export_cols else "monetary",
            ascending=False,
        )

        e2.write("")
        e2.download_button(
            label=f"⬇️ Download CSV ({len(export_ready):,} HH)",
            data=export_ready.to_csv(index=False).encode("utf-8"),
            file_name="fresh_market_target_households.csv",
            mime="text/csv",
            use_container_width=True,
        )
        st.dataframe(export_ready.head(50), use_container_width=True, hide_index=True)


# ==============================================================================
# TAB 4 — WHAT-IF TARGETING & HOUSEHOLD SIMULATOR
# ==============================================================================
with tab4:
    sub_tab_lookup, sub_tab_sim = st.tabs([
        "🔍 Household Lookup & Scoring",
        "🧮 Targeting Simulator",
    ])

    # --------------------------------------------------------------------------
    # SUB-TAB 1: HOUSEHOLD LOOKUP & SCORING
    # --------------------------------------------------------------------------
    with sub_tab_lookup:
        input_mode = st.radio(
            "Pilih Mode Pencarian / Simulasi",
            ["Pilih household_id Eksisting", "Geser Slider Profil (What-If)"],
            horizontal=True,
        )

        col_in, col_out = st.columns([1.15, 1])

        if input_mode == "Pilih household_id Eksisting":
            with col_in:
                with st.container(border=True):
                    st.markdown("#### Cari Rumah Tangga")
                    sel_hh_id = st.selectbox("Pilih `household_id`", hh_df["household_id"].tolist(), index=0)
                    row = hh_df[hh_df["household_id"] == sel_hh_id].iloc[0]

                    p1, p2 = st.columns(2)
                    p1.metric("Recency", f"{int(row['recency_days'])} hari")
                    p2.metric("Frequency", f"{int(row['frequency'])} baskets")
                    p3, p4 = st.columns(2)
                    p3.metric("Monetary", f"${row['monetary']:,.2f}")
                    p4.metric("Disc Ratio", f"{row['disc_ratio']*100:.1f}%")
                    st.caption(
                        f"Usia: **{row.get('age', 'Unknown')}** | Income: **{row.get('income', 'Unknown')}** | "
                        f"Komposisi: **{row.get('household_comp', 'Unknown')}** | Dept Dominan: **{row.get('dominant_dept', 'UNKNOWN')}**"
                    )

            pred_seg = row["segment_name"]
            pred_prob = float(row["pred_redeem_prob"]) if "pred_redeem_prob" in row else float(row["redemption_rate"])
            rec_camp, rec_rate = best_campaign_for_segment(pred_seg)
            distance_note = "Data aktual pada dataset terklasterisasi."

        else:
            with col_in:
                with st.container(border=True):
                    st.markdown("#### Profil Pelanggan Manual (What-If)")
                    in_rec = st.slider(
                        "Recency (hari sejak belanja terakhir)",
                        min_value=0,
                        max_value=int(max(hh_df["recency_days"].max(), 365)),
                        value=int(hh_df["recency_days"].median()),
                    )
                    in_freq = st.slider(
                        "Frequency (jumlah keranjang belanja)",
                        min_value=1,
                        max_value=int(max(hh_df["frequency"].quantile(0.98), 100)),
                        value=int(hh_df["frequency"].median()),
                    )
                    in_mon = st.slider(
                        "Monetary (total nilai belanja $)",
                        min_value=10.0,
                        max_value=float(round(hh_df["monetary"].quantile(0.98), 0)),
                        value=float(round(hh_df["monetary"].median(), 0)),
                        step=10.0,
                    )
                    in_disc = st.slider(
                        "Disc Ratio (proporsi diskon)",
                        min_value=0.0,
                        max_value=0.60,
                        value=float(round(hh_df["disc_ratio"].median(), 2)),
                        step=0.01,
                    )

            # Prediksi segmen terdekat berdasarkan jarak centroid terstandarisasi (Z-score)
            feat_cols = ["recency_days", "frequency", "monetary", "disc_ratio"]
            means = hh_df[feat_cols].mean()
            stds = hh_df[feat_cols].std().replace(0, 1)

            centroids = hh_df.groupby("segment_name")[feat_cols].mean()
            centroids_z = (centroids - means) / stds
            user_vec_z = (
                pd.Series({"recency_days": in_rec, "frequency": in_freq, "monetary": in_mon, "disc_ratio": in_disc})
                - means
            ) / stds
            dists = np.sqrt(((centroids_z - user_vec_z) ** 2).sum(axis=1))

            pred_seg = dists.idxmin()
            min_dist = float(dists.min())
            seg_sub = hh_df[hh_df["segment_name"] == pred_seg]
            pred_prob = (
                float(seg_sub["pred_redeem_prob"].mean())
                if "pred_redeem_prob" in seg_sub.columns
                else float(seg_sub["is_redeemer"].mean())
            )
            rec_camp, rec_rate = best_campaign_for_segment(pred_seg)
            distance_note = f"Jarak Euclidean terstandarisasi ke centroid segmen: {min_dist:.2f}"

        with col_out:
            with st.container(border=True):
                st.markdown("#### Hasil Prediksi & Rekomendasi")
                st.markdown(
                    f"""
                    <div class="pred-card">
                        <h3>🏷️ {pred_seg}</h3>
                        <p><b>Rekomendasi Kampanye:</b> <code>{rec_camp}</code> (histori redemption <b>{rec_rate*100:.2f}%</b>)</p>
                        <p><b>Skor Probabilitas Redeem:</b> <b>{pred_prob*100:.1f}%</b></p>
                        <p style="font-size:0.83rem; color:#52796F; margin-top:0.5rem;">{distance_note}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                fig_gauge = go.Figure(
                    go.Indicator(
                        mode="gauge+number",
                        value=pred_prob * 100,
                        number={"suffix": "%", "font": {"size": 30, "color": "#132A13"}},
                        title={"text": "Propensity Penebusan Kupon"},
                        gauge={
                            "axis": {"range": [0, 100]},
                            "bar": {"color": "#2D6A4F"},
                            "bgcolor": "#F3F4F6",
                            "steps": [
                                {"range": [0, 30], "color": "#F6F8F6"},
                                {"range": [30, 65], "color": "#D8E8D8"},
                                {"range": [65, 100], "color": "#95D5B2"},
                            ],
                        },
                    )
                )
                style_plotly(fig_gauge, height=250, margin=dict(l=20, r=20, t=45, b=10))
                st.plotly_chart(fig_gauge, use_container_width=True)

    # --------------------------------------------------------------------------
    # SUB-TAB 2: TARGETING SIMULATOR
    # --------------------------------------------------------------------------
    with sub_tab_sim:
        st.info(
            "ℹ️ **Catatan Simulasi:** Angka di bawah ini adalah **simulasi skenario berbasis data historis** "
            "(rata-rata *avg_basket_value* dan *disc_ratio* per segmen), **bukan perhitungan laba bersih** "
            "ataupun jaminan hasil kampanye di masa depan."
        )

        sc_col1, sc_col2 = st.columns([1, 1.45])

        with sc_col1:
            with st.container(border=True):
                st.markdown("#### Atur Skenario Kampanye")
                sim_segs = st.multiselect(
                    "Kombinasi Segmen Target",
                    options=all_segments,
                    default=all_segments[:2] if len(all_segments) >= 2 else all_segments,
                    key="sim_segs",
                )
                target_resp = st.slider("Asumsi Response Rate — Targeted (%)", 1.0, 50.0, 15.0, 0.5) / 100.0
                mass_resp = st.slider("Asumsi Response Rate — Mass Blast (%)", 1.0, 30.0, 6.0, 0.5) / 100.0
                op_cost = st.slider("Biaya Kirim / Distribusi per HH ($)", 0.0, 5.0, 0.50, 0.10)

        if not sim_segs:
            st.warning("Pilih minimal 1 segmen target untuk menjalankan simulasi.")
        else:
            # Skenario Mass Blast (seluruh rumah tangga)
            n_mass = len(hh_df)
            est_sales_mass = (n_mass * mass_resp) * hh_df["avg_basket_value"].mean()
            disc_burden_mass = (est_sales_mass * hh_df["disc_ratio"].mean()) + (n_mass * op_cost)

            # Skenario Targeted (segmen terpilih)
            t_df = hh_df[hh_df["segment_name"].isin(sim_segs)]
            n_target = len(t_df)
            est_sales_target = (n_target * target_resp) * t_df["avg_basket_value"].mean()
            disc_burden_target = (est_sales_target * t_df["disc_ratio"].mean()) + (n_target * op_cost)

            savings = disc_burden_mass - disc_burden_target
            reach_cut = ((n_mass - n_target) / max(n_mass, 1)) * 100

            with sc_col2:
                m1, m2, m3 = st.columns(3)
                with m1:
                    render_kpi_card(
                        "Jangkauan Targeted",
                        f"{n_target:,} HH",
                        f"Hemat jangkauan {reach_cut:.1f}% vs Mass",
                        accent="#264653",
                    )
                with m2:
                    render_kpi_card(
                        "Penghematan Beban Diskon",
                        fmt_currency_short(savings),
                        f"Beban Targeted: {fmt_currency_short(disc_burden_target)}",
                        accent="#2D6A4F",
                    )
                with m3:
                    render_kpi_card(
                        "Potensi Penjualan Targeted",
                        fmt_currency_short(est_sales_target),
                        f"vs Mass Blast: {fmt_currency_short(est_sales_mass)}",
                        accent="#E9C46A",
                    )

                with st.container(border=True):
                    comp_df = pd.DataFrame({
                        "Metrik": [
                            "Potensi Penjualan ($)",
                            "Potensi Penjualan ($)",
                            "Beban Diskon & Distribusi ($)",
                            "Beban Diskon & Distribusi ($)",
                        ],
                        "Strategi": ["Targeted Campaign", "Mass Blast", "Targeted Campaign", "Mass Blast"],
                        "Nilai": [est_sales_target, est_sales_mass, disc_burden_target, disc_burden_mass],
                    })
                    fig_sim = px.bar(
                        comp_df,
                        x="Metrik",
                        y="Nilai",
                        color="Strategi",
                        barmode="group",
                        text_auto="$,### 1. `dataset1.py`

```python
import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ==============================================================================
# KONFIGURASI HALAMAN
# ==============================================================================
st.set_page_config(
    page_title="Fresh Market Analytics",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==============================================================================
# PALET WARNA & STYLING CSS KUSTOM
# ==============================================================================
SEGMENT_PALETTE = ["#2D6A4F", "#E9C46A", "#E76F51", "#264653"]

GREEN_CREAM_SCALE = [
    [0.0, "#F6F8F6"],
    [0.35, "#D8E8D8"],
    [0.70, "#52B788"],
    [1.0, "#1B4332"],
]

st.markdown(
    """
    <style>
        /* Sembunyikan sidebar sepenuhnya */
        [data-testid="stSidebar"],
        [data-testid="collapsedControl"] {
            display: none !important;
        }

        /* Latar halaman gradasi warm off-white ke soft sage */
        .stApp {
            background: linear-gradient(180deg, #F6F8F6 0%, #ECF1EC 100%);
        }

        .block-container {
            padding-top: 1.25rem;
            padding-bottom: 2.5rem;
            max-width: 1400px;
        }

        /* Hero Banner gradasi hijau hutan */
        .hero-banner {
            background: linear-gradient(135deg, #132A13 0%, #1B4332 50%, #2D6A4F 100%);
            color: #FFFFFF;
            padding: 1.5rem 2rem;
            border-radius: 18px;
            box-shadow: 0 8px 24px rgba(19, 42, 19, 0.14);
            margin-bottom: 1rem;
        }
        .hero-banner h1 {
            margin: 0;
            font-size: 1.9rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #FFFFFF;
        }
        .hero-banner p {
            margin: 0.35rem 0 0 0;
            font-size: 0.96rem;
            color: #D8F3DC;
        }

        /* Tombol Popover Filter */
        div[data-testid="stPopover"] > button {
            background-color: #FFFFFF;
            border: 1px solid #C8D6C8;
            border-radius: 12px;
            color: #1B4332;
            font-weight: 600;
            padding: 0.55rem 1rem;
            box-shadow: 0 4px 12px rgba(27, 67, 50, 0.08);
            width: 100%;
            margin-top: 1.35rem;
        }
        div[data-testid="stPopover"] > button:hover {
            border-color: #2D6A4F;
            background-color: #F0F6F1;
        }

        /* Styling navigasi st.tabs horizontal */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background-color: rgba(255, 255, 255, 0.65);
            padding: 6px;
            border-radius: 14px;
            border: 1px solid #DCE5DC;
            margin-bottom: 1.1rem;
        }
        .stTabs [data-baseweb="tab"] {
            height: 42px;
            border-radius: 10px;
            padding: 0 18px;
            font-weight: 600;
            font-size: 0.92rem;
            color: #264653;
            background-color: transparent;
            border: none;
        }
        .stTabs [aria-selected="true"] {
            background-color: #1B4332 !important;
            color: #FFFFFF !important;
            box-shadow: 0 3px 10px rgba(27, 67, 50, 0.22);
        }
        .stTabs [data-baseweb="tab-highlight"] {
            display: none;
        }

        /* Kartu grafik putih */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: rgba(255, 255, 255, 0.92);
            border: 1px solid #DCE5DC !important;
            border-radius: 16px !important;
            box-shadow: 0 4px 16px rgba(19, 42, 19, 0.04);
            padding: 0.4rem 0.6rem;
        }

        /* KPI Cards kustom */
        .kpi-card {
            background: #FFFFFF;
            border-radius: 16px;
            padding: 1.15rem 1.35rem;
            border: 1px solid #E1EAE1;
            border-top: 4px solid var(--accent, #2D6A4F);
            box-shadow: 0 4px 14px rgba(19, 42, 19, 0.05);
            transition: transform 0.18s ease, box-shadow 0.18s ease;
            margin-bottom: 0.8rem;
        }
        .kpi-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 10px 22px rgba(19, 42, 19, 0.09);
        }
        .kpi-label {
            font-size: 0.82rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #52796F;
            margin-bottom: 0.35rem;
        }
        .kpi-value {
            font-size: 1.75rem;
            font-weight: 700;
            color: #132A13;
            line-height: 1.15;
        }
        .kpi-sub {
            font-size: 0.82rem;
            color: #6B7280;
            margin-top: 0.35rem;
        }

        /* Kotak Insight / Key Takeaway */
        .insight-box {
            background: linear-gradient(135deg, #FFFFFF 0%, #F1F7F2 100%);
            border-left: 5px solid #2D6A4F;
            border-top: 1px solid #D8E6D9;
            border-right: 1px solid #D8E6D9;
            border-bottom: 1px solid #D8E6D9;
            border-radius: 12px;
            padding: 0.95rem 1.25rem;
            margin-top: 0.6rem;
            margin-bottom: 1rem;
            color: #1F2937;
            font-size: 0.93rem;
            line-height: 1.5;
        }
        .insight-box strong {
            color: #1B4332;
        }

        /* Kartu Prediksi Simulator */
        .pred-card {
            background: linear-gradient(135deg, #F0F7F2 0%, #FFFFFF 100%);
            border: 1px solid #B7E4C7;
            border-left: 6px solid #2D6A4F;
            border-radius: 16px;
            padding: 1.25rem 1.5rem;
            box-shadow: 0 4px 14px rgba(19, 42, 19, 0.05);
            margin-bottom: 1rem;
        }
        .pred-card h3 {
            margin: 0 0 0.4rem 0;
            color: #132A13;
        }
        .pred-card p {
            margin: 0.25rem 0;
            color: #264653;
            font-size: 0.94rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# FUNGSI BANTU
# ==============================================================================
def fmt_currency_short(val: float) -> str:
    abs_val = abs(val)
    if abs_val >= 1_000_000:
        return f"${val / 1_000_000:.2f}M"
    if abs_val >= 1_000:
        return f"${val / 1_000:.1f}K"
    return f"${val:,.0f}"


def style_plotly(fig, height=390, margin=None):
    if margin is None:
        margin = dict(l=18, r=18, t=42, b=18)
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=height,
        margin=margin,
        font=dict(family="Inter, sans-serif", size=12, color="#1F2937"),
        hoverlabel=dict(bgcolor="#FFFFFF", font_size=12, font_family="Inter, sans-serif"),
    )
    fig.update_xaxes(showgrid=True, gridcolor="rgba(19,42,19,0.06)", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="rgba(19,42,19,0.06)", zeroline=False)
    return fig


def render_kpi_card(label: str, value: str, sub: str, accent: str = "#2D6A4F"):
    st.markdown(
        f"""
        <div class="kpi-card" style="--accent: {accent};">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_insight(text: str):
    st.markdown(
        f'<div class="insight-box">💡 <strong>Key Takeaway:</strong> {text}</div>',
        unsafe_allow_html=True,
    )


# ==============================================================================
# LOAD DATA (DENGAN @st.cache_data)
# ==============================================================================
@st.cache_data(show_spinner="Memuat data Fresh Market Analytics...")
def load_all_data():
    base_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

    hh = pd.read_csv(os.path.join(base_dir, "clean_households_clustered.csv"))
    weekly = pd.read_csv(os.path.join(base_dir, "weekly_trends.csv"))
    prod_mix = pd.read_csv(os.path.join(base_dir, "segment_product_mix.csv"))
    camp_mat = pd.read_csv(os.path.join(base_dir, "segment_campaign_matrix.csv"))

    hh["household_id"] = hh["household_id"].astype(str)
    hh["segment_name"] = hh["segment_name"].fillna("Unknown").astype(str)
    weekly["segment_name"] = weekly["segment_name"].fillna("Unknown").astype(str)
    prod_mix["segment_name"] = prod_mix["segment_name"].fillna("Unknown").astype(str)
    prod_mix["department"] = prod_mix["department"].fillna("UNKNOWN").astype(str)
    prod_mix["brand"] = prod_mix["brand"].fillna("National").astype(str)
    camp_mat["segment_name"] = camp_mat["segment_name"].fillna("Unknown").astype(str)
    camp_mat["campaign_type"] = camp_mat["campaign_type"].fillna("Unknown").astype(str)

    return hh, weekly, prod_mix, camp_mat


try:
    hh_df, weekly_df, prod_mix_df, camp_mat_df = load_all_data()
except FileNotFoundError as exc:
    st.error(
        f"File CSV tidak ditemukan di direktori yang sama dengan `app.py`: {exc}\n\n"
        "Pastikan 4 file berikut tersedia sejajar dengan `app.py`: "
        "`clean_households_clustered.csv`, `weekly_trends.csv`, "
        "`segment_product_mix.csv`, dan `segment_campaign_matrix.csv`."
    )
    st.stop()

all_segments = sorted(hh_df["segment_name"].unique().tolist())
all_camp_types = sorted(camp_mat_df["campaign_type"].unique().tolist())

seg_color_map = {
    seg: SEGMENT_PALETTE[i % len(SEGMENT_PALETTE)]
    for i, seg in enumerate(all_segments)
}

# ==============================================================================
# HERO BANNER + POPOVER FILTER COMPACT
# ==============================================================================
h_col1, h_col2 = st.columns([5.2, 1.1])

with h_col1:
    st.markdown(
        """
        <div class="hero-banner">
            <h1>🌿 Fresh Market Analytics</h1>
            <p>Segmentasi Pelanggan Ritel Grocery (K-Prototypes) &amp; Evaluasi Efektivitas Kampanye Promosi</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with h_col2:
    with st.popover("⚙️ Filter Data", use_container_width=True):
        st.markdown("**Filter Global Dashboard**")
        selected_segments = st.multiselect(
            "Segmen Pelanggan (`segment_name`)",
            options=all_segments,
            default=all_segments,
        )
        selected_campaigns = st.multiselect(
            "Tipe Kampanye (`campaign_type`)",
            options=all_camp_types,
            default=all_camp_types,
        )

if not selected_segments:
    st.warning("Pilih minimal 1 segmen pada tombol **⚙️ Filter Data** di pojok kanan atas.")
    st.stop()

if not selected_campaigns:
    st.warning("Pilih minimal 1 tipe kampanye pada tombol **⚙️ Filter Data** di pojok kanan atas.")
    st.stop()

hh_filt = hh_df[hh_df["segment_name"].isin(selected_segments)].copy()
weekly_filt = weekly_df[weekly_df["segment_name"].isin(selected_segments)].copy()
prod_filt = prod_mix_df[prod_mix_df["segment_name"].isin(selected_segments)].copy()
camp_filt = camp_mat_df[
    (camp_mat_df["segment_name"].isin(selected_segments))
    & (camp_mat_df["campaign_type"].isin(selected_campaigns))
].copy()


def best_campaign_for_segment(seg_name: str):
    sub = camp_mat_df[camp_mat_df["segment_name"] == seg_name]
    if sub.empty:
        return "Type A", 0.0
    best = sub.sort_values("redemption_rate", ascending=False).iloc[0]
    return str(best["campaign_type"]), float(best["redemption_rate"])


# ==============================================================================
# NAVIGASI 4 TAB UTAMA
# ==============================================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Executive Overview",
    "🧩 Segment Explorer & Product Mix",
    "🎯 Campaign & Coupon Deep-Dive",
    "⚡ What-If Targeting & Household Simulator",
])

# ==============================================================================
# TAB 1 — EXECUTIVE OVERVIEW
# ==============================================================================
with tab1:
    total_sales = hh_filt["monetary"].sum()
    active_hh = hh_filt["household_id"].nunique()
    total_baskets_w = weekly_filt["n_baskets"].sum() if "n_baskets" in weekly_filt.columns else hh_filt["frequency"].sum()
    total_disc_w = weekly_filt["total_discount"].sum()
    total_sales_w = weekly_filt["sales_value"].sum()
    disc_pct = (total_disc_w / max(total_sales_w, 1e-9)) * 100
    avg_red_pct = hh_filt["redemption_rate"].mean() * 100
    share_hh_pct = (active_hh / max(hh_df["household_id"].nunique(), 1)) * 100
    redeemer_share_pct = hh_filt["is_redeemer"].mean() * 100

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Total Penjualan",
            fmt_currency_short(total_sales),
            f"{total_baskets_w:,.0f} keranjang belanja",
            accent="#2D6A4F",
        )
    with c2:
        render_kpi_card(
            "Rumah Tangga Aktif",
            f"{active_hh:,}",
            f"{share_hh_pct:.1f}% dari total populasi",
            accent="#264653",
        )
    with c3:
        render_kpi_card(
            "Rasio Diskon vs Omzet",
            f"{disc_pct:.2f}%",
            f"Total diskon {fmt_currency_short(total_disc_w)}",
            accent="#E9C46A",
        )
    with c4:
        render_kpi_card(
            "Rata-rata Redemption Rate",
            f"{avg_red_pct:.2f}%",
            f"{redeemer_share_pct:.1f}% rumah tangga redeemer",
            accent="#E76F51",
        )

    col_left, col_right = st.columns([1.6, 1])

    with col_left:
        with st.container(border=True):
            st.markdown("#### Tren Penjualan Mingguan")
            weekly_agg = (
                weekly_filt.groupby("week", as_index=False)
                .agg(
                    sales_value=("sales_value", "sum"),
                    total_discount=("total_discount", "sum"),
                    n_baskets=("n_baskets", "sum"),
                )
                .sort_values("week")
            )

            fig_trend = go.Figure()
            fig_trend.add_trace(
                go.Scatter(
                    x=weekly_agg["week"],
                    y=weekly_agg["sales_value"],
                    mode="lines",
                    name="Penjualan Mingguan",
                    fill="tozeroy",
                    line=dict(color="#2D6A4F", width=2.6),
                    fillcolor="rgba(45, 106, 79, 0.14)",
                    customdata=np.stack(
                        [weekly_agg["n_baskets"], weekly_agg["total_discount"]], axis=-1
                    ),
                    hovertemplate=(
                        "<b>Minggu %{x}</b><br>"
                        "Penjualan: $%{y:,.0f}<br>"
                        "Keranjang: %{customdata[0]:,.0f}<br>"
                        "Total Diskon: $%{customdata[1]:,.0f}"
                        "<extra></extra>"
                    ),
                )
            )
            fig_trend.update_layout(
                xaxis=dict(
                    title="Minggu ke-",
                    rangeslider=dict(visible=True, thickness=0.09),
                ),
                yaxis=dict(title="Penjualan ($)"),
            )
            style_plotly(fig_trend, height=390)
            st.plotly_chart(fig_trend, use_container_width=True)

    with col_right:
        with st.container(border=True):
            st.markdown("#### Kontribusi Omzet per Segmen")
            seg_rev = (
                hh_filt.groupby("segment_name", as_index=False)
                .agg(
                    total_sales=("monetary", "sum"),
                    n_hh=("household_id", "count"),
                    avg_basket=("avg_basket_value", "mean"),
                )
                .sort_values("total_sales", ascending=False)
            )

            fig_donut = px.pie(
                seg_rev,
                names="segment_name",
                values="total_sales",
                hole=0.56,
                color="segment_name",
                color_discrete_map=seg_color_map,
                custom_data=["n_hh", "avg_basket"],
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
                ),
            )
            fig_donut.update_layout(
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.22,
                    xanchor="center",
                    x=0.5,
                )
            )
            style_plotly(fig_donut, height=390)
            st.plotly_chart(fig_donut, use_container_width=True)

    top_seg_row = seg_rev.iloc[0]
    top_seg_share = (top_seg_row["total_sales"] / max(total_sales, 1e-9)) * 100
    peak_week_row = weekly_agg.sort_values("sales_value", ascending=False).iloc[0]
    render_insight(
        f"Segmen <b>{top_seg_row['segment_name']}</b> menjadi kontributor omzet terbesar dengan porsi "
        f"<b>{top_seg_share:.1f}%</b> ({fmt_currency_short(top_seg_row['total_sales'])}) dari total penjualan terfilter. "
        f"Puncak transaksi terjadi pada <b>Minggu ke-{int(peak_week_row['week'])}</b> dengan omzet "
        f"<b>{fmt_currency_short(peak_week_row['sales_value'])}</b>; fokuskan retensi pada segmen inti sembari menjaga efisiensi diskon."
    )


# ==============================================================================
# TAB 2 — SEGMENT EXPLORER & PRODUCT MIX
# ==============================================================================
with tab2:
    axis_map = {
        "pca_1": "PCA 1",
        "pca_2": "PCA 2",
        "pca_3": "PCA 3",
        "recency_days": "Recency (Hari)",
        "frequency": "Frequency (Baskets)",
        "monetary": "Monetary ($)",
    }
    axis_keys = [k for k in axis_map if k in hh_filt.columns]

    col_sc, col_rad = st.columns([1.25, 1])

    with col_sc:
        with st.container(border=True):
            st.markdown("#### Peta Persebaran Klaster (PCA / RFM)")
            a1, a2, a3, a4 = st.columns([1, 1, 1, 0.9])
            x_col = a1.selectbox("Sumbu X", axis_keys, index=0, format_func=lambda k: axis_map[k])
            y_col = a2.selectbox("Sumbu Y", axis_keys, index=min(1, len(axis_keys) - 1), format_func=lambda k: axis_map[k])
            z_col = a3.selectbox("Sumbu Z (3D)", axis_keys, index=min(2, len(axis_keys) - 1), format_func=lambda k: axis_map[k])
            dim_mode = a4.radio("Mode", ["2D", "3D"], horizontal=True)

            if dim_mode == "2D":
                fig_sc = px.scatter(
                    hh_filt,
                    x=x_col,
                    y=y_col,
                    color="segment_name",
                    color_discrete_map=seg_color_map,
                    custom_data=["household_id", "monetary", "frequency", "disc_ratio"],
                    opacity=0.75,
                )
                fig_sc.update_traces(
                    marker=dict(size=6),
                    hovertemplate=(
                        "<b>HH ID: %{customdata[0]}</b><br>"
                        f"{axis_map[x_col]}: %{{x:,.2f}}<br>"
                        f"{axis_map[y_col]}: %{{y:,.2f}}<br>"
                        "Monetary: $%{customdata[1]:,.0f} | Freq: %{customdata[2]:,}<br>"
                        "Diskon: %{customdata[3]:.1%}"
                        "<extra></extra>"
                    ),
                )
                fig_sc.update_layout(
                    xaxis_title=axis_map[x_col],
                    yaxis_title=axis_map[y_col],
                    legend=dict(title="", orientation="h", yanchor="bottom", y=-0.24, xanchor="center", x=0.5),
                )
            else:
                fig_sc = px.scatter_3d(
                    hh_filt,
                    x=x_col,
                    y=y_col,
                    z=z_col,
                    color="segment_name",
                    color_discrete_map=seg_color_map,
                    hover_name="household_id",
                    opacity=0.75,
                )
                fig_sc.update_traces(marker=dict(size=3.5))
                fig_sc.update_layout(
                    scene=dict(
                        xaxis_title=axis_map[x_col],
                        yaxis_title=axis_map[y_col],
                        zaxis_title=axis_map[z_col],
                        bgcolor="rgba(0,0,0,0)",
                    ),
                    legend=dict(title="", orientation="h", yanchor="bottom", y=-0.05, xanchor="center", x=0.5),
                )

            style_plotly(fig_sc, height=400)
            st.plotly_chart(fig_sc, use_container_width=True)

    with col_rad:
        with st.container(border=True):
            st.markdown("#### Komparasi Profil Segmen (Radar Chart)")
            r1, r2 = st.columns(2)
            seg_a = r1.selectbox("Segmen A", all_segments, index=0, key="radar_seg_a")
            seg_b = r2.selectbox("Segmen B", all_segments, index=min(1, len(all_segments) - 1), key="radar_seg_b")

            radar_cols = [
                "monetary",
                "frequency",
                "avg_basket_value",
                "disc_ratio",
                "redemption_rate",
                "private_brand_ratio",
            ]
            radar_labels = [
                "Monetary",
                "Frequency",
                "Avg Basket",
                "Disc Ratio",
                "Redemption",
                "Private Brand",
            ]

            seg_means = hh_df.groupby("segment_name")[radar_cols].mean()
            denom = (seg_means.max() - seg_means.min()).replace(0, 1)
            seg_norm = ((seg_means - seg_means.min()) / denom) * 100

            fig_radar = go.Figure()
            for s_name in [seg_a, seg_b]:
                r_vals = seg_norm.loc[s_name, radar_cols].tolist()
                raw_vals = seg_means.loc[s_name, radar_cols].tolist()
                fig_radar.add_trace(
                    go.Scatterpolar(
                        r=r_vals + [r_vals[0]],
                        theta=radar_labels + [radar_labels[0]],
                        fill="toself",
                        name=s_name,
                        line=dict(color=seg_color_map.get(s_name, "#2D6A4F"), width=2.4),
                        opacity=0.65,
                        customdata=raw_vals + [raw_vals[0]],
                        hovertemplate=(
                            "<b>%{theta}</b><br>"
                            "Skor Relatif: %{r:.1f}/100<br>"
                            "Rata-rata Aktual: %{customdata:,.3f}"
                            "<extra></extra>"
                        ),
                    )
                )

            fig_radar.update_layout(
                polar=dict(
                    bgcolor="rgba(0,0,0,0)",
                    radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(19,42,19,0.1)"),
                ),
                legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
            )
            style_plotly(fig_radar, height=400)
            st.plotly_chart(fig_radar, use_container_width=True)

    col_dept, col_brand = st.columns([1.3, 1])

    with col_dept:
        with st.container(border=True):
            st.markdown("#### Komposisi Top Departemen per Segmen")
            top_depts = (
                prod_filt.groupby("department")["sales_value"]
                .sum()
                .sort_values(ascending=False)
                .head(5)
                .index.tolist()
            )
            pm_tmp = prod_filt.copy()
            pm_tmp["dept_group"] = np.where(pm_tmp["department"].isin(top_depts), pm_tmp["department"], "OTHERS")
            dept_agg = pm_tmp.groupby(["segment_name", "dept_group"], as_index=False)["sales_value"].sum()
            dept_totals = dept_agg.groupby("segment_name")["sales_value"].transform("sum")
            dept_agg["share_pct"] = (dept_agg["sales_value"] / dept_totals.replace(0, 1)) * 100

            fig_dept = px.bar(
                dept_agg,
                y="segment_name",
                x="share_pct",
                color="dept_group",
                orientation="h",
                barmode="stack",
                color_discrete_sequence=["#2D6A4F", "#52B788", "#E9C46A", "#E76F51", "#264653", "#A8B8AC"],
                labels={"share_pct": "Porsi Penjualan (%)", "segment_name": "", "dept_group": "Departemen"},
            )
            fig_dept.update_traces(
                hovertemplate="<b>%{y}</b><br>%{fullData.name}: %{x:.1f}%<extra></extra>"
            )
            fig_dept.update_layout(
                xaxis=dict(range=[0, 100]),
                legend=dict(orientation="h", yanchor="bottom", y=-0.30, xanchor="center", x=0.5),
            )
            style_plotly(fig_dept, height=340)
            st.plotly_chart(fig_dept, use_container_width=True)

    with col_brand:
        with st.container(border=True):
            st.markdown("#### Rasio Private vs National Brand")
            bm_tmp = prod_filt.copy()
            bm_tmp["brand_group"] = np.where(
                bm_tmp["brand"].str.lower().str.contains("private", na=False),
                "Private Brand",
                "National Brand",
            )
            brand_agg = bm_tmp.groupby(["segment_name", "brand_group"], as_index=False)["sales_value"].sum()
            brand_totals = brand_agg.groupby("segment_name")["sales_value"].transform("sum")
            brand_agg["share_pct"] = (brand_agg["sales_value"] / brand_totals.replace(0, 1)) * 100

            fig_brand = px.bar(
                brand_agg,
                y="segment_name",
                x="share_pct",
                color="brand_group",
                orientation="h",
                barmode="stack",
                color_discrete_map={"Private Brand": "#2D6A4F", "National Brand": "#E9C46A"},
                labels={"share_pct": "Porsi Penjualan (%)", "segment_name": "", "brand_group": "Merek"},
            )
            fig_brand.update_traces(
                texttemplate="%{x:.1f}%",
                textposition="inside",
                hovertemplate="<b>%{y}</b><br>%{fullData.name}: %{x:.1f}%<extra></extra>",
            )
            fig_brand.update_layout(
                xaxis=dict(range=[0, 100]),
                legend=dict(orientation="h", yanchor="bottom", y=-0.30, xanchor="center", x=0.5),
            )
            style_plotly(fig_brand, height=340)
            st.plotly_chart(fig_brand, use_container_width=True)

    priv_only = brand_agg[brand_agg["brand_group"] == "Private Brand"]
    if not priv_only.empty:
        top_priv_seg = priv_only.sort_values("share_pct", ascending=False).iloc[0]
        priv_text = (
            f"Segmen <b>{top_priv_seg['segment_name']}</b> paling reseptif terhadap produk "
            f"<b>Private Brand</b> ({top_priv_seg['share_pct']:.1f}% dari omzetnya), "
            f"sehingga cocok untuk paket bundel merek toko bermargin lebih tinggi."
        )
    else:
        priv_text = "Gunakan Radar Chart dan komposisi departemen untuk membedakan penawaran tiap segmen."

    dom_dept_top = top_depts[0] if top_depts else "utama"
    render_insight(
        f"Departemen <b>{dom_dept_top}</b> mendominasi keranjang belanja pada segmen terpilih. {priv_text}"
    )


# ==============================================================================
# TAB 3 — CAMPAIGN & COUPON DEEP-DIVE
# ==============================================================================
with tab3:
    col_hm, col_sc_disc = st.columns([1.05, 1.15])

    with col_hm:
        with st.container(border=True):
            st.markdown("#### Heatmap Efektivitas (`segment_name × campaign_type`)")
            pivot_hm = (
                camp_filt.pivot(index="segment_name", columns="campaign_type", values="redemption_rate")
                .fillna(0)
                * 100
            )
            z_vals = pivot_hm.values
            text_vals = [[f"{v:.2f}%" for v in row] for row in z_vals]

            fig_hm = go.Figure(
                data=go.Heatmap(
                    z=z_vals,
                    x=pivot_hm.columns.tolist(),
                    y=pivot_hm.index.tolist(),
                    text=text_vals,
                    texttemplate="%{text}",
                    textfont=dict(size=13, color="#132A13"),
                    colorscale=GREEN_CREAM_SCALE,
                    colorbar=dict(title="Redemption (%)"),
                    hovertemplate=(
                        "Segmen: <b>%{y}</b><br>"
                        "Tipe Kampanye: <b>%{x}</b><br>"
                        "Redemption Rate: <b>%{z:.2f}%</b>"
                        "<extra></extra>"
                    ),
                )
            )
            fig_hm.update_layout(xaxis_title="Tipe Kampanye", yaxis_title="")
            style_plotly(fig_hm, height=390)
            st.plotly_chart(fig_hm, use_container_width=True)

    with col_sc_disc:
        with st.container(border=True):
            st.markdown("#### Rasio Diskon vs Avg Basket Value")
            fig_disc = px.scatter(
                hh_filt,
                x="disc_ratio",
                y="avg_basket_value",
                color="segment_name",
                color_discrete_map=seg_color_map,
                custom_data=["household_id", "monetary", "frequency"],
                opacity=0.68,
                labels={"disc_ratio": "Rasio Diskon", "avg_basket_value": "Avg Basket Value ($)", "segment_name": ""},
            )
            fig_disc.update_traces(
                marker=dict(size=6),
                hovertemplate=(
                    "<b>HH ID: %{customdata[0]}</b><br>"
                    "Rasio Diskon: %{x:.1%}<br>"
                    "Avg Basket: $%{y:,.2f}<br>"
                    "Monetary: $%{customdata[1]:,.0f} | Freq: %{customdata[2]:,}"
                    "<extra></extra>"
                ),
            )

            valid_xy = hh_filt[["disc_ratio", "avg_basket_value"]].dropna()
            corr_val = 0.0
            if len(valid_xy) >= 2:
                slope, intercept = np.polyfit(valid_xy["disc_ratio"], valid_xy["avg_basket_value"], 1)
                x_line = np.linspace(valid_xy["disc_ratio"].min(), valid_xy["disc_ratio"].max(), 50)
                y_line = slope * x_line + intercept
                corr_val = float(valid_xy["disc_ratio"].corr(valid_xy["avg_basket_value"]))
                fig_disc.add_trace(
                    go.Scatter(
                        x=x_line,
                        y=y_line,
                        mode="lines",
                        name=f"Tren Linear (r = {corr_val:.2f})",
                        line=dict(color="#132A13", width=2.2, dash="dash"),
                        hovertemplate="Tren Linear<br>Diskon: %{x:.1%}<br>Estimasi Basket: $%{y:,.2f}<extra></extra>",
                    )
                )

            fig_disc.update_xaxes(tickformat=".0%")
            fig_disc.update_layout(
                legend=dict(orientation="h", yanchor="bottom", y=-0.24, xanchor="center", x=0.5)
            )
            style_plotly(fig_disc, height=390)
            st.plotly_chart(fig_disc, use_container_width=True)

    best_pair = camp_filt.sort_values("redemption_rate", ascending=False).iloc[0]
    render_insight(
        f"Kombinasi paling efektif saat ini adalah <b>{best_pair['segment_name']} × {best_pair['campaign_type']}</b> "
        f"dengan <i>redemption rate</i> <b>{best_pair['redemption_rate']*100:.2f}%</b> "
        f"({int(best_pair['redeemed_hh']):,} dari {int(best_pair['targeted_hh']):,} rumah tangga). "
        f"Korelasi antara rasio diskon dan nilai keranjang tercatat <b>r = {corr_val:.2f}</b>."
    )

    with st.container(border=True):
        st.markdown("#### 📥 Ekspor Daftar Target `household_id` Siap Eksekusi")
        e1, e2 = st.columns([2.2, 1])
        export_segs = e1.multiselect(
            "Pilih Segmen Target Kampanye",
            options=all_segments,
            default=selected_segments,
            key="export_target_segs",
        )
        export_df = hh_df[hh_df["segment_name"].isin(export_segs)].copy()
        export_df["recommended_campaign"] = export_df["segment_name"].apply(lambda s: best_campaign_for_segment(s)[0])
        export_cols = [
            "household_id",
            "segment_name",
            "recommended_campaign",
            "pred_redeem_prob",
            "monetary",
            "frequency",
            "recency_days",
            "avg_basket_value",
            "disc_ratio",
        ]
        export_cols = [c for c in export_cols if c in export_df.columns]
        export_ready = export_df[export_cols].sort_values(
            by="pred_redeem_prob" if "pred_redeem_prob" in export_cols else "monetary",
            ascending=False,
        )

        e2.write("")
        e2.download_button(
            label=f"⬇️ Download CSV ({len(export_ready):,} HH)",
            data=export_ready.to_csv(index=False).encode("utf-8"),
            file_name="fresh_market_target_households.csv",
            mime="text/csv",
            use_container_width=True,
        )
        st.dataframe(export_ready.head(50), use_container_width=True, hide_index=True)


# ==============================================================================
# TAB 4 — WHAT-IF TARGETING & HOUSEHOLD SIMULATOR
# ==============================================================================
with tab4:
    sub_tab_lookup, sub_tab_sim = st.tabs([
        "🔍 Household Lookup & Scoring",
        "🧮 Targeting Simulator",
    ])

    with sub_tab_lookup:
        input_mode = st.radio(
            "Pilih Mode Pencarian / Simulasi",
            ["Pilih household_id Eksisting", "Geser Slider Profil (What-If)"],
            horizontal=True,
        )

        col_in, col_out = st.columns([1.15, 1])

        if input_mode == "Pilih household_id Eksisting":
            with col_in:
                with st.container(border=True):
                    st.markdown("#### Cari Rumah Tangga")
                    sel_hh_id = st.selectbox("Pilih `household_id`", hh_df["household_id"].tolist(), index=0)
                    row = hh_df[hh_df["household_id"] == sel_hh_id].iloc[0]

                    p1, p2 = st.columns(2)
                    p1.metric("Recency", f"{int(row['recency_days'])} hari")
                    p2.metric("Frequency", f"{int(row['frequency'])} baskets")
                    p3, p4 = st.columns(2)
                    p3.metric("Monetary", f"${row['monetary']:,.2f}")
                    p4.metric("Disc Ratio", f"{row['disc_ratio']*100:.1f}%")
                    st.caption(
                        f"Usia: **{row.get('age', 'Unknown')}** | Income: **{row.get('income', 'Unknown')}** | "
                        f"Komposisi: **{row.get('household_comp', 'Unknown')}** | Dept Dominan: **{row.get('dominant_dept', 'UNKNOWN')}**"
                    )

            pred_seg = row["segment_name"]
            pred_prob = float(row["pred_redeem_prob"]) if "pred_redeem_prob" in row else float(row["redemption_rate"])
            rec_camp, rec_rate = best_campaign_for_segment(pred_seg)
            distance_note = "Data aktual pada dataset terklasterisasi."

        else:
            with col_in:
                with st.container(border=True):
                    st.markdown("#### Profil Pelanggan Manual (What-If)")
                    in_rec = st.slider(
                        "Recency (hari sejak belanja terakhir)",
                        min_value=0,
                        max_value=int(max(hh_df["recency_days"].max(), 365)),
                        value=int(hh_df["recency_days"].median()),
                    )
                    in_freq = st.slider(
                        "Frequency (jumlah keranjang belanja)",
                        min_value=1,
                        max_value=int(max(hh_df["frequency"].quantile(0.98), 100)),
                        value=int(hh_df["frequency"].median()),
                    )
                    in_mon = st.slider(
                        "Monetary (total nilai belanja $)",
                        min_value=10.0,
                        max_value=float(round(hh_df["monetary"].quantile(0.98), 0)),
                        value=float(round(hh_df["monetary"].median(), 0)),
                        step=10.0,
                    )
                    in_disc = st.slider(
                        "Disc Ratio (proporsi diskon)",
                        min_value=0.0,
                        max_value=0.60,
                        value=float(round(hh_df["disc_ratio"].median(), 2)),
                        step=0.01,
                    )

            feat_cols = ["recency_days", "frequency", "monetary", "disc_ratio"]
            means = hh_df[feat_cols].mean()
            stds = hh_df[feat_cols].std().replace(0, 1)

            centroids = hh_df.groupby("segment_name")[feat_cols].mean()
            centroids_z = (centroids - means) / stds
            user_vec_z = (
                pd.Series({"recency_days": in_rec, "frequency": in_freq, "monetary": in_mon, "disc_ratio": in_disc})
                - means
            ) / stds
            dists = np.sqrt(((centroids_z - user_vec_z) ** 2).sum(axis=1))

            pred_seg = dists.idxmin()
            min_dist = float(dists.min())
            seg_sub = hh_df[hh_df["segment_name"] == pred_seg]
            pred_prob = float(seg_sub["pred_redeem_prob"].mean()) if "pred_redeem_prob" in seg_sub.columns else float(seg_sub["is_redeemer"].mean())
            rec_camp, rec_rate = best_campaign_for_segment(pred_seg)
            distance_note = f"Jarak Euclidean terstandarisasi ke centroid segmen: {min_dist:.2f}"

        with col_out:
            with st.container(border=True):
                st.markdown("#### Hasil Prediksi & Rekomendasi")
                st.markdown(
                    f"""
                    <div class="pred-card">
                        <h3>🏷️ {pred_seg}</h3>
                        <p><b>Rekomendasi Kampanye:</b> <code>{rec_camp}</code> (histori redemption <b>{rec_rate*100:.2f}%</b>)</p>
                        <p><b>Skor Probabilitas Redeem:</b> <b>{pred_prob*100:.1f}%</b></p>
                        <p style="font-size:0.83rem; color:#52796F; margin-top:0.5rem;">{distance_note}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                fig_gauge = go.Figure(
                    go.Indicator(
                        mode="gauge+number",
                        value=pred_prob * 100,
                        number={"suffix": "%", "font": {"size": 30, "color": "#132A13"}},
                        title={"text": "Propensity Penebusan Kupon"},
                        gauge={
                            "axis": {"range": [0, 100]},
                            "bar": {"color": "#2D6A4F"},
                            "bgcolor": "#F3F4F6",
                            "steps": [
                                {"range": [0, 30], "color": "#F6F8F6"},
                                {"range": [30, 65], "color": "#D8E8D8"},
                                {"range": [65, 100], "color": "#95D5B2"},
                            ],
                        },
                    )
                )
                style_plotly(fig_gauge, height=250, margin=dict(l=20, r=20, t=45, b=10))
                st.plotly_chart(fig_gauge, use_container_width=True)

    with sub_tab_sim:
        st.info(
            "ℹ️ **Catatan Simulasi:** Angka di bawah ini adalah **simulasi skenario berbasis data historis** "
            "(rata-rata *avg_basket_value* dan *disc_ratio* per segmen), **bukan perhitungan laba bersih** "
            "ataupun jaminan hasil kampanye di masa depan."
        )

        sc_col1, sc_col2 = st.columns([1, 1.45])

        with sc_col1:
            with st.container(border=True):
                st.markdown("#### Atur Skenario Kampanye")
                sim_segs = st.multiselect(
                    "Kombinasi Segmen Target",
                    options=all_segments,
                    default=all_segments[:2] if len(all_segments) >= 2 else all_segments,
                    key="sim_segs",
                )
                target_resp = st.slider("Asumsi Response Rate — Targeted (%)", 1.0, 50.0, 15.0, 0.5) / 100.0
                mass_resp = st.slider("Asumsi Response Rate — Mass Blast (%)", 1.0, 30.0, 6.0, 0.5) / 100.0
                op_cost = st.slider("Biaya Kirim / Distribusi per HH ($)", 0.0, 5.0, 0.50, 0.10)

        if not sim_segs:
            st.warning("Pilih minimal 1 segmen target untuk menjalankan simulasi.")
        else:
            n_mass = len(hh_df)
            est_sales_mass = (n_mass * mass_resp) * hh_df["avg_basket_value"].mean()
            disc_burden_mass = (est_sales_mass * hh_df["disc_ratio"].mean()) + (n_mass * op_cost)

            t_df = hh_df[hh_df["segment_name"].isin(sim_segs)]
            n_target = len(t_df)
            est_sales_target = (n_target * target_resp) * t_df["avg_basket_value"].mean()
            disc_burden_target = (est_sales_target * t_df["disc_ratio"].mean()) + (n_target * op_cost)

            savings = disc_burden_mass - disc_burden_target
            reach_cut = ((n_mass - n_target) / max(n_mass, 1)) * 100

            with sc_col2:
                m1, m2, m3 = st.columns(3)
                with m1:
                    render_kpi_card(
                        "Jangkauan Targeted",
                        f"{n_target:,} HH",
                        f"Hemat jangkauan {reach_cut:.1f}% vs Mass",
                        accent="#264653",
                    )
                with m2:
                    render_kpi_card(
                        "Penghematan Beban Diskon",
                        fmt_currency_short(savings),
                        f"Beban Targeted: {fmt_currency_short(disc_burden_target)}",
                        accent="#2D6A4F",
                    )
                with m3:
                    render_kpi_card(
                        "Potensi Penjualan Targeted",
                        fmt_currency_short(est_sales_target),
                        f"vs Mass Blast: {fmt_currency_short(est_sales_mass)}",
                        accent="#E9C46A",
                    )

                with st.container(border=True):
                    comp_df = pd.DataFrame({
                        "Metrik": [
                            "Potensi Penjualan ($)",
                            "Potensi Penjualan ($)",
                            "Beban Diskon & Distribusi ($)",
                            "Beban Diskon & Distribusi ($)",
                        ],
                        "Strategi": ["Targeted Campaign", "Mass Blast", "Targeted Campaign", "Mass Blast"],
                        "Nilai": [est_sales_target, est_sales_mass, disc_burden_target, disc_burden_mass],
                    })
                    fig_sim = px.bar(
                        comp_df,
                        x="Metrik",
                        y="Nilai",
                        color="Strategi",
                        barmode="group",
                        text_auto="$,.0f",
                        color_discrete_map={"Targeted Campaign": "#2D6A4F", "Mass Blast": "#A8B8AC"},
                    )
                    fig_sim.update_layout(
                        xaxis_title="",
                        yaxis_title="Nilai ($)",
                        legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
                    )
                    style_plotly(fig_sim, height=300)
                    st.plotly_chart(fig_sim, use_container_width=True)
