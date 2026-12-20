# ==============================================================================
# PROGRESS FINAL PROJECT - ANALISIS DATA STATISTIKA
# Dataset: Grocery Store Transactions (Complete Journey / Dataset 1)
# ==============================================================================

import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# Pengaturan visualisasi agar rapi untuk laporan
sns.set_theme(style="whitegrid", palette="Set2")
plt.rcParams["figure.dpi"] = 120

# ------------------------------------------------------------------------------
# 1. LOAD DATASET
# ------------------------------------------------------------------------------
# Jika pakai Google Colab, uncomment 2 baris di bawah dan sesuaikan DATA_DIR
# from google.colab import drive
# drive.mount('/content/drive')

# Ganti path sesuai lokasi folder "Dataset 1" di Google Drive atau lokalmu
DATA_DIR = "/content/drive/MyDrive/Dataset 1"

print("Memuat dataset...")
tx = pd.read_excel(f"{DATA_DIR}/transactions_sample.xlsx")
demo = pd.read_excel(f"{DATA_DIR}/demographics.xlsx")
prod = pd.read_excel(f"{DATA_DIR}/products.xlsx")
camp = pd.read_excel(f"{DATA_DIR}/campaigns.xlsx")
camp_desc = pd.read_excel(f"{DATA_DIR}/campaign_descriptions.xlsx")
redemp = pd.read_excel(f"{DATA_DIR}/coupon_redemptions.xlsx")

datasets = {
    "transactions_sample": tx,
    "demographics": demo,
    "products": prod,
    "campaigns": camp,
    "campaign_descriptions": camp_desc,
    "coupon_redemptions": redemp,
}

# ------------------------------------------------------------------------------
# 2. DATA AUDIT & QUALITY CHECK
# ------------------------------------------------------------------------------
print("\n=== RINGKASAN DIMENSI & MISSING VALUES ===")
audit_rows = []
for name, df in datasets.items():
    audit_rows.append({
        "Tabel": name,
        "Jumlah Baris": df.shape[0],
        "Jumlah Kolom": df.shape[1],
        "Total Missing": int(df.isna().sum().sum()),
        "Jumlah Duplikat": int(df.duplicated().sum())
    })
audit_df = pd.DataFrame(audit_rows)
print(audit_df.to_string(index=False))

print("\n=== DETAIL MISSING VALUES PADA DEMOGRAPHICS (%) ===")
demo_missing = (demo.isna().mean() * 100).round(2)
print(demo_missing[demo_missing > 0])

# Cek anomali transaksi (misalnya quantity <= 0 atau sales_value <= 0)
anomali_qty = (tx["quantity"] <= 0).sum()
anomali_sales = (tx["sales_value"] <= 0).sum()
print(f"\nAnomali Transaksi -> quantity <= 0: {anomali_qty} baris | sales_value <= 0: {anomali_sales} baris")

# ------------------------------------------------------------------------------
# 3. DATA CLEANING & INTEGRASI (LEVEL HOUSEHOLD)
# ------------------------------------------------------------------------------
# 3.1 Bersihkan transaksi tidak valid (quantity <= 0 atau sales_value <= 0)
tx_clean = tx[(tx["quantity"] > 0) & (tx["sales_value"] > 0)].copy()
tx_clean["transaction_timestamp"] = pd.to_datetime(tx_clean["transaction_timestamp"])
tx_clean["total_discount"] = (
    tx_clean["retail_disc"].abs()
    + tx_clean["coupon_disc"].abs()
    + tx_clean["coupon_match_disc"].abs()
)

# 3.2 Tangani missing values kategorik di demographics
demo_clean = demo.copy()
for col in ["home_ownership", "marital_status", "age", "income", "household_comp"]:
    if col in demo_clean.columns:
        demo_clean[col] = demo_clean[col].fillna("Unknown")

# 3.3 Agregasi transaksi per rumah tangga (household_id)
hh_tx = tx_clean.groupby("household_id").agg(
    total_spend=("sales_value", "sum"),
    total_qty=("quantity", "sum"),
    n_baskets=("basket_id", "nunique"),
    n_tx_lines=("product_id", "count"),
    total_disc=("total_discount", "sum"),
    used_coupon_tx=("coupon_disc", lambda s: (s.abs() > 0).sum())
).reset_index()

hh_tx["avg_basket_value"] = hh_tx["total_spend"] / hh_tx["n_baskets"]
hh_tx["disc_ratio"] = hh_tx["total_disc"] / (hh_tx["total_spend"] + hh_tx["total_disc"])

# 3.4 Tambahkan informasi kampanye & penukaran kupon per rumah tangga
hh_camp = camp.groupby("household_id")["campaign_id"].nunique().reset_index(name="n_campaigns_received")
hh_redemp = redemp.groupby("household_id")["coupon_upc"].count().reset_index(name="n_coupons_redeemed")

# Gabungkan ke master table level household
hh_master = (
    hh_tx
    .merge(demo_clean, on="household_id", how="inner")
    .merge(hh_camp, on="household_id", how="left")
    .merge(hh_redemp, on="household_id", how="left")
)

hh_master["n_campaigns_received"] = hh_master["n_campaigns_received"].fillna(0).astype(int)
hh_master["n_coupons_redeemed"] = hh_master["n_coupons_redeemed"].fillna(0).astype(int)
hh_master["is_redeemer"] = np.where(hh_master["n_coupons_redeemed"] > 0, "Redeemer", "Non-Redeemer")

print(f"\nDimensi Master Table (Household dengan data demografi): {hh_master.shape}")

# ------------------------------------------------------------------------------
# 4. STATISTIKA DESKRIPTIF
# ------------------------------------------------------------------------------
num_cols = ["total_spend", "n_baskets", "avg_basket_value", "total_disc", "n_campaigns_received", "n_coupons_redeemed"]
desc = hh_master[num_cols].describe().T
desc["median"] = hh_master[num_cols].median()
desc["iqr"] = hh_master[num_cols].quantile(0.75) - hh_master[num_cols].quantile(0.25)
desc["skewness"] = hh_master[num_cols].skew()

print("\n=== STATISTIKA DESKRIPTIF VARIABEL NUMERIK (LEVEL HOUSEHOLD) ===")
print(desc[["count", "mean", "std", "median", "iqr", "skewness", "min", "max"]].round(2).to_string())

print("\n=== PROPORSI STATUS COUPON REDEEMER ===")
print((hh_master["is_redeemer"].value_counts(normalize=True) * 100).round(2))

# ------------------------------------------------------------------------------
# 5. VISUALISASI EDA (OTOMATIS TERSIMPAN KE FILE PNG)
# ------------------------------------------------------------------------------
# Plot 1: Distribusi Total Pengeluaran (Raw vs Log-Transform)
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
sns.histplot(hh_master["total_spend"], bins=35, kde=True, ax=axes[0], color="#4C72B0")
axes[0].set_title("Distribusi Total Belanja per Rumah Tangga")
axes[0].set_xlabel("Total Spend ($)")

sns.histplot(np.log1p(hh_master["total_spend"]), bins=35, kde=True, ax=axes[1], color="#55A868")
axes[1].set_title("Distribusi Log(1 + Total Belanja)")
axes[1].set_xlabel("Log(1 + Total Spend)")
plt.tight_layout()
plt.savefig("eda_1_distribusi_spend.png")
plt.show()

# Plot 2: Perbandingan Total Belanja antara Coupon Redeemer vs Non-Redeemer
plt.figure(figsize=(7, 4.5))
sns.boxplot(data=hh_master, x="is_redeemer", y="total_spend", showfliers=False)
plt.title("Perbandingan Total Belanja: Coupon Redeemer vs Non-Redeemer\n(Outlier disembunyikan untuk kejelasan visual)")
plt.xlabel("Status Penukaran Kupon")
plt.ylabel("Total Spend ($)")
plt.tight_layout()
plt.savefig("eda_2_redeemer_vs_spend.png")
plt.show()

# Plot 3: Median Total Belanja Berdasarkan Kelompok Usia (Age)
age_order = ["19-24", "25-34", "35-44", "45-54", "55-64", "65+"]
valid_ages = [a for a in age_order if a in hh_master["age"].unique()]
plt.figure(figsize=(8.5, 4.5))
sns.boxplot(data=hh_master[hh_master["age"].isin(valid_ages)], x="age", y="total_spend", order=valid_ages, showfliers=False)
plt.title("Distribusi Total Belanja Berdasarkan Kelompok Usia")
plt.xlabel("Kelompok Usia")
plt.ylabel("Total Spend ($)")
plt.tight_layout()
plt.savefig("eda_3_age_vs_spend.png")
plt.show()

# Plot 4: Top 10 Departemen Produk & Tren Penjualan Mingguan
tx_prod = tx_clean.merge(prod[["product_id", "department", "brand"]], on="product_id", how="left")
top_dept = tx_prod.groupby("department")["sales_value"].sum().nlargest(10).sort_values()

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
top_dept.plot(kind="barh", ax=axes[0], color="#4C72B0")
axes[0].set_title("Top 10 Departemen Berdasarkan Total Penjualan")
axes[0].set_xlabel("Total Sales Value ($)")
axes[0].set_ylabel("Departemen")

weekly_sales = tx_clean.groupby("week")["sales_value"].sum()
axes[1].plot(weekly_sales.index, weekly_sales.values, marker="o", markersize=3, color="#DD8452")
axes[1].set_title("Tren Total Penjualan Mingguan (Week 1 - 53)")
axes[1].set_xlabel("Minggu ke-")
axes[1].set_ylabel("Total Sales Value ($)")
plt.tight_layout()
plt.savefig("eda_4_dept_dan_tren.png")
plt.show()

# ------------------------------------------------------------------------------
# 6. UJI HIPOTESIS AWAL (NON-PARAMETRIK)
# ------------------------------------------------------------------------------
print("\n=== UJI HIPOTESIS AWAL ===")

# 6.1 Uji Normalitas Shapiro-Wilk pada total_spend
stat_sw, p_sw = stats.shapiro(hh_master["total_spend"])
print(f"1. Shapiro-Wilk Test (total_spend): W = {stat_sw:.4f}, p-value = {p_sw:.4e}")
print("   -> Kesimpulan:", "Data tidak berdistribusi normal (gunakan uji non-parametrik)." if p_sw < 0.05 else "Data berdistribusi normal.")

# 6.2 Mann-Whitney U Test: Total Spend Redeemer vs Non-Redeemer
spend_red = hh_master.loc[hh_master["is_redeemer"] == "Redeemer", "total_spend"]
spend_non = hh_master.loc[hh_master["is_redeemer"] == "Non-Redeemer", "total_spend"]
stat_mw, p_mw = stats.mannwhitneyu(spend_red, spend_non, alternative="two-sided")
print(f"\n2. Mann-Whitney U Test (Redeemer vs Non-Redeemer):")
print(f"   Median Redeemer = ${spend_red.median():.2f} | Median Non-Redeemer = ${spend_non.median():.2f}")
print(f"   U-stat = {stat_mw:.2f}, p-value = {p_mw:.4e}")
print("   -> Kesimpulan:", "Terdapat perbedaan signifikan pada total belanja." if p_mw < 0.05 else "Tidak terdapat perbedaan signifikan.")

# 6.3 Kruskal-Wallis Test: Total Spend antar kelompok Income
income_groups = [
    grp["total_spend"].values
    for inc, grp in hh_master.groupby("income")
    if inc != "Unknown" and len(grp) >= 5
]
stat_kw, p_kw = stats.kruskal(*income_groups)
print(f"\n3. Kruskal-Wallis Test (Total Spend antar Kelompok Income):")
print(f"   H-stat = {stat_kw:.4f}, p-value = {p_kw:.4e}")
print("   -> Kesimpulan:", "Minimal ada satu kelompok income dengan distribusi belanja yang berbeda signifikan." if p_kw < 0.05 else "Tidak ada perbedaan signifikan antar kelompok income.")

# Simpan dataset bersih untuk tahap pemodelan final
hh_master.to_csv("household_master_clean.csv", index=False)
print("\nSelesai! File 'household_master_clean.csv' dan 4 gambar EDA berhasil disimpan.")
