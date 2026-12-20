# 🌿 Fresh Market Analytics



An interactive Streamlit dashboard for grocery retail customer segmentation using K-Prototypes, dual-denominator campaign effectiveness evaluation, category-affinity coupon curation, and coupon redemption prediction & simulation (Logistic Regression & Decision Tree).



This project is an implementation of the Final Project for Statistical Data Analysis K 2026 (Group 3).



## Key Features



The dashboard consists of 4 main tabs integrated with global filters (Customer Segments & Campaign Types):



1. Executive Overview

   - Key KPIs: Total Sales, Active Households, Discount-to-Gross Ratio, and Redeemer Proportion (CR).

   - Interactive weekly sales trend chart with a range slider.

   - Revenue contribution distribution by customer segment.



2. Segment Explorer & Product Mix

   - Interactive cluster scatter plot in 2D and 3D modes (PCA / RFM).

   - Radar Chart to compare the profiles of two segments side-by-side.

   - Top Department composition, Private vs. National Brand ratio, and Top Product Categories per segment.



3. Campaign, Coupon & Models

   - Campaign effectiveness heatmap with dual-denominator options (Pair Level vs. Unique HH Level).

   - Correlation analysis between discount ratio and Average Basket Value.

   - Overall campaign performance summary, Redeemer vs. Non-Redeemer basket comparison, and coupon curation guide.

   - Predictive model evaluation (Logistic Regression vs. Decision Tree) along with the coefficient & odds ratio inference table.

   - Download CSV feature for an actionable list of target household_id entries.



4. What-If Targeting & Household Simulator

   - Household Lookup & Scoring: View profiles and coupon redemption probability scores of existing households.

   - What-If Profile Simulator: Adjust sliders for recency_days, frequency, monetary, disc_ratio, private_brand_share, and dominant department to predict customer segment and redemption probability in real-time.

   - Targeting Simulator: Compare Targeted Campaign vs. Mass Blast scenarios based on reach, potential sales, and discount/distribution cost efficiency.



## Repository Structure



.

|-- app.py                              # Main Streamlit application

|-- requirements.txt                    # Python dependencies

|-- README.md                           # Project documentation

`-- output_artifacts/                   # Data & model artifacts from the notebook

    |-- hh_master_clustered.csv         # Master household data + cluster labels

    |-- weekly_trend.csv                # Weekly sales & discount aggregation

    |-- segment_product_mix.csv         # Department composition per segment

    |-- segment_brand_mix.csv           # Private vs. national brand composition

    |-- segment_product_category.csv    # Top product categories per segment

    |-- segment_campaign_efficiency.csv # Dual-denominator campaign effectiveness matrix

    |-- campaign_overall.csv            # Overall campaign type performance summary

    |-- coupon_curation_guide.csv       # Coupon curation guide per segment

    |-- redemption_basket_comparison.csv# Redeemer vs. non-redeemer basket comparison

    |-- model_comparison_metrics.csv    # Predictive model comparison metrics

    |-- logit_inference_table.csv       # Logistic Regression inference table

    |-- kprototypes_model.pkl           # Trained K-Prototypes model

    |-- scaler.pkl                      # Clustering feature scaler

    |-- pca.pkl                         # PCA model

    |-- simulator_meta.pkl              # Feature metadata & segment mapping

    |-- logit_balanced_model.pkl        # Logistic Regression model (balanced)

    |-- logit_model.pkl                 # Logistic Regression model (default)

    |-- logit_scaler.pkl                # Scaler for Logistic Regression

    `-- dt_model.pkl                    # Decision Tree model



Note: The application includes defensive data loading and automatic fallback mechanisms if some optional artifacts are missing or if .pkl library versions differ.



## How to Run Locally



1. Clone this repository

   git clone <your-repository-url>

   cd <your-repo-folder>



2. Create and activate a virtual environment (optional but recommended)

   python -m venv .venv

   # Windows

   .venv\Scripts\activate

   # macOS / Linux

   source .venv/bin/activate



3. Install dependencies

   pip install -r requirements.txt



4. Run the Streamlit app

   streamlit run app.py



5. Open your browser at the displayed URL (usually http://localhost:8501).



## Deployment (Streamlit Community Cloud)



1. Push all files (app.py, requirements.txt, README.md, and the output_artifacts/ folder) to your GitHub repository.

2. Go to https://share.streamlit.io/

3. Click "New app", select your repository, branch, and set the main file path to app.py.

4. Click "Deploy".



## Tech Stack



- Language: Python

- Dashboard & UI: Streamlit

- Visualization: Plotly Express & Graph Objects

- Data Processing: Pandas, NumPy

- Modeling: Scikit-learn, KModes (K-Prototypes), Joblib



## Contributors



Group 3 - Statistical Data Analysis K (2026)

| No | Name | NRP |
| :-: | :--- | :---: |
| 1 | **Nazhira Alifa Prasetya** | `5003241052` |
| 2 | **Najwa Nurhabiba** | `5003241085` |
| 3 | **Gregorius Sebastian Maitimo** | `5003241100` |
