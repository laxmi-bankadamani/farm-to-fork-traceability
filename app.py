import streamlit as st
import pandas as pd
import os, uuid, json
from datetime import date, timedelta
from PIL import Image

from modules.mrl_checker import load_mrl_database, check_compliance, get_compliance_summary
from modules.report_generator import generate_report
from modules.docx_builder import build_docx
from modules.qr_generator import generate_qr, generate_report_url, save_report_json

st.set_page_config(page_title="Farm-to-Fork Traceability", page_icon="🌾", layout="wide")

st.markdown("""
<style>
.main-header{background:linear-gradient(135deg,#1B5E20,#4CAF50);padding:2rem;
border-radius:12px;text-align:center;color:white;margin-bottom:2rem;}
</style>""", unsafe_allow_html=True)

st.markdown('<div class="main-header"><h1>🌾 Farm-to-Fork Traceability System</h1>'
            '</div>',
            unsafe_allow_html=True)

# ── Report viewer mode (phone scans QR → opens this page with ?report=ID) ──────
params = st.query_params
if "report" in params:
    rid = params["report"]
    json_path = f"reports/{rid}.json"
    if os.path.exists(json_path):
        with open(json_path) as f:
            d = json.load(f)
        fd = d["farm_data"]
        sm = d["summary"]
        st.title("🌾 Farm-to-Fork Traceability Report")
        st.subheader(f"Report ID: {rid}")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Farmer:** {fd.get('farmer_name','')}")
            st.markdown(f"**Location:** {fd.get('location','')}")
            st.markdown(f"**Crop:** {fd.get('crop','')}")
            st.markdown(f"**Area:** {fd.get('area_acres','')} acres")
        with col2:
            st.markdown(f"**Harvest Date:** {fd.get('harvest_date','')}")
            st.markdown(f"**Water Source:** {fd.get('water_source','')}")
            st.markdown(f"**Soil Type:** {fd.get('soil_type','')}")
            st.markdown(f"**Fertilisers:** {fd.get('fertilisers','')}")
        st.divider()
        status = sm.get("overall_status", "")
        color = "green" if status == "COMPLIANT" else "red"
        st.markdown(f"<h2 style='color:{color}'>Overall Status: {status}</h2>", unsafe_allow_html=True)
        m1, m2, m3 = st.columns(3)
        m1.metric("✅ Passed", sm.get("passed", 0))
        m2.metric("❌ Failed", sm.get("failed", 0))
        m3.metric("⚠️ Unknown", sm.get("not_found", 0))
        st.subheader("Pesticide Compliance Details")
        rows = d.get("compliance", [])
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True)
        if d.get("narrative"):
            with st.expander("📄 Full Traceability Narrative"):
                st.text(d["narrative"])
        st.info("Report verified against FSSAI MRL Compendium. Farm-to-Fork Traceability System.")
    else:
        st.error(f"Report {rid} not found. Make sure the report was generated on this machine.")
    st.stop()

# ── Main input form ──────────────────────────────────────────────────────────────

@st.cache_data
def load_db():
    return load_mrl_database("data/fssai_mrl.csv")

mrl_db = load_db()

PRESETS = {
    "Tomato": {
        "farmer_name": "Ramesh Kumar", "location": "Nashik, Maharashtra",
        "crop": "Tomato", "area_acres": 2.5,
        "sowing_date": "2024-06-01", "harvest_date": "2024-09-15",
        "water_source": "Drip Irrigation (Bore Well)", "soil_type": "Red Laterite",
        "fertilisers": "DAP, Urea, Vermicompost",
        "pesticides": [{"name": "Chlorpyrifos", "dose_ppm": 0.4},
                       {"name": "Mancozeb", "dose_ppm": 2.5},
                       {"name": "Imidacloprid", "dose_ppm": 0.8}]
    },
    "Leafy Greens": {
        "farmer_name": "Sunita Devi", "location": "Bengaluru, Karnataka",
        "crop": "Leafy Greens", "area_acres": 1.0,
        "sowing_date": "2024-07-10", "harvest_date": "2024-08-25",
        "water_source": "Canal Irrigation", "soil_type": "Black Cotton Soil",
        "fertilisers": "NPK 19-19-19, Cow Dung Manure",
        "pesticides": [{"name": "Chlorpyrifos", "dose_ppm": 5.0},
                       {"name": "Cypermethrin", "dose_ppm": 0.8}]
    },
    "Rice": {
        "farmer_name": "Arjun Patil", "location": "Thanjavur, Tamil Nadu",
        "crop": "Rice", "area_acres": 5.0,
        "sowing_date": "2024-05-15", "harvest_date": "2024-09-30",
        "water_source": "Canal (Cauvery Delta)", "soil_type": "Alluvial Clay",
        "fertilisers": "Urea, SSP, Zinc Sulphate",
        "pesticides": [{"name": "Chlorpyrifos", "dose_ppm": 0.08},
                       {"name": "Tricyclazole", "dose_ppm": 0.9}]
    }
}

st.sidebar.header("🌱 Quick Demo Presets")
preset = st.sidebar.selectbox("Load Demo Crop", ["-- None --", "Tomato", "Leafy Greens", "Rice"])
default = PRESETS.get(preset, {}) if preset != "-- None --" else {}

st.header("📋 Farmer Input Log")
col1, col2 = st.columns(2)
with col1:
    farmer_name  = st.text_input("Farmer Name *",   value=default.get("farmer_name", ""))
    location     = st.text_input("Farm Location *", value=default.get("location", ""))
    crop         = st.selectbox("Crop *", ["Tomato", "Leafy Greens", "Rice"],
                    index=["Tomato","Leafy Greens","Rice"].index(default.get("crop","Tomato")) if default.get("crop") else 0)
    area_acres   = st.number_input("Farm Area (acres)", min_value=0.1, value=float(default.get("area_acres", 1.0)))
with col2:
    sowing_date  = st.date_input("Sowing Date",  value=pd.to_datetime(default.get("sowing_date",  date.today()-timedelta(90))))
    harvest_date = st.date_input("Harvest Date", value=pd.to_datetime(default.get("harvest_date", date.today())))
    water_source = st.text_input("Water Source", value=default.get("water_source", ""))
    soil_type    = st.text_input("Soil Type",    value=default.get("soil_type", ""))

fertilisers = st.text_area("Fertilisers Used", value=default.get("fertilisers", ""))

st.subheader("🧪 Pesticides Applied")
preset_pests = default.get("pesticides", [{"name":"","dose_ppm":0.0}])
n_pests = st.number_input("Number of pesticides", min_value=1, max_value=10, value=len(preset_pests))

pesticides_input = []
for i in range(int(n_pests)):
    c1, c2 = st.columns(2)
    p = preset_pests[i] if i < len(preset_pests) else {}
    with c1:
        pname = st.text_input(f"Pesticide #{i+1} Name", key=f"pn{i}", value=p.get("name",""))
    with c2:
        pdose = st.number_input(f"Dose (ppm) #{i+1}", key=f"pd{i}", min_value=0.0,
                                value=float(p.get("dose_ppm",0.0)), step=0.01, format="%.3f")
    if pname:
        pesticides_input.append({"name": pname, "dose_ppm": pdose})

st.divider()
if st.button("🚀 Generate Traceability Report", type="primary", use_container_width=True):
    if not farmer_name or not location or not pesticides_input:
        st.error("Please fill Farmer Name, Location, and at least one pesticide.")
    else:
        farm_data = {
            "farmer_name": farmer_name, "location": location, "crop": crop,
            "area_acres": area_acres, "sowing_date": str(sowing_date),
            "harvest_date": str(harvest_date), "water_source": water_source,
            "soil_type": soil_type, "fertilisers": fertilisers,
        }

        with st.spinner("🔍 Checking FSSAI MRL compliance..."):
            results = check_compliance(crop, pesticides_input, mrl_db)
            summary = get_compliance_summary(results)

        st.header("✅ Compliance Results")
        m1,m2,m3,m4 = st.columns(4)
        m1.metric("Overall", summary["overall_status"])
        m2.metric("✅ Pass", summary["passed"])
        m3.metric("❌ Fail", summary["failed"])
        m4.metric("⚠️ Unknown", summary["not_found"])

        table_rows = [{
            "Pesticide": r.pesticide,
            "Applied (ppm)": r.applied_dose_ppm,
            "MRL Limit (ppm)": r.mrl_limit_ppm or "N/A",
            "Schedule": r.fssai_schedule,
            "Status": r.status
        } for r in results]
        st.dataframe(pd.DataFrame(table_rows), use_container_width=True)

        with st.spinner("🤖 Generating AI narrative (15-20 sec)..."):
            narrative = generate_report(farm_data, results, summary)

        with st.expander("📄 Preview Narrative"):
            st.text(narrative)

        report_id = str(uuid.uuid4())[:8].upper()
        os.makedirs("qrcodes", exist_ok=True)
        os.makedirs("reports",  exist_ok=True)

        qr_path   = f"qrcodes/qr_{report_id}.png"
        docx_path = f"reports/report_{crop.replace(' ','_')}_{report_id}.docx"

        with st.spinner("🔗 Generating QR code..."):
            qr_url = generate_report_url(report_id, farm_data, summary, results, narrative)
            generate_qr(qr_url, qr_path)

        with st.spinner("📝 Building DOCX report..."):
            build_docx(farm_data, results, summary, narrative, qr_path, docx_path)

        st.success(f"✅ Report Ready! ID: {report_id}")

        # Show QR + instructions
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("📱 Scan QR Code")
            st.image(Image.open(qr_path), width=250)
        with c2:
            st.subheader("📥 Download Report")
            with open(docx_path, "rb") as f:
                st.download_button("⬇️ Download DOCX Report", f.read(),
                    file_name=f"TraceabilityReport_{crop}_{report_id}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True)