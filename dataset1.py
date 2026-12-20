import os
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ==============================================================================
# KONFIGURASI HALAMAN (WAJIB PERINTAH STREAMLIT PERTAMA)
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
            padding-top: 4rem !important;
            padding-bottom: 2.5rem;
            max-width: 1400px;
        }

        header[data-testid="stHeader"] {
            background: rgba(0, 0, 0, 0);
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


def resolve_artifact_dir() -> Path:
    script_dir = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
    candidates = [
        script_dir / "output_artifacts",
        script_dir,
        script_dir / "output_final",
        script_dir / "data",
    ]
    marker_files = ["clean_households_clustered.csv", "hh_master_clustered.csv"]
    for cand in candidates:
        if any((cand / m).exists() for m in marker_files):
            return cand
    return script_dir / "output_artifacts"


def read_first_existing(base_dir: Path, filenames: list[str]) -> pd.DataFrame:
    for fname in filenames:
        path = base_dir / fname
        if path.exists():
            return pd.read_csv(path)
    raise FileNotFoundError(f"Tidak ditemukan salah satu file: {filenames} di {base_dir}")


# ==============================================================================
# LOAD ARTIFACTS (CSV & PKL DARI output_artifacts/)
# ==============================================================================
@st.cache_resource(show_spinner=False)
def load_pkl_models(base_dir_str: str) -> dict:
    """Muat file .pkl dari output_artifacts tanpa memicu panggilan UI sebelum set_page_config."""
    base_dir = Path(base_dir_str)
    models = {}
    errors = []

    file_candidates = {
        "kproto": ["kproto_model.pkl", "kprototypes_model.pkl"],
        "scaler": ["scaler.pkl"],
        "meta": ["simulator_meta.pkl"],
        "logit": ["logit_balanced_model.pkl"],
        "logit_scaler": ["logit_scaler.pkl"],
    }

    for key, names in file_candidates.items():
        for fname in names:
            fpath = base_dir / fname
            if fpath.exists():
                try:
                    models[key] = joblib.load(fpath)
                except Exception as e:
                    errors.append(f"{fname}: {e}")
                break

    if errors:
        models["load_error"] = " | ".join(errors)
    return models


@st.cache_data(show_spinner=False)
def load_all_data(base_dir_str: str):
    base_dir = Path(base_dir_str)

    hh = read_first_existing(base_dir, ["clean_households_clustered.csv", "hh_master_clustered.csv"])
    weekly = read_first_existing(base_dir, ["weekly_trends.csv", "weekly_trend.csv"])
    prod_mix = read_first_existing(base_dir, ["segment_product_mix.csv"])
    camp_mat = read_first_existing(base_dir, ["segment_campaign_matrix.csv", "segment_campaign_efficiency.csv"])

    curation_path = base_dir / "coupon_curation_guide.csv"
    curation_df = pd.read_csv(curation_path) if curation_path.exists() else pd.DataFrame()

    # --- Normalisasi clean_households_clustered.csv ---
    hh["household_id"] = hh["household_id"].astype(str)
    hh["segment_name"] = hh["segment_name"].fillna("Unknown").astype(str)

    if "avg_basket_value" not in hh.columns:
        hh["avg_basket_value"] = hh["monetary"] / hh["frequency"].replace(0, 1)
    if "disc_ratio" not in hh.columns:
        hh["disc_ratio"] = 0.0
    hh["disc_ratio"] = pd.to_numeric(hh["disc_ratio"], errors="coerce").fillna(0.0)

    if "redemption_rate" not in hh.columns:
        if "campaign_redemption_rate" in hh.columns:
            hh["redemption_rate"] = hh["campaign_redemption_rate"]
        else:
            hh["redemption_rate"] = 0.0
    hh["redemption_rate"] = pd.to_numeric(hh["redemption_rate"], errors="coerce").fillna(0.0)

    if "is_redeemer" not in hh.columns:
        if "has_redeemed" in hh.columns:
            hh["is_redeemer"] = hh["has_redeemed"]
        else:
            hh["is_redeemer"] = (hh["redemption_rate"] > 0).astype(int)
    hh["is_redeemer"] = pd.to_numeric(hh["is_redeemer"], errors="coerce").fillna(0.0)

    if "private_brand_ratio" not in hh.columns:
        if "private_brand_share" in hh.columns:
            hh["private_brand_ratio"] = hh["private_brand_share"]
        else:
            hh["private_brand_ratio"] = 0.0
    hh["private_brand_ratio"] = pd.to_numeric(hh["private_brand_ratio"], errors="coerce").fillna(0.0)

    if "dominant_dept" not in hh.columns and "top_department" in hh.columns:
        hh["dominant_dept"] = hh["top_department"]
    if "total_discount" not in hh.columns and "total_disc" in hh.columns:
        hh["total_discount"] = hh["total_disc"]
    if "pred_redeem_prob" not in hh.columns:
        for col_cand in ["redeem_prob_logit", "redeem_prob_balanced", "redeem_prob"]:
            if col_cand in hh.columns:
                hh["pred_redeem_prob"] = hh[col_cand]
                break

    for c in ["age", "income", "household_comp", "dominant_dept"]:
        if c in hh.columns:
            hh[c] = hh[c].fillna("Unknown").astype(str)

    # --- Normalisasi weekly_trends.csv ---
    if "week" not in weekly.columns:
        for cand in ["week_no", "WEEK_NO", "week_num"]:
            if cand in weekly.columns:
                weekly = weekly.rename(columns={cand: "week"})
                break
    if "sales_value" not in weekly.columns and "total_sales" in weekly.columns:
        weekly["sales_value"] = weekly["total_sales"]
    if "total_discount" not in weekly.columns:
        weekly["total_discount"] = weekly["total_disc"] if "total_disc" in weekly.columns else 0.0
    if "n_baskets" not in weekly.columns:
        weekly["n_baskets"] = weekly["total_baskets"] if "total_baskets" in weekly.columns else 0.0
    if "segment_name" not in weekly.columns:
        weekly["segment_name"] = "All Segments"
    else:
        weekly["segment_name"] = weekly["segment_name"].fillna("Unknown").astype(str)

    # --- Normalisasi segment_product_mix.csv ---
    prod_mix["segment_name"] = prod_mix["segment_name"].fillna("Unknown").astype(str)
    if "department" not in prod_mix.columns and "DEPARTMENT" in prod_mix.columns:
        prod_mix["department"] = prod_mix["DEPARTMENT"]
    prod_mix["department"] = prod_mix["department"].fillna("UNKNOWN").astype(str)
    if "sales_value" not in prod_mix.columns and "total_sales" in prod_mix.columns:
        prod_mix["sales_value"] = prod_mix["total_sales"]

    # --- Normalisasi segment_campaign_matrix.csv ---
    camp_mat["segment_name"] = camp_mat["segment_name"].fillna("Unknown").astype(str)
    camp_mat["campaign_type"] = camp_mat["campaign_type"].fillna("Unknown").astype(str)

    if "pair_redemption_rate_%" not in camp_mat.columns and "redemption_rate" in camp_mat.columns:
        max_rr = camp_mat["redemption_rate"].max()
        camp_mat["pair_redemption_rate_%"] = camp_mat["redemption_rate"] * (100.0 if max_rr <= 1.0 else 1.0)
    elif "pair_redemption_rate_%" not in camp_mat.columns:
        camp_mat["pair_redemption_rate_%"] = 0.0

    if "hh_redemption_rate_%" not in camp_mat.columns:
        camp_mat["hh_redemption_rate_%"] = camp_mat["pair_redemption_rate_%"]

    if "n_targeted_pairs" not in camp_mat.columns:
        for col_cand in ["targeted_hh", "total_targeted"]:
            if col_cand in camp_mat.columns:
                camp_mat["n_targeted_pairs"] = camp_mat[col_cand]
                break
    if "n_redeemed_pairs" not in camp_mat.columns:
        for col_cand in ["redeemed_hh", "total_redeemed"]:
            if col_cand in camp_mat.columns:
                camp_mat["n_redeemed_pairs"] = camp_mat[col_cand]
                break

    return hh, weekly, prod_mix, camp_mat, curation_df


ARTIFACT_DIR = resolve_artifact_dir()

try:
    hh_df, weekly_df, prod_mix_df, camp_mat_df, curation_df = load_all_data(str(ARTIFACT_DIR))
except FileNotFoundError as exc:
    st.error(
        f"File CSV tidak ditemukan: {exc}\n\n"
        "Pastikan file di folder `output_artifacts/` tersedia: "
        "`clean_households_clustered.csv`, `weekly_trends.csv`, `segment_product_mix.csv`, "
        "dan `segment_campaign_matrix.csv`."
    )
    st.stop()

pkl_models = load_pkl_models(str(ARTIFACT_DIR))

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
if "All Segments" in weekly_df["segment_name"].unique():
    weekly_filt = weekly_df.copy()
else:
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
    best = sub.sort_values("pair_redemption_rate_%", ascending=False).iloc[0]
    return str(best["campaign_type"]), float(best["pair_redemption_rate_%"])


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
    total_sales = float(hh_filt["monetary"].sum())
    active_hh = int(hh_filt["household_id"].nunique())
    total_baskets = float(hh_filt["frequency"].sum())

    total_disc = (
        float(hh_filt["total_discount"].sum())
        if "total_discount" in hh_filt.columns
        else float(weekly_filt["total_discount"].sum())
    )
    if "total_gross" in hh_filt.columns and hh_filt["total_gross"].sum() > 0:
        disc_pct = (total_disc / hh_filt["total_gross"].sum()) * 100
    else:
        disc_pct = (total_disc / max(total_sales + total_disc, 1e-9)) * 100

    avg_red_pct = float(hh_filt["redemption_rate"].mean() * 100) if not hh_filt.empty else 0.0
    share_hh_pct = (active_hh / max(hh_df["household_id"].nunique(), 1)) * 100
    redeemer_share_pct = float(hh_filt["is_redeemer"].mean() * 100) if not hh_filt.empty else 0.0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Total Penjualan",
            fmt_currency_short(total_sales),
            f"{total_baskets:,.0f} keranjang belanja",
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
            "Rasio Diskon vs Gross",
            f"{disc_pct:.2f}%",
            f"Total diskon {fmt_currency_short(total_disc)}",
            accent="#E9C46A",
        )
    with c4:
        render_kpi_card(
            "Proporsi Redeemer (CR)",
            f"{redeemer_share_pct:.2f}%",
            f"Avg campaign redemption: {avg_red_pct:.2f}%",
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

            hover_texts = [
                f"<b>{r['segment_name']}</b><br>"
                f"Omzet: ${r['total_sales']:,.0f}<br>"
                f"Rumah Tangga: {int(r['n_hh']):,}<br>"
                f"Avg Basket: ${r['avg_basket']:,.2f}"
                for _, r in seg_rev.iterrows()
            ]

            fig_donut = go.Figure(
                data=[
                    go.Pie(
                        labels=seg_rev["segment_name"],
                        values=seg_rev["total_sales"],
                        hole=0.56,
                        marker=dict(colors=[seg_color_map[s] for s in seg_rev["segment_name"]]),
                        textposition="inside",
                        textinfo="percent",
                        hovertext=hover_texts,
                        hovertemplate="%{hovertext} (%{percent})<extra></extra>",
                    )
                ]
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

    if not seg_rev.empty and not weekly_agg.empty:
        top_seg_row = seg_rev.iloc[0]
        top_seg_share = (top_seg_row["total_sales"] / max(total_sales, 1e-9)) * 100
        peak_week_row = weekly_agg.sort_values("sales_value", ascending=False).iloc[0]
        render_insight(
            f"Segmen <b>{top_seg_row['segment_name']}</b> menyumbang <b>{top_seg_share:.1f}%</b> "
            f"({fmt_currency_short(top_seg_row['total_sales'])}) dari total penjualan terfilter. "
            f"Puncak penjualan tercatat pada <b>Minggu ke-{int(peak_week_row['week'])}</b> "
            f"({fmt_currency_short(peak_week_row['sales_value'])}); fokuskan retensi pada segmen inti "
            f"sembari menjaga efisiensi diskon di luar periode puncak."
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
            y_col = a2.selectbox(
                "Sumbu Y", axis_keys, index=min(1, len(axis_keys) - 1), format_func=lambda k: axis_map[k]
            )
            z_col = a3.selectbox(
                "Sumbu Z (3D)", axis_keys, index=min(2, len(axis_keys) - 1), format_func=lambda k: axis_map[k]
            )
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

            radar_spec = [
                ("monetary", "Monetary"),
                ("frequency", "Frequency"),
                ("avg_basket_value", "Avg Basket"),
                ("disc_ratio", "Disc Ratio"),
                ("redemption_rate", "Redemption"),
                ("private_brand_ratio", "Private Brand"),
            ]
            radar_cols = [c for c, _ in radar_spec if c in hh_df.columns]
            radar_labels = [lbl for c, lbl in radar_spec if c in hh_df.columns]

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
            if "brand" in prod_filt.columns:
                bm_tmp = prod_filt.copy()
                bm_tmp["brand_group"] = np.where(
                    bm_tmp["brand"].astype(str).str.lower().str.contains("private", na=False),
                    "Private Brand",
                    "National Brand",
                )
                brand_agg = bm_tmp.groupby(["segment_name", "brand_group"], as_index=False)["sales_value"].sum()
                brand_totals = brand_agg.groupby("segment_name")["sales_value"].transform("sum")
                brand_agg["share_pct"] = (brand_agg["sales_value"] / brand_totals.replace(0, 1)) * 100
            else:
                b_seg = hh_filt.groupby("segment_name", as_index=False)["private_brand_ratio"].mean()
                b_seg["Private Brand"] = b_seg["private_brand_ratio"] * 100
                b_seg["National Brand"] = (1 - b_seg["private_brand_ratio"]) * 100
                brand_agg = b_seg.melt(
                    id_vars="segment_name",
                    value_vars=["Private Brand", "National Brand"],
                    var_name="brand_group",
                    value_name="share_pct",
                )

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
            f"<b>Private Brand</b> (<b>{top_priv_seg['share_pct']:.1f}%</b>), "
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
            denom_choice = st.radio(
                "Basis Denominator Redemption Rate",
                ["Pair Level (HH × Campaign)", "Unique HH Level"],
                horizontal=True,
                key="hm_denom_choice",
            )
            rr_col = "pair_redemption_rate_%" if "Pair" in denom_choice else "hh_redemption_rate_%"

            if camp_filt.empty:
                st.info("Tidak ada data kampanye untuk kombinasi filter saat ini.")
            else:
                pivot_hm = (
                    camp_filt.pivot(index="segment_name", columns="campaign_type", values=rr_col)
                    .fillna(0.0)
                )
                z_vals = pivot_hm.values
                text_vals = [[f"{v:.2f}%" for v in r] for r in z_vals]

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
                style_plotly(fig_hm, height=360)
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
                labels={
                    "disc_ratio": "Rasio Diskon",
                    "avg_basket_value": "Avg Basket Value ($)",
                    "segment_name": "",
                },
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
            style_plotly(fig_disc, height=400)
            st.plotly_chart(fig_disc, use_container_width=True)

    if not camp_filt.empty:
        best_pair = camp_filt.sort_values(rr_col, ascending=False).iloc[0]
        pair_detail = ""
        if "n_redeemed_pairs" in best_pair and "n_targeted_pairs" in best_pair:
            pair_detail = (
                f" ({int(best_pair['n_redeemed_pairs']):,} dari "
                f"{int(best_pair['n_targeted_pairs']):,} pasangan target)"
            )
        render_insight(
            f"Kombinasi paling efektif saat ini adalah <b>{best_pair['segment_name']} × {best_pair['campaign_type']}</b> "
            f"dengan <i>redemption rate</i> <b>{best_pair[rr_col]:.2f}%</b>{pair_detail}. "
            f"Korelasi antara rasio diskon dan nilai keranjang tercatat <b>r = {corr_val:.2f}</b>."
        )

    if not curation_df.empty:
        with st.container(border=True):
            st.markdown("#### 🎟️ Panduan Kurasi Kupon & Afinitas Kategori per Segmen")
            cur_filt = curation_df[curation_df["segment_name"].isin(selected_segments)]
            st.dataframe(cur_filt, use_container_width=True, hide_index=True)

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
        sort_col = "pred_redeem_prob" if "pred_redeem_prob" in export_cols else "monetary"
        export_ready = export_df[export_cols].sort_values(by=sort_col, ascending=False)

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
                    p4.metric("Disc Ratio", f"{row['disc_ratio'] * 100:.1f}%")
                    st.caption(
                        f"Usia: **{row.get('age', 'Unknown')}** | Income: **{row.get('income', 'Unknown')}** | "
                        f"Komposisi: **{row.get('household_comp', 'Unknown')}** | "
                        f"Dept Dominan: **{row.get('dominant_dept', 'UNKNOWN')}**"
                    )

            pred_seg = str(row["segment_name"])
            if "pred_redeem_prob" in row and pd.notna(row["pred_redeem_prob"]):
                pred_prob = float(row["pred_redeem_prob"])
            else:
                pred_prob = float(row["redemption_rate"])
            rec_camp, rec_rate = best_campaign_for_segment(pred_seg)
            active_rec = float(row["recency_days"])
            active_freq = float(row["frequency"])
            active_mon = float(row["monetary"])
            active_disc = float(row["disc_ratio"])
            distance_note = "Data aktual pada dataset terklasterisasi."

        else:
            # --- FIX: SLIDER INPUT WHAT-IF (in_rec, in_freq, in_mon, in_disc) ---
            with col_in:
                with st.container(border=True):
                    st.markdown("#### Atur Profil Pelanggan (What-If)")

                    rec_min = int(hh_df["recency_days"].min())
                    rec_max = int(hh_df["recency_days"].max())
                    if rec_max <= rec_min:
                        rec_max = rec_min + 1
                    rec_med = int(np.clip(hh_df["recency_days"].median(), rec_min, rec_max))

                    freq_min = int(hh_df["frequency"].min())
                    freq_max = int(hh_df["frequency"].max())
                    if freq_max <= freq_min:
                        freq_max = freq_min + 1
                    freq_med = int(np.clip(hh_df["frequency"].median(), freq_min, freq_max))

                    mon_min = float(hh_df["monetary"].min())
                    mon_max = float(hh_df["monetary"].max())
                    if mon_max <= mon_min:
                        mon_max = mon_min + 10.0
                    mon_med = float(np.clip(hh_df["monetary"].median(), mon_min, mon_max))

                    disc_max = float(min(100.0, max(50.0, hh_df["disc_ratio"].max() * 100.0)))
                    disc_med = float(np.clip(hh_df["disc_ratio"].median() * 100.0, 0.0, disc_max))

                    in_rec = st.slider(
                        "Recency (Hari sejak belanja terakhir)",
                        min_value=rec_min,
                        max_value=rec_max,
                        value=rec_med,
                        step=1,
                        key="whatif_rec",
                    )
                    in_freq = st.slider(
                        "Frequency (Jumlah keranjang belanja)",
                        min_value=freq_min,
                        max_value=freq_max,
                        value=freq_med,
                        step=1,
                        key="whatif_freq",
                    )
                    in_mon = st.slider(
                        "Monetary (Total belanja, $)",
                        min_value=mon_min,
                        max_value=mon_max,
                        value=mon_med,
                        step=max(1.0, float(round((mon_max - mon_min) / 200.0, 0))),
                        key="whatif_mon",
                    )
                    in_disc_pct = st.slider(
                        "Discount Ratio (%)",
                        min_value=0.0,
                        max_value=disc_max,
                        value=disc_med,
                        step=0.5,
                        key="whatif_disc",
                    )
                    in_disc = in_disc_pct / 100.0
                    st.caption(f"Estimasi Avg Basket Value: **${in_mon / max(in_freq, 1):,.2f}**")

            active_rec = float(in_rec)
            active_freq = float(in_freq)
            active_mon = float(in_mon)
            active_disc = float(in_disc)

            # Prediksi menggunakan model .pkl asli (dengan fallback aman ke jarak centroid)
            used_pkl = False
            if isinstance(pkl_models, dict) and all(
                k in pkl_models and pkl_models[k] is not None
                for k in ("kproto", "scaler", "meta")
            ):
                try:
                    meta = pkl_models["meta"]
                    num_feats = meta.get("num_features", ["recency_days", "frequency", "monetary", "disc_ratio"])
                    skew_cols = meta.get("skew_cols", ["recency_days", "frequency", "monetary"])
                    cat_feats = meta.get("cat_features", [])
                    cat_indices = meta.get(
                        "cat_indices",
                        list(range(len(num_feats), len(num_feats) + len(cat_feats))),
                    )
                    seg_map = meta.get("segment_map", {})

                    abv_est = active_mon / max(active_freq, 1.0)
                    input_vals = {
                        "recency_days": active_rec,
                        "frequency": active_freq,
                        "monetary": active_mon,
                        "avg_basket_value": abv_est,
                        "disc_ratio": active_disc,
                        "private_brand_share": float(hh_df["private_brand_ratio"].median()),
                        "private_brand_ratio": float(hh_df["private_brand_ratio"].median()),
                        "campaign_redemption_rate": float(hh_df["redemption_rate"].median()),
                        "redemption_rate": float(hh_df["redemption_rate"].median()),
                    }
                    x_num = pd.DataFrame([[input_vals.get(c, 0.0) for c in num_feats]], columns=num_feats)
                    for sc in skew_cols:
                        if sc in x_num.columns:
                            x_num[sc] = np.log1p(np.maximum(x_num[sc], 0.0))
                    x_num_sc = pkl_models["scaler"].transform(x_num)

                    # Susun array dtype=object agar kolom numerik tetap float & kategorikal tetap str
                    if cat_feats:
                        cat_vals = [
                            str(hh_df[c].mode().iloc[0]) if c in hh_df.columns and not hh_df[c].mode().empty else "GROCERY"
                            for c in cat_feats
                        ]
                        x_full = np.empty((1, x_num_sc.shape[1] + len(cat_vals)), dtype=object)
                        x_full[:, : x_num_sc.shape[1]] = x_num_sc
                        x_full[:, x_num_sc.shape[1] :] = np.array([cat_vals], dtype=object)
                    else:
                        x_full = x_num_sc

                    cluster_id = int(pkl_models["kproto"].predict(x_full, categorical=cat_indices)[0])
                    pred_seg = str(seg_map.get(cluster_id, seg_map.get(str(cluster_id), f"Cluster {cluster_id}")))
                    used_pkl = True
                    distance_note = "Prediksi real-time menggunakan model K-Prototypes (.pkl)."
                except Exception as e:
                    used_pkl = False
                    fallback_reason = str(e)
            else:
                fallback_reason = pkl_models.get("load_error", "Artefak .pkl belum lengkap.")

            if not used_pkl:
                feat_cols = ["recency_days", "frequency", "monetary", "disc_ratio"]
                means = hh_df[feat_cols].mean()
                stds = hh_df[feat_cols].std().replace(0, 1)
                centroids_z = (hh_df.groupby("segment_name")[feat_cols].mean() - means) / stds
                user_vec = pd.Series(
                    {
                        "recency_days": active_rec,
                        "frequency": active_freq,
                        "monetary": active_mon,
                        "disc_ratio": active_disc,
                    }
                )
                dists = np.sqrt(((centroids_z - (user_vec - means) / stds) ** 2).sum(axis=1))
                pred_seg = str(dists.idxmin())
                distance_note = (
                    f"Fallback jarak Euclidean terstandarisasi ke centroid segmen: {float(dists.min()):.2f} "
                    f"(info: {fallback_reason})"
                )

            seg_sub = hh_df[hh_df["segment_name"] == pred_seg]
            if not seg_sub.empty:
                pred_prob = (
                    float(seg_sub["pred_redeem_prob"].mean())
                    if "pred_redeem_prob" in seg_sub.columns and seg_sub["pred_redeem_prob"].notna().any()
                    else float(seg_sub["is_redeemer"].mean())
                )
            else:
                pred_prob = float(hh_df["is_redeemer"].mean())
            rec_camp, rec_rate = best_campaign_for_segment(pred_seg)

        # --- FIX: RENDER HASIL PREDIKSI DI col_out UNTUK KEDUA MODE ---
        with col_out:
            seg_hex = seg_color_map.get(pred_seg, "#2D6A4F")
            st.markdown(
                f"""
                <div class="pred-card" style="border-left-color: {seg_hex};">
                    <div class="kpi-label">Hasil Prediksi Segmen</div>
                    <h3>{pred_seg}</h3>
                    <p><strong>Rekomendasi Kampanye:</strong> {rec_camp} (<em>{rec_rate:.2f}%</em> historis redemption)</p>
                    <p><strong>Estimasi Probabilitas Redeem:</strong> {pred_prob * 100:.1f}%</p>
                    <p style="font-size:0.82rem; color:#6B7280; margin-top:0.55rem;">{distance_note}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            seg_bench = hh_df[hh_df["segment_name"] == pred_seg]
            if not seg_bench.empty:
                with st.container(border=True):
                    st.markdown(f"#### Perbandingan vs Rata-Rata {pred_seg}")
                    b1, b2 = st.columns(2)
                    avg_m = float(seg_bench["monetary"].mean())
                    avg_f = float(seg_bench["frequency"].mean())
                    avg_r = float(seg_bench["recency_days"].mean())
                    avg_d = float(seg_bench["disc_ratio"].mean() * 100)

                    b1.metric("Monetary", f"${active_mon:,.0f}", f"{active_mon - avg_m:+,.0f} vs avg segmen")
                    b2.metric("Frequency", f"{active_freq:,.0f}", f"{active_freq - avg_f:+,.1f} vs avg segmen")
                    b1.metric(
                        "Recency",
                        f"{active_rec:,.0f} hari",
                        f"{active_rec - avg_r:+,.1f} vs avg segmen",
                        delta_color="inverse",
                    )
                    b2.metric(
                        "Disc Ratio",
                        f"{active_disc * 100:.1f}%",
                        f"{active_disc * 100 - avg_d:+.1f} pp vs avg segmen",
                    )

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
            n_mass = len(hh_df)
            est_sales_mass = (n_mass * mass_resp) * float(hh_df["avg_basket_value"].mean())
            disc_burden_mass = (est_sales_mass * float(hh_df["disc_ratio"].mean())) + (n_mass * op_cost)

            t_df = hh_df[hh_df["segment_name"].isin(sim_segs)]
            n_target = len(t_df)
            est_sales_target = (n_target * target_resp) * float(t_df["avg_basket_value"].mean())
            disc_burden_target = (est_sales_target * float(t_df["disc_ratio"].mean())) + (n_target * op_cost)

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
