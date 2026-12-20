# 🌿 Fresh Market Analytics

**Fresh Market Analytics** is an end-to-end statistical data analysis and interactive Streamlit dashboard for grocery retail customer segmentation, promotional campaign evaluation, and coupon redemption propensity scoring using the *Complete Journey* dataset (1.46M transactions across 2,469 households).

Developed as the Final Project for **Analisis Data Statistik K (2026) — Dataset 1, Kelompok 3**.

---

## 👥 Team Members (Kelompok 3)

| No | Name | Student ID (NRP) |
| :-: | :--- | :---: |
| 1 | **Nazhira Alifa Prasetya** | `5003241052` |
| 2 | **Najwa Nurhabiba** | `5003241085` |
| 3 | **Gregorius Sebastian Maitimo** | `5003241100` |

---

## 📊 Key Highlights & Results

- **Clean Dataset Scope:** `1,458,032` valid transaction rows (`155,368` baskets) across `2,469` active households (`801` with demographic records), generating **`$4,596,027.06`** in total revenue with an average basket value of **`$29.58`** and overall discount ratio of **`14.94%`**.
- **Customer Segmentation (`K-Prototypes`, $k = 4$, `init='Cao'`, Silhouette `0.1678`):**
  - **Loyal High-Spenders:** `231 HH` (`9.4%`) — `19.1%` revenue share, median spend `$3,313`, `100%` redeemers.
  - **Promo Hunters:** `802 HH` (`32.5%`) — `39.4%` revenue share, median spend `$1,665`, highest private brand share (`33.2%`).
  - **Regular Everyday Shoppers:** `794 HH` (`32.2%`) — `37.8%` revenue share, median spend `$1,535`, highest average basket value (`$42.03`).
  - **At-Risk / Low-Activity:** `642 HH` (`26.0%`) — `3.7%` revenue share, median spend `$231`, `0.5%` redeemers.
- **Campaign Evaluation (Dual Denominator):**
  - **Type A** is the top-performing campaign (`24.90%` unique HH redemption rate | `16.56%` pair redemption rate), reaching **`71.24%` pair redemption** (`98.68%` HH level) among *Loyal High-Spenders*.
  - Average basket value jumps **2.57×** on coupon redemption days (`$77.66` vs `$30.25` on regular days).
- **Predictive Modeling (`has_redeemed`):**
  - **Logistic Regression (Balanced)** outperforms Decision Tree (`depth=5`) with **`ROC-AUC = 0.8856`**, **`PR-AUC = 0.5604`**, and **`Recall = 86.6%`**.
  - Strongest significant drivers (`p < 0.05`, all `VIF < 3.13`): `frequency` (`OR = 3.75`), `avg_basket_value` (`OR = 2.39`), `retail_disc_ratio` (`OR = 1.67`), and `n_campaigns_received` (`OR = 1.66`).

---

## 🖥️ Dashboard Features (4 Interactive Tabs)

Designed with a clean **Fresh Market** theme (gradated deep forest green & soft sage palette, top-tab navigation, and compact `st.popover` global filters):

1. **📊 Executive Overview** — Dynamic KPI cards (total sales, active households, discount-to-gross ratio, redeemer share), weekly sales trend with range slider, and revenue contribution donut chart by segment.
2. **🧩 Segment Explorer & Product Mix** — Interactive 2D/3D cluster scatter plot (selectable PCA & RFM axes), head-to-head Radar Chart comparing 2 segments, top department stacked bar chart, and Private vs. National brand ratio.
3. **🎯 Campaign & Coupon Deep-Dive** — Segment × Campaign Type heatmap with toggleable **Dual Denominator** (*Pair Level* vs. *Unique HH Level*), discount ratio vs. average basket scatter plot with linear trendline, coupon curation guide, and one-click CSV export of targeted `household_id` lists.
4. **⚡ What-If Targeting & Household Simulator**
   - *Household Lookup & Scoring:* Inspect existing households or slide RFM & discount parameters to predict the nearest segment centroid, propensity score gauge, and best campaign recommendation.
   - *Targeting Simulator:* Compare **Targeted Campaign** vs. **Mass Blast** scenarios (reach savings, discount burden reduction, and estimated sales) with historical-simulation disclaimers.

---

## 📁 Repository Structure

```text
├── .streamlit/
│   └── config.toml                          # Fresh Market theme configuration
├── app.py                                   # Main Streamlit dashboard application
├── Final_Project_ADS_Kelompok_3_2026.ipynb  # Full EDA, tests, K-Prototypes & ML notebook
├── requirements.txt                         # Python dependencies
├── output_artifacts/                        # Exported CSVs & pickled models (or placed in root)
│   ├── hh_master_clustered.csv
│   ├── weekly_trend.csv
│   ├── segment_product_mix.csv
│   ├── segment_campaign_efficiency.csv
│   └── coupon_curation_guide.csv
└── README.md
