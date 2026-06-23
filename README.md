# 📊 RetailPulse – AI-Powered Customer Analytics & Demand Forecasting

> End-to-End Data Science & Analytics Solution for Retail  
> **Zidio Development | March 2026**

---

## 🚀 What This Project Does

RetailPulse helps retailers make smarter decisions using AI and data science:

| Module | What It Does |
|--------|-------------|
| 📦 Data Pipeline | Cleans and prepares retail sales data |
| 👥 Customer Segmentation | Groups customers using RFM + K-Means |
| 📈 Demand Forecasting | Predicts next 30 days of sales (Prophet + LSTM) |
| ⚠️ Churn Prediction | Finds customers who might stop buying |
| 🏪 Inventory Optimization | Recommends reorder quantities |
| 📊 Dashboard | Interactive Streamlit analytics dashboard |

---

## 📁 Project Structure

```
RetailPulse/
├── data/
│   ├── raw/              ← original data
│   ├── processed/        ← cleaned data
│   └── features/         ← engineered features (RFM etc.)
├── notebooks/
│   ├── 01_EDA.ipynb               ← START HERE
│   ├── 02_Segmentation.ipynb
│   ├── 03_Forecasting.ipynb
│   ├── 04_Churn.ipynb
│   └── 05_Inventory.ipynb
├── src/
│   ├── data_generator.py   ← generates sample data
│   ├── segmentation.py
│   ├── forecasting.py
│   └── churn.py
├── dashboard/
│   └── app.py              ← Streamlit dashboard
├── docs/                   ← saved charts & screenshots
├── requirements.txt
├── setup.sh
└── README.md
```

---

## ⚡ Quick Start (Step by Step)

### 1. Clone / Download this project
```bash
cd Desktop
git clone <your-repo-url>
cd RetailPulse
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate      # Mac / Linux
venv\Scripts\activate         # Windows
```

### 3. Install all packages
```bash
pip install -r requirements.txt
```

### 4. Start Jupyter and open the first notebook
```bash
jupyter notebook
# Opens browser → click notebooks/01_EDA.ipynb
```

### 5. Run the dashboard (after completing notebooks)
```bash
streamlit run dashboard/app.py
```

---

## 📊 Performance Targets

| Metric | Target |
|--------|--------|
| Demand Forecast MAPE | ≤ 12% |
| Churn Model AUC-ROC | ≥ 0.88 |
| Stockout Reduction | 30–50% |
| Revenue Uplift | 15–25% |

---

## 🛠️ Tech Stack

- **Python 3.11** · Pandas · NumPy · Scikit-learn
- **Forecasting:** Prophet + LSTM (PyTorch)
- **ML:** XGBoost + SHAP
- **Dashboard:** Streamlit + Plotly
- **MLOps:** MLflow · Evidently AI · Optuna
- **Deployment:** Docker · Kubernetes · AWS/GCP

---

## 📅 28-Day Plan

| Week | Focus |
|------|-------|
| Week 1 | EDA, cleaning, RFM, baseline models |
| Week 2 | Forecasting, churn, inventory logic |
| Week 3 | Streamlit dashboard |
| Week 4 | Docker, deploy, CI/CD, demo video |

---

*Crafted with precision and modern data science principles • Zidio Development • March 2026*
