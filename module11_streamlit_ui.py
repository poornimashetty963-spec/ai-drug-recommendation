import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import sys
import math
from io import StringIO

st.set_page_config(page_title="AI Drug Recommendation System", page_icon="💊", layout="wide")

PAGES = [
    "🏠 Home", "🔍 Drug Search", "💊 Drug Recommendation",
    "🔄 Alternative Medicines", "⚠️ Side Effects",
    "🧬 Drug Interactions", "🤖 Personalized Recommendation",
    "📊 Analytics", "📄 Reports", "👤 Patient Profile", "ℹ️ About"
]

# ---------- Import project modules ----------
BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
sys.path.insert(0, BASE_DIR)

DATA_PATH = os.path.join(DATA_DIR, "drugs_cleaned.csv")

@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)

df = load_data()

from module5_medicine_search import build_search_index, search as m5_search
from module6_drug_recommendation import get_drug_condition, recommend_by_condition
from module7_alternative_medicine import find_medicine as m7_find, get_alternatives
from module8_side_effect_prediction import predict_side_effects
from module9_drug_interaction import check_interactions, check_condition_overlap, find_medicine as m9_find
from module10_personalized_recommendation import (
    find_medicine as m10_find, get_condition as m10_condition,
    get_alternatives as m10_alternatives, allergy_warning,
    condition_warning, same_class_as_current, confidence_score
)

# ---------- Initialize session state ----------
if "search_results" not in st.session_state:
    st.session_state.search_results = None
if "rec_results" not in st.session_state:
    st.session_state.rec_results = None
if "alt_results" not in st.session_state:
    st.session_state.alt_results = None
if "se_results" not in st.session_state:
    st.session_state.se_results = None
if "interaction_results" not in st.session_state:
    st.session_state.interaction_results = None
if "personalized_results" not in st.session_state:
    st.session_state.personalized_results = None
if "patient_age" not in st.session_state:
    st.session_state.patient_age = 30
if "patient_disease" not in st.session_state:
    st.session_state.patient_disease = ""
if "patient_allergy" not in st.session_state:
    st.session_state.patient_allergy = ""
if "patient_medication" not in st.session_state:
    st.session_state.patient_medication = ""

# ---------- Build search index once ----------
@st.cache_resource
def get_search_index():
    return build_search_index()

vectorizer, tfidf_matrix, drug_stats = get_search_index()

# ---------- CSS ----------
st.markdown("""
<style>
.stApp{
background-image:url('https://images.unsplash.com/photo-1576091160550-2173dba999ef');
background-size:cover;
background-attachment:fixed;
background-color:rgba(0,0,0,0.7);
background-blend-mode:overlay;
}
.main-card{
background:rgba(255,255,255,0.12);
backdrop-filter:blur(14px);
padding:20px;
border-radius:20px;
box-shadow:0 8px 32px rgba(0,0,0,0.4);
margin-bottom:20px;
}
.big-title{
font-size:40px;
font-weight:bold;
color:white;
text-align:center;
}
.sub-title{
font-size:20px;
color:white;
text-align:center;
}
.metric-card{
background:rgba(255,255,255,0.12);
backdrop-filter:blur(14px);
padding:20px;
border-radius:20px;
text-align:center;
color:white;
box-shadow:0 8px 32px rgba(0,0,0,0.4);
margin-bottom:15px;
}

/* ---- ALL TEXT WHITE ---- */
label, .stTextInput label, .stSlider label, .stSelectbox label,
.stNumberInput label, .stTextArea label, .stDateInput label,
.stTimeInput label, .stMultiselect label, .stRadio label,
.stCheckbox label, .stColorPicker label, p, span, li, h1, h2, h3, h4, h5, h6{
color:white !important;
}

/* ---- SIDEBAR ---- */
section[data-testid="stSidebar"]{
background:rgba(0,0,0,0.75) !important;
backdrop-filter:blur(10px);
}
section[data-testid="stSidebar"] .stRadio label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span{
color:white !important;
}
section[data-testid="stSidebar"] hr{
border-color:rgba(255,255,255,0.2);
}

/* ---- TEXT / NUMBER / SELECT INPUTS ---- */
.stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] span,
.stTextArea textarea, .stDateInput input, .stTimeInput input, .stMultiselect div[data-baseweb="select"] span{
background-color:rgba(0,0,0,0.5) !important;
color:white !important;
border-color:rgba(255,255,255,0.3) !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder{
color:rgba(255,255,255,0.5) !important;
}

/* ---- SELECT BOX DROPDOWN ---- */
div[data-baseweb="select"] ul{
background:rgba(0,0,0,0.9) !important;
}
div[data-baseweb="select"] li{
color:white !important;
}
div[data-baseweb="select"] li:hover{
background:rgba(255,255,255,0.15) !important;
}

/* ---- SLIDER ---- */
.stSlider div[data-baseweb="slider"] div{
color:white !important;
}

/* ---- BUTTONS ---- */
.stButton button, .stDownloadButton button{
background:rgba(0,123,255,0.8) !important;
color:white !important;
border:none !important;
font-weight:600;
}
.stButton button:hover, .stDownloadButton button:hover{
background:rgba(0,123,255,1) !important;
}

/* ---- INFO / SUCCESS / WARNING / ERROR ---- */
.stAlert{
background:rgba(0,0,0,0.6) !important;
backdrop-filter:blur(8px);
border:1px solid rgba(255,255,255,0.15) !important;
}
.stAlert p{color:white !important;}

/* ---- EXPANDER ---- */
.streamlit-expanderHeader{
color:white !important;
background:rgba(0,0,0,0.4) !important;
border-radius:10px;
}
.streamlit-expanderContent{
background:rgba(0,0,0,0.2) !important;
border-radius:0 0 10px 10px;
}

/* ---- TABS ---- */
.stTabs button{
color:rgba(255,255,255,0.7) !important;
}
.stTabs button[aria-selected="true"]{
color:white !important;
border-bottom-color:#4FC3F7 !important;
}

/* ---- DATAFRAME ---- */
[data-testid="stDataFrame"]{
background:rgba(0,0,0,0.3) !important;
border-radius:10px;
overflow:hidden;
}
[data-testid="stDataFrame"] table{
color:white !important;
background:rgba(0,0,0,0.2) !important;
}
[data-testid="stDataFrame"] th{
background:rgba(0,0,0,0.5) !important;
color:#4FC3F7 !important;
font-weight:700;
}
[data-testid="stDataFrame"] td{
background:rgba(0,0,0,0.15) !important;
color:white !important;
border-color:rgba(255,255,255,0.1) !important;
}

/* ---- SUBHEADER ---- */
.stSubheader{color:white !important;}

/* ---- JSON ---- */
.stJson{
background:rgba(0,0,0,0.4) !important;
color:white !important;
border-radius:10px;
}

/* ---- SELECT SLIDER (sidebar sliders etc) ---- */
div[role="radiogroup"] label{
color:white !important;
}

/* ---- TABS IN DARK ---- */
div[data-testid="stTabs"] button p{color:rgba(255,255,255,0.8) !important;}
div[data-testid="stTabs"] button[aria-selected="true"] p{color:white !important;}

/* ---- SIDEBAR RADIO ITEMS ---- */
.stSidebar .stRadio div[role="radiogroup"] label{
background:rgba(255,255,255,0.05) !important;
border-radius:8px;
padding:6px 12px;
margin:2px 0;
}
.stSidebar .stRadio div[role="radiogroup"] label:hover{
background:rgba(255,255,255,0.12) !important;
}

/* ---- FLOATING RIGHT-SIDE NAVIGATION ---- */
.floating-nav{
position:fixed;
right:12px;
top:50%;
transform:translateY(-50%);
z-index:9999;
background:rgba(0,0,0,0.75);
backdrop-filter:blur(14px);
border-radius:16px;
padding:8px;
display:flex;
flex-direction:column;
gap:2px;
box-shadow:0 8px 32px rgba(0,0,0,0.4);
border:1px solid rgba(255,255,255,0.1);
max-height:90vh;
overflow-y:auto;
}
.floating-nav::-webkit-scrollbar{
width:3px;
}
.floating-nav::-webkit-scrollbar-thumb{
background:rgba(255,255,255,0.3);
border-radius:3px;
}
.nav-item{
display:flex;
align-items:center;
gap:10px;
padding:8px 10px;
border-radius:10px;
color:rgba(255,255,255,0.6);
text-decoration:none;
transition:all 0.3s cubic-bezier(0.4,0,0.2,1);
white-space:nowrap;
overflow:hidden;
width:38px;
font-size:14px;
}
.nav-item:hover{
width:175px;
background:rgba(255,255,255,0.12);
color:white;
}
.nav-item.active{
background:rgba(0,123,255,0.25);
color:white;
border-left:3px solid #4FC3F7;
}
.nav-icon{
font-size:18px;
min-width:20px;
text-align:center;
flex-shrink:0;
}
.nav-text{
opacity:0;
transition:opacity 0.3s ease;
font-size:13px;
font-weight:500;
}
.nav-item:hover .nav-text{
opacity:1;
}
.nav-item.active .nav-text{
opacity:1;
}
.nav-divider{
height:1px;
background:rgba(255,255,255,0.15);
margin:4px 6px;
}
.clear-btn{
margin-top:2px;
}
.clear-btn:hover{
background:rgba(255,0,0,0.15) !important;
}
@media(max-width:768px){
.floating-nav{
right:50%;
transform:translateX(50%);
top:auto;
bottom:8px;
flex-direction:row;
padding:6px 8px;
max-height:none;
gap:0;
border-radius:12px;
}
.nav-item{
width:30px;
padding:5px 6px;
}
.nav-item:hover{
width:30px;
}
.nav-item:hover .nav-text{
opacity:0;
}
.nav-text{
display:none;
}
.nav-icon{
font-size:15px;
min-width:16px;
}
.nav-divider{
width:1px;
height:16px;
margin:0 3px;
}
.clear-btn{
margin-top:0;
}
}
</style>
""", unsafe_allow_html=True)

# ---------- Header ----------
st.markdown("""
<div class='main-card'>
<div class='big-title'>
  🩺 AI Drug Recommendation & Interaction Prediction System
</div>
<div class='sub-title'>
  Your Smart Healthcare Assistant powered by Artificial Intelligence
</div>
</div>
""", unsafe_allow_html=True)

# ---------- Read current page from query params ----------
query_params = st.query_params
page_idx = query_params.get("nav", "0")
try:
    menu = PAGES[int(page_idx)]
except (ValueError, IndexError):
    menu = PAGES[0]
    page_idx = "0"

# ---------- Floating Right-Side Navigation ----------
nav_items_data = [
    ("0", "🏠", "Home"),
    ("1", "🔍", "Drug Search"),
    ("2", "💊", "Drug Recommendation"),
    ("3", "🔄", "Alternative Meds"),
    ("4", "⚠️", "Side Effects"),
    ("5", "🧬", "Interactions"),
    ("6", "🤖", "Personalized"),
    ("7", "📊", "Analytics"),
    ("8", "📄", "Reports"),
    ("9", "👤", "Patient Profile"),
    ("10", "ℹ️", "About"),
]
nav_links = ""
for idx, icon, label in nav_items_data:
    active_cls = "active" if idx == page_idx else ""
    nav_links += f'<a href="?nav={idx}" class="nav-item {active_cls}" title="{label}"><span class="nav-icon">{icon}</span><span class="nav-text">{label}</span></a>'
st.markdown(f"""
<div class="floating-nav">
{nav_links}
<div class="nav-divider"></div>
<a href="?nav=0" class="nav-item clear-btn" title="Clear All"><span class="nav-icon">🗑️</span><span class="nav-text">Clear</span></a>
</div>
""", unsafe_allow_html=True)

# ===================== HOME =====================
if menu == "🏠 Home":
    drug_count = df["drugName"].nunique()
    unique_conditions = df["condition"].nunique()
    total_reviews = len(df)
    avg_rating = round(df["rating"].mean(), 1)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>💊 Total Drugs</h3>
            <h2>{drug_count}</h2>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>🏷️ Conditions</h3>
            <h2>{unique_conditions}</h2>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <h3>📝 Reviews</h3>
            <h2>{total_reviews}</h2>
        </div>""", unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <h3>⭐ Avg Rating</h3>
            <h2>{avg_rating}</h2>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_a, col_b = st.columns(2)
    with col_a:
        top_conditions = df["condition"].value_counts().head(10).reset_index()
        top_conditions.columns = ["Condition", "Count"]
        fig = px.bar(top_conditions, x="Count", y="Condition", orientation="h",
                     title="Top 10 Medical Conditions", color="Count",
                     color_continuous_scale="blues")
        fig.update_layout(height=400, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="white")
        st.plotly_chart(fig, use_container_width=True)
    with col_b:
        rating_dist = df["rating"].value_counts().sort_index().reset_index()
        rating_dist.columns = ["Rating", "Count"]
        fig2 = px.line(rating_dist, x="Rating", y="Count", title="Rating Distribution",
                       markers=True)
        fig2.update_layout(height=400, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                           font_color="white")
        st.plotly_chart(fig2, use_container_width=True)

# ===================== DRUG SEARCH =====================
elif menu == "🔍 Drug Search":
    st.markdown("<div class='main-card'><h2 style='color:white;'>🔍 Medicine Search</h2></div>", unsafe_allow_html=True)
    query = st.text_input("Search by medicine name, condition, or symptom:")
    top_k = st.slider("Number of results:", 3, 15, 5)
    if st.button("Search", type="primary") and query:
        results = m5_search(query, vectorizer, tfidf_matrix, drug_stats, top_k)
        st.session_state.search_results = results
    if st.session_state.search_results:
        r = st.session_state.search_results
        if r:
            data = pd.DataFrame(r)
            st.dataframe(data, use_container_width=True, hide_index=True)
            fig = px.bar(data, x="drug", y="score", title="Search Relevance Scores",
                         color="score", color_continuous_scale="blues",
                         labels={"drug": "Medicine", "score": "Similarity %"})
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font_color="white")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No matching medicines found.")

# ===================== DRUG RECOMMENDATION =====================
elif menu == "💊 Drug Recommendation":
    st.markdown("<div class='main-card'><h2 style='color:white;'>💊 Drug Recommendation Engine</h2></div>", unsafe_allow_html=True)
    drug_name = st.text_input("Enter a medicine name to get recommendations:")
    top_n = st.slider("Number of recommendations:", 3, 10, 5)
    if st.button("Recommend", type="primary") and drug_name:
        condition = get_drug_condition(drug_name)
        if condition is None:
            st.error(f"Medicine '{drug_name}' not found in the dataset.")
            st.session_state.rec_results = None
        else:
            results = recommend_by_condition(condition, drug_name, top_n)
            if results is not None and not results.empty:
                st.session_state.rec_results = {"drug": drug_name, "condition": condition, "results": results}
            else:
                st.warning(f"No other medicines found for condition '{condition}'.")
                st.session_state.rec_results = None
    if st.session_state.rec_results:
        info = st.session_state.rec_results
        st.info(f"**Medicine:** {info['drug']}  |  **Condition:** {info['condition']}")
        st.dataframe(info["results"], use_container_width=True, hide_index=True)
        rdf = info["results"]
        fig = px.bar(rdf, x="drugName", y="score",
                     title=f"Recommendation Scores for '{info['drug']}'",
                     color="score", color_continuous_scale="greens",
                     labels={"drugName": "Medicine", "score": "Score"})
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="white")
        st.plotly_chart(fig, use_container_width=True)

# ===================== ALTERNATIVE MEDICINES =====================
elif menu == "🔄 Alternative Medicines":
    st.markdown("<div class='main-card'><h2 style='color:white;'>🔄 Alternative Medicine Suggestions</h2></div>", unsafe_allow_html=True)
    alt_drug = st.text_input("Enter a medicine name to find alternatives:")
    alt_top_n = st.slider("Number of alternatives:", 3, 10, 5, key="alt_slider")
    if st.button("Find Alternatives", type="primary") and alt_drug:
        match = m7_find(alt_drug)
        if match.empty:
            st.error(f"Medicine '{alt_drug}' not found in dataset.")
            st.session_state.alt_results = None
        else:
            condition = match.iloc[0]["condition"]
            alternatives = get_alternatives(condition, alt_drug, alt_top_n)
            if not alternatives.empty:
                st.session_state.alt_results = {"drug": alt_drug, "condition": condition, "alternatives": alternatives}
            else:
                st.warning(f"No alternative medicines found for condition '{condition}'.")
                st.session_state.alt_results = None
    if st.session_state.alt_results:
        info = st.session_state.alt_results
        st.info(f"**Medicine:** {info['drug']}  |  **Condition:** {info['condition']}")
        st.dataframe(info["alternatives"], use_container_width=True, hide_index=True)
        adf = info["alternatives"]
        fig = px.bar(adf, x="drugName", y="avg_rating",
                     title=f"Alternative Medicines for '{info['drug']}' (by Rating)",
                     color="avg_rating", color_continuous_scale="teal",
                     labels={"drugName": "Medicine", "avg_rating": "Avg Rating"})
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="white")
        st.plotly_chart(fig, use_container_width=True)

# ===================== SIDE EFFECTS =====================
elif menu == "⚠️ Side Effects":
    st.markdown("<div class='main-card'><h2 style='color:white;'>⚠️ Side-Effect Prediction System</h2></div>", unsafe_allow_html=True)
    se_drug = st.text_input("Enter a medicine name to predict side effects:", key="se_input")
    if st.button("Predict Side Effects", type="primary") and se_drug:
        results = predict_side_effects(se_drug)
        if results is None:
            st.error(f"Medicine '{se_drug}' not found in dataset.")
            st.session_state.se_results = None
        elif not results:
            st.info(f"No known side effects detected for '{se_drug}'.")
            st.session_state.se_results = None
        else:
            st.session_state.se_results = {"drug": se_drug, "results": results}
    if st.session_state.se_results:
        info = st.session_state.se_results
        rdf = pd.DataFrame(info["results"], columns=["Side Effect", "Risk Score", "Mentions"])
        rdf["Risk Level"] = rdf["Risk Score"].apply(
            lambda x: "🔴 HIGH" if x >= 50 else ("🟡 MEDIUM" if x >= 25 else "🟢 LOW")
        )
        st.dataframe(rdf, use_container_width=True, hide_index=True)
        fig = px.bar(rdf, x="Side Effect", y="Risk Score",
                     title=f"Predicted Side Effects for '{info['drug']}'",
                     color="Risk Score", color_continuous_scale="reds",
                     text="Risk Score")
        fig.update_traces(texttemplate="%{text}%", textposition="outside")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="white")
        st.plotly_chart(fig, use_container_width=True)

# ===================== DRUG INTERACTIONS =====================
elif menu == "🧬 Drug Interactions":
    st.markdown("<div class='main-card'><h2 style='color:white;'>🧬 Drug Interaction Checking</h2></div>", unsafe_allow_html=True)
    st.markdown("<p style='color:white;'>Enter medicine names separated by commas.</p>", unsafe_allow_html=True)
    drugs_input = st.text_input("e.g., Warfarin, Aspirin, Ibuprofen")
    if st.button("Check Interactions", type="primary") and drugs_input:
        drugs = [d.strip() for d in drugs_input.split(",") if d.strip()]
        if len(drugs) < 2:
            st.warning("Please enter at least 2 medicine names.")
        else:
            missing = [d for d in drugs if m9_find(d).empty]
            interactions = check_interactions(drugs)
            warnings = check_condition_overlap(drugs)
            st.session_state.interaction_results = {
                "drugs": drugs, "missing": missing,
                "interactions": interactions, "warnings": warnings
            }
    if st.session_state.interaction_results:
        info = st.session_state.interaction_results
        st.info(f"**Drugs checked:** {', '.join(info['drugs'])}")
        if info["missing"]:
            st.warning(f"Not in dataset: {', '.join(info['missing'])} (check will still run on known drugs)")
        if info["interactions"]:
            idf = pd.DataFrame(info["interactions"], columns=["Drug 1", "Drug 2", "Risk", "Description", "Source"])
            idf["Risk"] = idf["Risk"].apply(lambda x: f"🔴 {x}" if x == "HIGH" else (f"🟡 {x}" if x == "MEDIUM" else f"🟢 {x}"))
            st.subheader("Drug-Drug Interactions Found")
            st.dataframe(idf, use_container_width=True, hide_index=True)
            risk_counts = pd.DataFrame(info["interactions"], columns=["Drug 1", "Drug 2", "Risk", "Description", "Source"])["Risk"].value_counts().reset_index()
            risk_counts.columns = ["Risk", "Count"]
            fig = px.pie(risk_counts, values="Count", names="Risk", title="Interaction Risk Distribution",
                         color="Risk", color_discrete_map={"HIGH": "red", "MEDIUM": "orange", "LOW": "yellow"})
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font_color="white")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.success("No known interactions found between these medicines.")
        if info["warnings"]:
            wdf = pd.DataFrame(info["warnings"], columns=["Title", "Risk", "Description"])
            st.subheader("Additional Warnings")
            st.dataframe(wdf, use_container_width=True, hide_index=True)

# ===================== PERSONALIZED RECOMMENDATION =====================
elif menu == "🤖 Personalized Recommendation":
    st.markdown("<div class='main-card'><h2 style='color:white;'>🤖 Personalized Recommendation Engine</h2></div>", unsafe_allow_html=True)
    with st.expander("👤 Patient Profile", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            st.session_state.patient_age = st.number_input("Age", 1, 120, st.session_state.patient_age)
            st.session_state.patient_disease = st.text_input("Existing disease (or leave blank)", value=st.session_state.patient_disease)
        with col2:
            st.session_state.patient_allergy = st.text_input("Allergy (or leave blank)", value=st.session_state.patient_allergy)
            st.session_state.patient_medication = st.text_input("Current medicine (or leave blank)", value=st.session_state.patient_medication)
    med_input = st.text_input("Enter a medicine name to get personalized recommendations:")
    if st.button("Get Personalized Recommendations", type="primary") and med_input:
        match = m10_find(med_input)
        if match.empty:
            st.error(f"Medicine '{med_input}' not found in dataset.")
            st.session_state.personalized_results = None
        else:
            condition = m10_condition(med_input)
            alts = m10_alternatives(condition, med_input)
            if alts.empty:
                st.warning(f"No alternative medicines found for condition '{condition}'.")
                st.session_state.personalized_results = None
            else:
                rows = []
                for _, row in alts.iterrows():
                    name = row["drugName"]
                    conf = confidence_score(name, st.session_state.patient_disease,
                                            st.session_state.patient_allergy,
                                            st.session_state.patient_medication)
                    flags = []
                    if allergy_warning(name, st.session_state.patient_allergy):
                        flags.append("ALLERGY")
                    if condition_warning(name, st.session_state.patient_disease):
                        flags.append("CAUTION")
                    if same_class_as_current(name, st.session_state.patient_medication):
                        flags.append("SAME CLASS")
                    rows.append({
                        "Medicine": name,
                        "Rating": row["rating"],
                        "Reviews": row["reviews"],
                        "Confidence": f"{conf}%",
                        "Flags": ", ".join(flags) if flags else "None"
                    })
                st.session_state.personalized_results = {
                    "drug": med_input, "condition": condition, "recommendations": rows
                }
    if st.session_state.personalized_results:
        info = st.session_state.personalized_results
        st.info(f"**Medicine:** {info['drug']}  |  **Condition:** {info['condition']}")
        rdf = pd.DataFrame(info["recommendations"])
        st.dataframe(rdf, use_container_width=True, hide_index=True)
        rdf_p = rdf.copy()
        rdf_p["Confidence"] = rdf_p["Confidence"].str.replace("%", "").astype(int)
        fig = px.bar(rdf_p, x="Medicine", y="Confidence",
                     title=f"Personalized Recommendation Confidence for '{info['drug']}'",
                     color="Confidence", color_continuous_scale="viridis",
                     text="Confidence")
        fig.update_traces(texttemplate="%{text}%", textposition="outside")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="white")
        st.plotly_chart(fig, use_container_width=True)

# ===================== ANALYTICS =====================
elif menu == "📊 Analytics":
    st.markdown("<div class='main-card'><h2 style='color:white;'>📊 Analytics Dashboard</h2></div>", unsafe_allow_html=True)
    tab1, tab2, tab3, tab4 = st.tabs(["Drug Stats", "Rating Analysis", "Condition Analysis", "Popular Drugs"])
    with tab1:
        drug_counts = df["drugName"].value_counts().reset_index()
        drug_counts.columns = ["Drug", "Reviews"]
        top20 = drug_counts.head(20)
        fig = px.bar(top20, x="Reviews", y="Drug", orientation="h",
                     title="Top 20 Most Reviewed Drugs", color="Reviews",
                     color_continuous_scale="blues")
        fig.update_layout(height=600, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="white")
        st.plotly_chart(fig, use_container_width=True)
    with tab2:
        col1, col2 = st.columns(2)
        with col1:
            avg_rating_by_drug = df.groupby("drugName")["rating"].mean().reset_index()
            avg_rating_by_drug.columns = ["Drug", "Avg Rating"]
            top_rated = avg_rating_by_drug.sort_values("Avg Rating", ascending=False).head(15)
            fig = px.bar(top_rated, x="Avg Rating", y="Drug", orientation="h",
                         title="Top 15 Highest Rated Drugs", color="Avg Rating",
                         color_continuous_scale="greens")
            fig.update_layout(height=500, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font_color="white")
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            fig2 = px.histogram(df, x="rating", nbins=10, title="Rating Distribution",
                                color_discrete_sequence=["#4FC3F7"])
            fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                               font_color="white")
            st.plotly_chart(fig2, use_container_width=True)
    with tab3:
        cond_counts = df["condition"].value_counts().reset_index()
        cond_counts.columns = ["Condition", "Count"]
        top_cond = cond_counts.head(15)
        fig = px.bar(top_cond, x="Count", y="Condition", orientation="h",
                     title="Top 15 Conditions", color="Count",
                     color_continuous_scale="purples")
        fig.update_layout(height=500, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="white")
        st.plotly_chart(fig, use_container_width=True)
    with tab4:
        popular = df.groupby("drugName").agg(
            Reviews=("rating", "count"),
            Avg_Rating=("rating", "mean")
        ).reset_index().sort_values("Reviews", ascending=False).head(20)
        fig = px.scatter(popular, x="Reviews", y="Avg_Rating", size="Reviews",
                         color="Avg_Rating", hover_name="drugName",
                         title="Popular Drugs: Reviews vs Rating",
                         color_continuous_scale="turbo")
        fig.update_layout(height=500, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="white")
        st.plotly_chart(fig, use_container_width=True)

# ===================== REPORTS =====================
elif menu == "📄 Reports":
    st.markdown("<div class='main-card'><h2 style='color:white;'>📄 Generate Reports</h2></div>", unsafe_allow_html=True)
    report_type = st.selectbox("Report Type", ["Dataset Summary", "Drug List", "Condition Summary", "Rating Report"])
    if st.button("Generate Report", type="primary"):
        buf = StringIO()
        if report_type == "Dataset Summary":
            buf.write("=== DATASET SUMMARY ===\n\n")
            buf.write(f"Total rows: {len(df)}\n")
            buf.write(f"Unique drugs: {df['drugName'].nunique()}\n")
            buf.write(f"Unique conditions: {df['condition'].nunique()}\n")
            buf.write(f"Average rating: {df['rating'].mean():.2f}\n")
            buf.write(f"Date range: {df['date'].min()} to {df['date'].max()}\n")
        elif report_type == "Drug List":
            drugs = df["drugName"].unique()
            buf.write(f"=== COMPLETE DRUG LIST ({len(drugs)} drugs) ===\n\n")
            for i, d in enumerate(sorted(drugs), 1):
                buf.write(f"{i}. {d}\n")
        elif report_type == "Condition Summary":
            conds = df.groupby("condition").agg(
                Drugs=("drugName", "nunique"),
                Reviews=("rating", "count"),
                Avg_Rating=("rating", "mean")
            ).reset_index().sort_values("Reviews", ascending=False)
            buf.write("=== CONDITION SUMMARY ===\n\n")
            buf.write(conds.to_string(index=False))
        elif report_type == "Rating Report":
            stats = df.groupby("drugName").agg(
                Avg_Rating=("rating", "mean"),
                Min_Rating=("rating", "min"),
                Max_Rating=("rating", "max"),
                Reviews=("rating", "count")
            ).reset_index().sort_values("Avg_Rating", ascending=False)
            buf.write("=== RATING REPORT ===\n\n")
            buf.write(stats.to_string(index=False))
        st.download_button("⬇ Download Report", buf.getvalue(), file_name=f"{report_type.lower().replace(' ', '_')}.txt")

# ===================== PATIENT PROFILE =====================
elif menu == "👤 Patient Profile":
    st.markdown("<div class='main-card'><h2 style='color:white;'>👤 Patient Profile</h2></div>", unsafe_allow_html=True)
    with st.form("profile_form"):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Patient Name")
            age = st.number_input("Age", 1, 120, 30)
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        with col2:
            weight = st.number_input("Weight (kg)", 20, 300, 70)
            blood_group = st.selectbox("Blood Group", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"])
            allergies = st.text_area("Known Allergies (comma-separated)")
        conditions = st.text_area("Existing Medical Conditions")
        medications = st.text_area("Current Medications")
        submitted = st.form_submit_button("Save Profile", type="primary")
        if submitted:
            st.session_state.patient_name = name
            st.session_state.patient_age = age
            st.session_state.patient_disease = conditions
            st.session_state.patient_allergy = allergies
            st.success("Patient profile saved! Use Personalized Recommendation for tailored suggestions.")
    if st.session_state.get("patient_name"):
        st.markdown("---")
        st.subheader("Saved Profile")
        st.json({
            "Name": st.session_state.patient_name,
            "Age": st.session_state.patient_age,
            "Conditions": st.session_state.patient_disease or "None",
            "Allergies": st.session_state.patient_allergy or "None"
        })

# ===================== ABOUT =====================
elif menu == "ℹ️ About":
    st.markdown("<div class='main-card'><h2 style='color:white;'>ℹ️ About the System</h2></div>", unsafe_allow_html=True)
    st.markdown("""
    <div style='color:white;'>
    <h3>AI Drug Recommendation & Interaction Prediction System</h3>
    <p><strong>Version:</strong> 1.0.0</p>
    <p><strong>Technologies:</strong> Python, Streamlit, Scikit-learn, Pandas, Plotly</p>
    <h4>Features</h4>
    <ul>
      <li>🔍 <strong>Drug Search</strong> – TF-IDF & Cosine Similarity based medicine search</li>
      <li>💊 <strong>Drug Recommendation</strong> – Condition-based alternative recommendations</li>
      <li>🔄 <strong>Alternative Medicines</strong> – Find substitutes with same therapeutic use</li>
      <li>⚠️ <strong>Side-Effect Prediction</strong> – NLP-based side-effect detection from reviews</li>
      <li>🧬 <strong>Drug Interaction Checker</strong> – Knowledge base of 100+ known interactions</li>
      <li>🤖 <strong>Personalized Recommendations</strong> – Patient-aware suggestions with confidence scoring</li>
    </ul>
    <h4>Modules Completed</h4>
    <p>✅ Modules 1–11 implemented and integrated.</p>
    </div>
    """, unsafe_allow_html=True)
