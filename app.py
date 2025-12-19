import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from io import BytesIO

# ---------------- CONFIG ----------------
st.set_page_config(page_title="CargoGuard AI", page_icon="🚢", layout="wide")

# ---------------- PORT LISTS ----------------
@st.cache_data
def get_port_list():
    try:
        df = pd.read_csv('Final_data_set_forNEXEN.csv')
        ports = pd.concat([df['origin_port'], df['destination_port']]).unique().tolist()
        ports.sort()
        return ports
    except:
        return ["Chennai Port", "JNPT Port", "Kandla Port", "Kochi Port", "Mumbai Port", "Paradip Port", "Tuticorin Port", "Vizag Port"]

PORT_LIST = get_port_list()

# ---------------- ADVANCED CSS FOR VISIBILITY ----------------
theme = st.sidebar.radio("🌓 Appearance", ["Dark", "Light"])

if theme == "Dark":
    bg, txt, card, sidebar_bg = "#0e1117", "#FFFFFF", "#1c1f26", "#161b22"
    metric_label = "#E0E0E0"
else:
    bg, txt, card, sidebar_bg = "#FFFFFF", "#1f2937", "#f8f9fa", "#f0f2f6"
    metric_label = "#4B5563"

st.markdown(f"""
    <style>
    /* Main Background and Text */
    .stApp {{ background-color: {bg}; color: {txt}; }}
    
    /* Sidebar Styling for Clarity */
    [data-testid="stSidebar"] {{
        background-color: {sidebar_bg};
        border-right: 1px solid rgba(255,255,255,0.1);
    }}
    [data-testid="stSidebar"] .stMarkdown p, [data-testid="stSidebar"] label {{
        color: {txt} !important;
        font-weight: 600 !important;
    }}
    
    /* Metrics and Text Clarity */
    [data-testid="stMetricLabel"] p {{
        color: {metric_label} !important;
        font-size: 16px !important;
        font-weight: 500 !important;
    }}
    [data-testid="stMetricValue"] div {{
        color: #FFFFFF !important; /* Force Bright White for values */
        font-weight: 800 !important;
    }}
    
    /* Info text and Subheaders */
    .stMarkdown h3, .stMarkdown p, .stMarkdown b {{
        color: {txt} !important;
    }}
    
    /* Download Button Visibility */
    .stDownloadButton button {{
        background-color: #004A99 !important;
        color: white !important;
        border: 1px solid #0056b3 !important;
        width: 100%;
        font-weight: bold;
    }}
    .stDownloadButton button:hover {{
        background-color: #0056b3 !important;
        border-color: #ffffff !important;
    }}
    
    .footer-container {{ text-align: center; padding: 30px; color: #888888; font-size: 14px; }}
    </style>
    """, unsafe_allow_html=True)

# ---------------- GAUGE CHART HELPER ----------------
def create_gauge(value, title, max_val=100):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={'text': title, 'font': {'size': 20, 'color': txt}},
        gauge={
            'axis': {'range': [None, max_val], 'tickcolor': txt},
            'bar': {'color': "#FFFFFF" if theme == "Dark" else "#333"},
            'steps': [
                {'range': [0, max_val*0.3], 'color': "#2ecc71"},
                {'range': [max_val*0.3, max_val*0.7], 'color': "#f39c12"},
                {'range': [max_val*0.7, max_val], 'color': "#e74c3c"}
            ],
        }
    ))
    fig.update_layout(height=240, margin=dict(l=20, r=20, t=50, b=0), paper_bgcolor='rgba(0,0,0,0)')
    return fig

# ---------------- DETAILED PDF GENERATOR ----------------
def generate_detailed_pdf(data, score, status):
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    w, h = letter
    
    # Header
    p.setFillColor(colors.HexColor("#002B5B"))
    p.rect(0, h-100, w, 100, fill=1)
    p.setFillColor(colors.white)
    p.setFont("Helvetica-Bold", 28)
    p.drawString(50, h-60, "CARGOGUARD AI")
    p.setFont("Helvetica", 12)
    p.drawString(50, h-85, "PREDICTIVE MARITIME RISK ANALYSIS REPORT")

    # Body Content
    p.setFillColor(colors.black)
    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, h-140, f"Analysis Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    p.line(50, h-150, w-50, h-150)

    # Detailed Data Grid
    y = h - 185
    p.setFont("Helvetica-Bold", 12)
    p.setFillColor(colors.HexColor("#002B5B"))
    p.drawString(50, y, "SHIPMENT LOGISTICS & ENVIRONMENTAL DATA")
    y -= 30
    
    p.setFillColor(colors.black)
    p.setFont("Helvetica", 11)
    
    # Grid Layout
    items = list(data.items())
    for i in range(0, len(items), 2):
        p.drawString(70, y, f"• {items[i][0]}: {items[i][1]}")
        if i+1 < len(items):
            p.drawString(w/2 + 20, y, f"• {items[i+1][0]}: {items[i+1][1]}")
        y -= 25

    # Risk Analysis Section
    y -= 20
    p.setStrokeColor(colors.HexColor("#002B5B"))
    p.roundRect(50, y-90, w-100, 90, 8, stroke=1, fill=0)
    
    p.setFont("Helvetica-Bold", 15)
    p.drawString(75, y-30, "SECURITY & RISK STATUS")
    p.setFont("Helvetica", 12)
    p.drawString(75, y-55, f"Calculated Risk Probability: {score}%")
    
    # Color Coded Status
    if "Safe" in status: p.setFillColor(colors.darkgreen)
    elif "Caution" in status: p.setFillColor(colors.orange)
    else: p.setFillColor(colors.red)
    p.setFont("Helvetica-Bold", 13)
    p.drawString(75, y-78, f"Final Assessment: {status}")

    # Footer
    p.setFillColor(colors.HexColor("#002B5B"))
    p.setFont("Helvetica-Bold", 11)
    p.drawCentredString(w/2, 45, "Analyzed by CargoGuard AI (Your Shipping Intelligence Partner)")
    
    p.showPage()
    p.save()
    buffer.seek(0)
    return buffer

# ---------------- SIDEBAR ----------------
st.sidebar.header("📝 Shipment Data")
origin = st.sidebar.selectbox("Origin Port", PORT_LIST)
destination = st.sidebar.selectbox("Destination Port", PORT_LIST, index=1)
ship_type = st.sidebar.selectbox("Ship Type", ['Reefer Ship','Bulk Carrier','General Cargo Ship','LNG Carrier','Chemical Tanker','Oil Tanker','Container Ship','Ro-Ro Ship'])
product_cat = st.sidebar.selectbox("Cargo Category", ['Food','Automobile','Pharma','Machinery','FMCG','Chemicals','Electronics','Crude Oil'])

dist_km = st.sidebar.number_input("Distance (km)", 100, 20000, 8500)
ports_total = st.sidebar.number_input("Total Ports", 2, 50, 6)
ports_done = st.sidebar.number_input("Ports Crossed", 0, 50, 2)

st.sidebar.subheader("Environmental Factors")
weather_val = st.sidebar.slider("Weather Severity", 1, 5, 3)
congestion_val = st.sidebar.slider("Port Congestion (%)", 0, 100, 40)
traffic_val = st.sidebar.slider("Sea Traffic Index (%)", 0, 100, 43)

analyze = st.sidebar.button("🚀 Review")

# ---------------- DASHBOARD ----------------
st.title("🚢 CargoGuard AI Intelligence Dashboard")

if analyze:
    # Calculations
    risk_score = int((weather_val*10 + congestion_val + traffic_val) / 3)
    if risk_score <= 30: status_msg = "✅ Safe"
    elif risk_score <= 60: status_msg = "⚠️ Caution"
    else: status_msg = "🚨 Critical"
    
    progress_perc = int((ports_done / ports_total) * 100)

    # 1. VISUAL GAUGES
    col1, col2, col3 = st.columns(3)
    with col1: st.plotly_chart(create_gauge(weather_val, "Weather Severity", 5), use_container_width=True)
    with col2: st.plotly_chart(create_gauge(congestion_val, "Port Congestion"), use_container_width=True)
    with col3: st.plotly_chart(create_gauge(traffic_val, "Sea Traffic Density"), use_container_width=True)

    st.markdown("---")

    # 2. VOYAGE TRACKER
    st.subheader("Live Journey Tracking")
    st.write(f"**Route Sequence:** {origin} ➔ {destination}")
    st.progress(progress_perc / 100)
    st.write(f"**Current Progress:** {progress_perc}% completion")

    # 3. HIGH VISIBILITY METRICS
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Risk Assessment", status_msg)
    m2.metric("Total Distance", f"{dist_km} km")
    m3.metric("Cargo Category", product_cat)
    m4.metric("Vessel Type", ship_type.split(' ')[0])

    # 4. ENHANCED REPORT DOWNLOAD
    st.markdown("---")
    st.markdown("### 📄 Intelligence Report Export")
    full_report_data = {
        "Origin Port": origin,
        "Destination Port": destination,
        "Shipment Type": ship_type,
        "Cargo Type": product_cat,
        "Total Distance": f"{dist_km} km",
        "Environmental Weather": f"{weather_val}/5",
        "Average Congestion": f"{congestion_val}%",
        "Traffic Index": f"{traffic_val}%",
        "Voyage Completion": f"{progress_perc}%",
        "ETA Projecton": (datetime.now() + timedelta(days=int(dist_km/750))).strftime("%Y-%m-%d")
    }
    
    pdf_buf = generate_detailed_pdf(full_report_data, risk_score, status_msg)
    st.download_button(
        label="📥 Download Comprehensive PDF Analysis Report",
        data=pdf_buf,
        file_name=f"CargoGuard_Intelligence_{origin}.pdf",
        mime="application/pdf",
        use_container_width=True
    )

    # 5. TEAM FOOTER
    st.markdown(f"""
        <div class="footer-container">
            Made with ❤️ using Streamlit<br>
        </div>
        """, unsafe_allow_html=True)
else:
    st.info("👈 Please select the shipment data in the sidebar and click **Review** to generate the analysis.")