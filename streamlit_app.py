import streamlit as st
import pandas as pd
import mysql.connector
import joblib
import os
import altair as alt
from dotenv import load_dotenv

# Load Environment Variables
load_dotenv()

# Page Configuration - MUST BE FIRST
st.set_page_config(
    page_title="Smart Meter Analytics", 
    page_icon="⚡", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Aesthetics
st.markdown("""
<style>
    /* Hide Streamlit components for a cleaner look */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Main Layout Padding */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
    }

    /* Custom Title */
    .main-title {
        font-family: 'Inter', sans-serif;
        font-weight: 800;
        font-size: 2.8rem;
        background: -webkit-linear-gradient(45deg, #00d2ff, #3a7bd5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .subtitle {
        color: #8892b0;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }

    /* Custom Metric Cards */
    div[data-testid="metric-container"] {
        background-color: #1e1e2f;
        border: 1px solid #2d2d44;
        border-radius: 12px;
        padding: 1rem 1.5rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 25px rgba(0,210,255, 0.15);
        border-color: #00d2ff;
    }
    
    /* Status Alerts */
    .status-alert {
        padding: 1.5rem;
        border-radius: 12px;
        margin-top: 1rem;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        animation: fadeIn 0.5s ease-in;
    }
    .status-normal {
        background: linear-gradient(135deg, rgba(40, 167, 69, 0.1), rgba(40, 167, 69, 0.2));
        border: 1px solid #28a745;
        color: #2nd;
    }
    .status-normal h2 { color: #2ecc71; margin-bottom: 5px; }
    
    .status-fault {
        background: linear-gradient(135deg, rgba(220, 53, 69, 0.1), rgba(220, 53, 69, 0.2));
        border: 1px solid #e74c3c;
    }
    .status-fault h2 { color: #e74c3c; margin-bottom: 5px; }

    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
</style>
""", unsafe_allow_html=True)

# Database Connection
@st.cache_resource
def get_db_connection():
    try:
         conn = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=os.getenv("MYSQL_PORT", "3306"),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database="smart_meter"
         )
         return conn
    except Exception as e:
         return None

@st.cache_resource
def load_ml_model():
    try:
        return joblib.load('fault_model.pkl')
    except Exception:
        return None

def fetch_data(query, params=None):
    conn = get_db_connection()
    if conn and conn.is_connected():
        return pd.read_sql(query, conn, params=params)
    return pd.DataFrame()

# Header
st.markdown('<div class="main-title">⚡ Smart Meter Intelligence</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Real-time infrastructure monitoring and predictive fault analysis</div>', unsafe_allow_html=True)

# Sidebar Navigation & Filters
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3565/3565099.png", width=60)
    st.title("Navigation")
    page = st.radio("Go to", ["📊 Command Center", "🔍 Deep Analytics", "🤖 Predictor Engine"], label_visibility="collapsed")
    
    st.markdown("---")
    st.caption("SYSTEM STATUS")
    conn = get_db_connection()
    if conn and conn.is_connected():
        st.success("🟢 Connected to Substation DB")
    else:
        st.error("🔴 Database Disconnected")

# --- PAGE 1: Command Center ---
if page == "📊 Command Center":
    
    # Top Level Metrics
    stats_df = fetch_data("SELECT COUNT(*) as total, SUM(fault) as faults, ROUND(AVG(consumption),2) as avg_cons FROM meter_data")
    if not stats_df.empty:
        total = stats_df.iloc[0]['total']
        faults = stats_df.iloc[0]['faults']
        avg_cons = stats_df.iloc[0]['avg_cons']
        fault_pct = (faults / total * 100) if total > 0 else 0
        
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Readings Analyzed", f"{total:,}")
        c2.metric("Critical Faults Detected", f"{faults:,}", delta=f"{fault_pct:.1f}% Rate", delta_color="inverse")
        c3.metric("Avg Hourly Consumption", f"{avg_cons} kWh")
        
        abnormal = fetch_data("SELECT COUNT(*) as c FROM meter_data WHERE voltage < 215 OR voltage > 245")
        if not abnormal.empty:
            c4.metric("Voltage Anomalies", f"{abnormal.iloc[0]['c']}")

    st.markdown("### 📡 Live Feed Operations")
    
    # Recent Data Table vs Chart
    col_table, col_chart = st.columns([1.5, 1])
    
    recent_df = fetch_data("SELECT timestamp, user_id, meter_id, consumption, voltage, current, fault FROM meter_data ORDER BY timestamp DESC LIMIT 100")
    
    with col_table:
        st.markdown("**Latest Substation Telemetry**")
        if not recent_df.empty:
            # Style the dataframe
            st.dataframe(
                recent_df.style.map(lambda x: 'background-color: rgba(220, 53, 69, 0.2)', subset=['fault']),
                use_container_width=True, height=400
            )
            
    with col_chart:
        st.markdown("**Grid Voltage Stability (Latest 100)**")
        if not recent_df.empty:
            # Altair Chart for Voltage
            base = alt.Chart(recent_df.reset_index()).mark_line(color='#00d2ff', point=True).encode(
                x=alt.X('index:Q', title='T-Minus (Latest)'),
                y=alt.Y('voltage:Q', scale=alt.Scale(domain=[200, 260]), title='Voltage (V)'),
                tooltip=['timestamp', 'voltage', 'current']
            ).properties(height=400)
            
            # Add safe zone band
            band = alt.Chart(pd.DataFrame({'y1': [215], 'y2': [245]})).mark_rect(opacity=0.1, color='green').encode(
                y='y1:Q', y2='y2:Q'
            )
            st.altair_chart(band + base, use_container_width=True)

# --- PAGE 2: Deep Analytics ---
elif page == "🔍 Deep Analytics":
    st.markdown("### 📈 Network Health & Consumption Trends")
    
    r1c1, r1c2 = st.columns([2, 1])
    
    # 1. Daily Consumption Area Chart
    with r1c1:
        st.markdown("**Daily Grid Load (Total kWh)**")
        daily_df = fetch_data("SELECT DATE(timestamp) as day, SUM(consumption) as total_load FROM meter_data GROUP BY DATE(timestamp) ORDER BY day")
        if not daily_df.empty:
            # Convert to right format
            daily_df['day'] = pd.to_datetime(daily_df['day'])
            area_chart = alt.Chart(daily_df).mark_area(
                color=alt.Gradient(
                    gradient='linear',
                    stops=[alt.GradientStop(color='rgba(0, 210, 255, 0.5)', offset=0),
                           alt.GradientStop(color='rgba(0, 210, 255, 0.05)', offset=1)],
                    x1=1, x2=1, y1=1, y2=0
                ),
                line={'color': '#00d2ff'}
            ).encode(
                x='day:T',
                y=alt.Y('total_load:Q', title='Total Load (kWh)'),
                tooltip=[alt.Tooltip('day:T', title='Date'), alt.Tooltip('total_load:Q', title='Load', format='.1f')]
            ).properties(height=350)
            st.altair_chart(area_chart, use_container_width=True)
            
    # 2. Fault Distribution Target
    with r1c2:
        st.markdown("**Grid Fault Diagnostic Map**")
        fault_dist = fetch_data("SELECT fault, COUNT(*) as count FROM meter_data GROUP BY fault")
        if not fault_dist.empty:
            fault_dist['Status'] = fault_dist['fault'].map({0: 'Healthy Grid (Normal)', 1: 'Fault Detected'})
            donut = alt.Chart(fault_dist).mark_arc(innerRadius=60).encode(
                theta='count:Q',
                color=alt.Color('Status:N', scale=alt.Scale(domain=['Healthy Grid (Normal)', 'Fault Detected'], range=['#2ecc71', '#e74c3c']), legend=alt.Legend(orient='bottom')),
                tooltip=['Status', 'count']
            ).properties(height=350)
            st.altair_chart(donut, use_container_width=True)
            
    st.markdown("---")
    
    r2c1, r2c2 = st.columns(2)
    # 3. Top 10 Consumers (Bar Chart)
    with r2c1:
        st.markdown("**Top 10 Highest Consuming Nodes**")
        top_users = fetch_data("SELECT user_id, ROUND(SUM(consumption),2) as total FROM meter_data GROUP BY user_id ORDER BY total DESC LIMIT 10")
        if not top_users.empty:
            top_users['user_str'] = 'Node ' + top_users['user_id'].astype(str)
            bar = alt.Chart(top_users).mark_bar(color='#9b59b6', cornerRadiusEnd=4).encode(
                x=alt.X('total:Q', title='Total Consumption (kWh)'),
                y=alt.Y('user_str:N', sort='-x', title=''),
                tooltip=['user_id', 'total']
            ).properties(height=300)
            st.altair_chart(bar, use_container_width=True)
            
    # 4. Interactive Scatter (Voltage vs Current)
    with r2c2:
        st.markdown("**Telemetry: Voltage vs Current (Sampled)**")
        scatter_sample = fetch_data("SELECT voltage, current, fault FROM meter_data ORDER BY RAND() LIMIT 500")
        if not scatter_sample.empty:
            scatter_sample['Status'] = scatter_sample['fault'].map({0: 'Normal', 1: 'Fault'})
            scatter = alt.Chart(scatter_sample).mark_circle(size=60, opacity=0.7).encode(
                x=alt.X('voltage:Q', scale=alt.Scale(domain=[200, 260])),
                y='current:Q',
                color=alt.Color('Status:N', scale=alt.Scale(domain=['Normal', 'Fault'], range=['#00d2ff', '#e74c3c'])),
                tooltip=['voltage', 'current']
            ).properties(height=300).interactive()
            st.altair_chart(scatter, use_container_width=True)


# --- PAGE 3: Predictor Engine ---
elif page == "🤖 Predictor Engine":
    st.markdown("### 🔮 AI Fault Prediction Console")
    st.write("Tune the parameters below to run real-time heuristics against the Machine Learning engine.")
    
    model_data = load_ml_model()
    
    if not model_data:
        st.error("Trained model architecture not found. Ensure the pipeline has built 'fault_model.pkl'.")
    else:
        # Use a container to make it look like a dashboard panel
        with st.container():
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.markdown("#### Input Metrics (Live Sliders)")
                # UI Trick: Use sliders instead of number inputs for a more interactive UX
                consumption = st.slider("⚡ Consumption (kWh)", min_value=0.0, max_value=80.0, value=25.0, step=0.5, 
                                        help="Amount of energy consumed in this cycle.")
                
                # Highlight danger zones with formatting
                voltage = st.slider("🔌 Grid Voltage (V)", min_value=190.0, max_value=270.0, value=230.0, step=1.0,
                                     help="Normal range is strictly 215V - 245V.")
                
                current = st.slider("🌊 Current Draw (Amperes)", min_value=0.0, max_value=50.0, value=15.0, step=0.5,
                                    help="Abnormal draw is > 25A.")
                
                predict_btn = st.button("EXECUTE DIAGNOSTIC", type="primary", use_container_width=True)

            with col2:
                st.markdown("#### Real-Time Engine Output")
                if predict_btn:
                    with st.spinner("Running AI diagnostic..."):
                        model = model_data['model']
                        scaler = model_data.get('scaler', None)
                        
                        features = pd.DataFrame([[consumption, voltage, current]], columns=['consumption', 'voltage', 'current'])
                        features_scaled = scaler.transform(features) if scaler else features
                            
                        prediction = model.predict(features_scaled)[0]
                        proba = model.predict_proba(features_scaled)[0]
                        
                        conf_pct = max(proba) * 100
                        
                        if prediction == 0:
                            st.markdown(f"""
                            <div class="status-alert status-normal">
                                <h2>✅ GRID OPTIMAL</h2>
                                <p>No irregularities detected within the current telemetry slice.</p>
                                <div style="margin-top:20px; font-size: 0.9em; opacity: 0.8;">
                                    <strong>AI Confidence:</strong> {conf_pct:.2f}%
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.markdown(f"""
                            <div class="status-alert status-fault">
                                <h2>⚠️ CRITICAL FAULT DETECTED</h2>
                                <p>Parameters indicate an immediate breach of safety thresholds. 
                                {'(Overvoltage Check Failed) ' if voltage > 245 else ''}
                                {'(Overcurrent Check Failed) ' if current > 25 else ''}</p>
                                <div style="margin-top:20px; font-size: 0.9em; opacity: 0.8;">
                                    <strong>AI Confidence:</strong> {conf_pct:.2f}%
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                else:
                    st.info("Awaiting input parameters. Adjust the sliders and execute a diagnostic to see results.")
