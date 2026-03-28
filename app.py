import os
import joblib
import pandas as pd
import mysql.connector
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='static')
CORS(app) 

def load_model():
    try:
        return joblib.load('fault_model.pkl')
    except Exception as e:
        print("failed to grab model:", e)
        return None

model_data = load_model()

def connect_db():
    try:
        return mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=os.getenv("MYSQL_PORT", "3306"),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database="smart_meter"
        )
    except Exception as e:
        print("db connection failed:", e)
        return None

@app.route('/')
def home():
    # serve the frontend
    return send_from_directory('static', 'index.html')

@app.route('/api/dashboard_metrics', methods=['GET'])
def get_dashboard_data():
    conn = connect_db()
    if not conn:
        return jsonify({"error": "db offline"}), 500
        
    try:
        cur = conn.cursor(dictionary=True)
        
        cur.execute("SELECT COUNT(*) as total, SUM(fault) as faults, ROUND(AVG(consumption), 2) as avg_cons FROM meter_data")
        stats = cur.fetchone()
        
        cur.execute("SELECT COUNT(*) as count FROM meter_data WHERE voltage < 215 OR voltage > 245")
        anomalies = cur.fetchone()
        
        cur.execute("SELECT user_id, ROUND(SUM(consumption),2) as total FROM meter_data GROUP BY user_id ORDER BY total DESC LIMIT 5")
        top_users = cur.fetchall()
        
        cur.execute("SELECT id, user_id, ROUND(consumption, 2) as consumption, ROUND(voltage, 2) as voltage, ROUND(current, 2) as current, fault, DATE_FORMAT(timestamp, '%H:%i:%s') as time FROM meter_data ORDER BY timestamp DESC LIMIT 15")
        feed = cur.fetchall()
        
        cur.close()
        conn.close()
        
        total = stats['total'] or 0
        faults = float(stats['faults'] or 0)
        avg = float(stats['avg_cons'] or 0)
        rate = round((faults / total * 100), 2) if total > 0 else 0
        
        return jsonify({
            "metrics": {
                "total_readings": total,
                "faults": int(faults),
                "avg_consumption": avg,
                "fault_rate": rate,
                "anomalies": anomalies['count'] if anomalies else 0
            },
            "top_users": top_users,
            "recent_feed": feed
        })
        
    except Exception as e:
        print(e)
        return jsonify({"error": str(e)}), 500

@app.route('/api/predict', methods=['POST'])
def run_prediction():
    data = request.json
    
    if not model_data:
        return jsonify({"error": "model offline"}), 500
        
    try:
        cons = float(data.get('consumption', 0))
        volts = float(data.get('voltage', 0))
        amps = float(data.get('current', 0))
        
        model = model_data['model']
        scaler = model_data.get('scaler', None)
        
        df = pd.DataFrame([[cons, volts, amps]], columns=['consumption', 'voltage', 'current'])
        feats = scaler.transform(df) if scaler else df
            
        pred = int(model.predict(feats)[0])
        prob = model.predict_proba(feats)[0]
        conf = round(float(max(prob)) * 100, 2)
        
        return jsonify({
            "prediction": pred,
            "confidence": conf,
            "message": "fault" if pred == 1 else "normal"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == '__main__':
    print("running API...")
    app.run(debug=True, port=5000, host="0.0.0.0")
