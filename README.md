# VoltPulse AI (Smart Meter Project)

This is a side project to build a predictive analytics and monitoring dashboard for smart grid / smart meter data. It simulates incoming telemetry data (voltage, current, consumption), dumps it into a MySQL database, uses a scikit-learn model to predict potential faults, and renders everything into a custom Flask web UI.

## Getting Started

You'll need `Python 3.8+` and a running `MySQL` server.

### 1. Database Setup
Just copy the `.env.example` (or edit the `.env` directly) with your local MySQL credentials:

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=your_user
MYSQL_PASSWORD=your_password
```

### 2. Environment Setup
Set up a standard Python virtual environment and install the reqs:

```bash
python -m venv .venv
.\.venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

---

## How to Run Everything

### Data Prep
If you want to create a fresh batch of fake data, run:
```bash
python generate_data.py
python insert_data.py
```
This generates `smart_meter_data.csv` and safely bulks it into your database.

You can also run some basic SQL aggregation sanity checks with:
```bash
python sql_analysis.py
```

### ML Model Training
To retrain the `fault_model.pkl` file based on the local CSV:
```bash
python train_model.py
```
It tests Logistic Regression and Decision Tree and automatically saves the best one.

### The Web Dashboard
This replaces the old Streamlit stuff. Just run the Flask API and open `http://localhost:5000`:
```bash
python app.py
```

*Note: If you want to see the numbers tick up in real time on the dashboard, open a second terminal and run `python simulate_realtime.py` to stream live fake data into the DB!*
