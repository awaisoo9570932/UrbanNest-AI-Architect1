import streamlit as st
import pandas as pd
from PIL import Image
from config import SETTINGS, DEFAULT_CONSTRUCTION_RATES
from database import init_db, load_transactions, add_transactions, load_rates, save_rate, save_project
from ai_architect_engine import analyze_plot_image, marla_from_dimensions, estimate_timeline
from property_ml_engine import train_property_model, predict_property
from construction_engine import estimate_construction, recommend_budget
from architectural_engine import create_floor_plan
from image_generation_engine import STYLES, generate_exterior
from report_engine import create_pdf_report

def _image_bytes(image):
    from io import BytesIO
    buf=BytesIO()
    image.save(buf,format="PNG")
    return buf.getvalue()

st.set_page_config(page_title=SETTINGS.app_name, page_icon="🏙️", layout="wide")
init_db()

st.markdown("""
<style>
.stApp {background:#0F172A;color:#F8FAFC}
.hero {padding:28px 30px;border:1px solid #475569;border-radius:18px;
background:linear-gradient(115deg,#1E293B,#0F172A);margin-bottom:18px}
.hero h1 {color:#F8FAFC;margin:0;font-size:2.1rem}
.hero p {color:#CBD5E1;margin:8px 0 0}
.gold-badge {display:inline-block;background:#78350F;color:#FDE68A;padding:5px 11px;
border-radius:30px;font-size:12px;font-weight:700;margin-bottom:10px}
.kpi {background:#1E293B;border:1px solid #475569;border-radius:14px;padding:16px}
.kpi-label {color:#CBD5E1;font-size:12px}
.kpi-value {color:#F59E0B;font-size:23px;font-weight:800;margin-top:5px}
div[data-testid="stMetric"] {background:#1E293B;border:1px solid #475569;padding:14px;border-radius:12px}
</style>
<div class="hero">
<span class="gold-badge">LAHORE PROPTECH • AI INTELLIGENCE</span>
<h1>🏙️ UrbanNest AI Architect</h1>
<p>Property intelligence, construction planning and architectural concept studio.</p>
</div>
""", unsafe_allow_html=True)

if "model" not in st.session_state:
    st.session_state.model = None
if "last_result" not in st.session_state:
    st.session_state.last_result = {}

with st.sidebar:
    st.title("Project Setup")
    customer = st.text_input("Customer / Project Name", "My Lahore Project")
    society_options = list(__import__("property_ml_engine").SOCIETY_BASE)
    society = st.selectbox("Society", society_options)
    plot_marla = st.selectbox("Plot Size (Marla)", [3,5,7,10,1,2], index=1)
    length = st.number_input("Plot Length (ft)", min_value=10.0, value=45.0, step=1.0)
    width = st.number_input("Plot Width / Frontage (ft)", min_value=10.0, value=25.0, step=1.0)
    floors = st.selectbox("Floors", [1,2,3,5], index=1)
    budget_lakh = st.slider("Construction Budget (PKR Lakh)", 20, 3000, 250, 10)
    st.caption("Budget is for construction only; land value is separate.")
    st.divider()
    input_mode = st.radio("Plot Photo Input", ["📁 Upload Photo", "📷 Live Camera"])
    photo = st.file_uploader("Upload plot photo", type=["jpg","jpeg","png"]) if input_mode.startswith("📁") else st.camera_input("Capture plot")

tabs = st.tabs(["Dashboard","Plot Intelligence","Property Valuation","Construction & Budget",
                "Floor Plan","AI Exterior Studio","Timeline & Reports","Admin / Data"])

# Dashboard
with tabs[0]:
    st.subheader("Project Overview")
    area = marla_from_dimensions(length,width)
    cols=st.columns(4)
    metrics=[("Plot Area",f"{area['area_sqft']:,.0f} sq.ft."),
             ("Calculated Marla",f"{area['marla']:.2f}"),
             ("Floors",str(floors)),("Budget",f"PKR {budget_lakh:,} Lakh")]
    for c,(label,value) in zip(cols,metrics):
        c.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div></div>',unsafe_allow_html=True)
    st.info("Start with Plot Intelligence and Property Valuation. All market and construction values are estimates unless backed by verified uploaded records.")

# Plot Vision
with tabs[1]:
    st.subheader("Plot Vision & Marla Analyzer")
    st.write("Upload/capture an image and optionally provide measured dimensions. Photo analysis does not establish legal boundaries.")
    if photo:
        try:
            result=analyze_plot_image(photo,length,width)
            a,b=st.columns(2)
            a.image(result["original"],caption="Original plot image",use_container_width=True)
            b.image(result["overlay"],caption="Gold edge overlay",use_container_width=True)
            x,y=st.columns(2)
            x.metric("Visual clearance indicator",f"{result['clearance_score']}%")
            y.metric("Image quality indicator",f"{result['image_quality_score']}%")
            st.success(f"Measured area from entered dimensions: {area['area_sqft']:,.0f} sq.ft. / {area['marla']:.2f} Marla (225 sq.ft. standard)")
            st.warning(result["warning"])
        except Exception as exc:
            st.error(f"Could not process image: {exc}")
    else:
        st.info("Add a plot photograph from the sidebar to view the edge overlay.")
    standard = st.selectbox("Marla Standard", [225.0,272.25], format_func=lambda x:f"{x:g} sq.ft. per Marla")
    conv=marla_from_dimensions(length,width,standard)
    st.metric("Marla conversion",f"{conv['marla']:.2f} Marla")

# Valuation
with tabs[2]:
    st.subheader("Hybrid Lahore Property Valuation")
    transactions=load_transactions()
    if st.button("Train / Refresh Property Model", type="primary"):
        try:
            st.session_state.model=train_property_model(transactions if len(transactions) else None)
            st.success("Model trained.")
        except Exception as exc: st.error(str(exc))
    if st.session_state.model is None:
        st.session_state.model=train_property_model(transactions if len(transactions) else None)
    model=st.session_state.model
    c1,c2,c3=st.columns(3)
    c1.metric("Validation R²",f"{model.metrics['r2']*100:.1f}%")
    c2.metric("MAE",f"PKR {model.metrics['mae_pkr']:,.0f}")
    c3.metric("Training rows",f"{model.sample_count:,}")
    st.caption(f"Dataset status: {model.dataset_type}. R² is test-set fit, not a guarantee of live market accuracy.")
    corner=st.checkbox("Corner Plot")
    boulevard=st.checkbox("Main Boulevard")
    park=st.checkbox("Park Facing")
    road=st.select_slider("Road Width (ft)",options=[20,25,30,40,60],value=30)
    if st.button("Predict Land Value",type="primary"):
        prediction=predict_property(model,society,plot_marla,corner,boulevard,park,road)
        st.session_state.last_result["land_value"]=prediction["value_pkr"]
        st.metric("Estimated Land Value",f"PKR {prediction['value_pkr']:,.0f}")
        st.write(f"Indicative range: PKR {prediction['low_pkr']:,.0f} – {prediction['high_pkr']:,.0f}")
        st.write(f"Price per Marla: PKR {prediction['price_per_marla']:,.0f}")
        st.caption(prediction["confidence_label"])
    if model.dataset_type == "SYNTHETIC DEMO DATA":
        st.warning("DEMO ESTIMATE — model is trained on synthetic examples, not verified Lahore sale transactions. Upload verified transactions in Admin / Data.")

# Construction
with tabs[3]:
    st.subheader("Construction Cost & Budget Advisor")
    rates_df=load_rates()
    rates=dict(zip(rates_df["standard"],rates_df["rate_per_sqft"]))
    standard=st.selectbox("Construction Standard",list(rates),index=min(2,len(rates)-1))
    covered_area=st.number_input("Total Covered Area (sq.ft.)",min_value=100.0,value=float(area["area_sqft"]*.65*floors),step=50.0)
    contingency=st.slider("Contingency (%)",0,20,7)
    if st.button("Calculate Construction Estimate",type="primary"):
        estimate=estimate_construction(covered_area,floors,standard,rates,contingency)
        st.session_state.last_result["build_cost"]=estimate["total_cost_pkr"]
        st.metric("Estimated Total Cost",f"PKR {estimate['total_cost_pkr']:,.0f}")
        left,right=st.columns(2)
        left.write({"Grey structure":f"PKR {estimate['grey_cost_pkr']:,.0f}",
                    "Finishing & services":f"PKR {estimate['finishing_and_services_pkr']:,.0f}",
                    "Contingency":f"PKR {estimate['contingency_pkr']:,.0f}"})
        right.write({k:v for k,v in estimate.items() if k.endswith("_est")})
        st.warning(estimate["disclaimer"])
    st.divider()
    st.markdown("**Budget-based design suggestion**")
    budget_standard=st.selectbox("Budget option standard",list(rates),index=2)
    suggestion=recommend_budget(budget_lakh,plot_marla,floors,budget_standard,rates)
    st.metric("Indicative affordable covered area",f"{suggestion['recommended_area_sqft']:,.0f} sq.ft.")
    st.write("Requested design fits budget." if suggestion["fits_requested_design"] else "Consider reducing covered area, floors or finishing standard.")
    st.caption(f"Estimated budget allocation: PKR {suggestion['estimated_cost_pkr']:,.0f}")

# Floor plan
with tabs[4]:
    st.subheader("Conceptual 2D Architectural Naqsha")
    plaza=st.toggle("Commercial / Apartment Plaza")
    if st.button("Generate Floor Plan"):
        plan=create_floor_plan(width,length,floors,plaza)
        st.image(plan.getvalue(),caption="Conceptual layout — dimensions are proportional planning zones.")
        st.download_button("Download Floor Plan PNG",plan.getvalue(),"urbannest_floor_plan.png","image/png")
    st.warning("Concept only. A licensed architect/structural engineer must verify setbacks, ventilation, bylaws and structural design.")

# Exterior
with tabs[5]:
    st.subheader("Photorealistic AI Exterior Studio")
    theme=st.selectbox("Exterior Color Theme",["White & Charcoal Grey","Warm Beige & Teak Wood","Classic Cream & Terracotta","Royal Navy & Off-White"])
    tier=st.selectbox("Budget Tier",["Standard","Premium","Luxury"])
    frontage=st.number_input("Frontage for render (ft)",min_value=10.0,value=float(width))
    st.write("Three distinct styles will be generated. External image service availability and output consistency can vary.")
    if st.button("Generate 3 Custom AI House Renders",type="primary"):
        for name,prompt_style in STYLES:
            with st.spinner(f"Generating {name}..."):
                result=generate_exterior(prompt_style,plot_marla,floors,tier,theme,frontage)
            st.markdown(f"**{name}**")
            st.image(result["image"],use_container_width=True)
            st.caption(f"Source: {result['source']}")
            with st.expander("View generation prompt"): st.write(result["prompt"])
            st.download_button(f"Download {name} image",data=_image_bytes(result["image"]),
                               file_name=f"urbannest_{name.lower().replace(' ','_')}.png",mime="image/png",key=f"dl_{name}")
    st.caption("AI images are conceptual visualizations, not construction drawings or guaranteed dimensionally exact designs.")

# Timeline and report
with tabs[6]:
    st.subheader("Construction Timeline & Project Report")
    timeline=estimate_timeline(floors,covered_area if "covered_area" in locals() else area["area_sqft"]*.65*floors,
                               "A-Class Turnkey")
    st.metric("Estimated Completion",f"{timeline['total_months']} months")
    st.write(timeline)
    report_data={"society":society,"plot_marla":plot_marla,
                 "covered_area_sqft":covered_area if "covered_area" in locals() else area["area_sqft"]*.65*floors,
                 "floors":floors,"land_value":st.session_state.last_result.get("land_value",0),
                 "build_cost":st.session_state.last_result.get("build_cost",0)}
    if st.button("Save Project & Build PDF Report"):
        try:
            save_project({"customer":customer,"society":society,"plot_marla":plot_marla,
                          "covered_area_sqft":report_data["covered_area_sqft"],"floors":floors,
                          "budget_lakh":budget_lakh,"estimated_land_value":report_data["land_value"],
                          "estimated_build_cost":report_data["build_cost"]})
            st.success("Project saved to local SQLite database.")
        except Exception as exc: st.error(str(exc))
    pdf=create_pdf_report(report_data)
    st.download_button("Download Project PDF",pdf.getvalue(),"urbannest_project_report.pdf","application/pdf")

# Admin
with tabs[7]:
    st.subheader("Admin & Verified Market Data")
    st.markdown("Upload a CSV of verified transactions. Required columns: `society, marla, price_pkr, source`. Optional: block_name, corner, main_boulevard, park_facing, road_width_ft, transaction_date.")
    uploaded=st.file_uploader("Upload transaction CSV",type=["csv"],key="transactions_csv")
    if uploaded and st.button("Import Verified Transactions"):
        try:
            df=pd.read_csv(uploaded)
            add_transactions(df)
            st.success(f"Imported {len(df)} rows. Retrain the model in Property Valuation.")
        except Exception as exc: st.error(f"Import failed: {exc}")
    st.divider()
    st.markdown("**Construction rate editor (PKR / sq.ft.)**")
    current=load_rates()
    for _,row in current.iterrows():
        new_rate=st.number_input(row["standard"],min_value=1.0,value=float(row["rate_per_sqft"]),step=100.0,key=f"rate_{row['standard']}")
        if st.button(f"Update {row['standard']}",key=f"save_{row['standard']}"):
            save_rate(row["standard"],new_rate)
            st.success("Rate updated.")
    st.caption("For deployment, protect this page with proper authentication before exposing it to multiple users.")
