import streamlit as st
import requests
import re

# Must be the first Streamlit command
st.set_page_config(
    page_title="AI Nutrition Pro",
    page_icon="🍏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configuration
API_BASE_URL = "http://127.0.0.1:8000"

# -----------------------------------------
# INITIALIZE SESSION STATE
# -----------------------------------------
if "daily_log" not in st.session_state:
    st.session_state.daily_log = []
if "target_protein" not in st.session_state:
    st.session_state.target_protein = 120
if "target_carbs" not in st.session_state:
    st.session_state.target_carbs = 200
if "target_fat" not in st.session_state:
    st.session_state.target_fat = 60
if "diet_goal" not in st.session_state:
    st.session_state.diet_goal = "Maintain Health"
if "diet_pref" not in st.session_state:
    st.session_state.diet_pref = "None"
if "global_chat_history" not in st.session_state:
    st.session_state.global_chat_history = []
if "agent_chat_history" not in st.session_state:
    st.session_state.agent_chat_history = []
if "agent_notes" not in st.session_state:
    st.session_state.agent_notes = []
if "food_chat_history" not in st.session_state:
    st.session_state.food_chat_history = []
if "habit_tracker" not in st.session_state:
    st.session_state.habit_tracker = {
        "water": False,
        "sleep": False,
        "activity": False,
        "mindful_eating": False,
        "meal_prep": False,
    }

# -----------------------------------------
# CUSTOM CSS (Professional Interactive Theme)
# -----------------------------------------
st.markdown("""
<style>
    :root {
        --bg: #f5f7fb;
        --surface: #ffffff;
        --surface-soft: #f8fafc;
        --border: #dbe3ef;
        --text: #172033;
        --muted: #607085;
        --primary: #0f9f7a;
        --primary-dark: #08775d;
        --blue: #2563eb;
        --amber: #d97706;
        --danger: #dc2626;
        --shadow: 0 14px 35px rgba(15, 23, 42, 0.08);
        --shadow-soft: 0 8px 22px rgba(15, 23, 42, 0.06);
    }

    .stApp {
        background: linear-gradient(180deg, #f8fbff 0%, var(--bg) 42%, #f6f8fb 100%);
        color: var(--text);
    }

    .block-container {
        padding-top: 6.25rem !important;
        padding-bottom: 2rem !important;
        max-width: 1240px;
    }

    h1, h2, h3, h4 {
        color: var(--text) !important;
        letter-spacing: 0;
    }

    p, li, label, .stMarkdown {
        color: var(--text);
    }

    .custom-header {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        background: rgba(255, 255, 255, 0.94);
        backdrop-filter: blur(14px);
        color: var(--text);
        z-index: 999;
        padding: 0.95rem 2rem;
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08);
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1.5rem;
        border-bottom: 1px solid rgba(219, 227, 239, 0.85);
        min-height: 4.65rem;
    }

    .header-brand {
        display: flex;
        align-items: center;
        gap: 0.85rem;
        min-width: 260px;
        flex: 1 1 auto;
    }

    .brand-mark {
        width: 2.55rem;
        height: 2.55rem;
        border-radius: 0.8rem;
        background: linear-gradient(135deg, var(--primary), var(--blue));
        color: #ffffff;
        display: grid;
        place-items: center;
        font-size: 1.25rem;
        box-shadow: 0 10px 22px rgba(15, 159, 122, 0.22);
    }

    .brand-copy {
        display: flex;
        flex-direction: column;
        gap: 0.05rem;
    }

    .brand-name {
        color: var(--text);
        font-size: 1.08rem;
        font-weight: 900;
        line-height: 1.1;
    }

    .brand-tagline {
        color: var(--muted);
        font-size: 0.78rem;
        font-weight: 700;
        line-height: 1.2;
    }

    .header-actions {
        display: grid;
        grid-template-columns: repeat(3, max-content);
        align-items: center;
        justify-content: flex-end;
        gap: 0.6rem;
        flex: 0 1 auto;
        max-width: 100%;
    }

    .header-badge {
        font-size: 0.9rem;
        font-weight: 700;
        color: var(--muted);
        background: var(--surface-soft);
        border: 1px solid var(--border);
        border-radius: 999px;
        padding: 0.45rem 0.8rem;
        white-space: nowrap;
        text-align: center;
    }

    .header-badge.primary {
        color: var(--primary-dark);
        background: #ecfdf5;
        border-color: #a7f3d0;
    }

    .custom-footer {
        width: 100%;
        min-height: 3cm;
        background: linear-gradient(180deg, rgba(255, 255, 255, 0.98), #f8fbff);
        color: var(--muted);
        padding: 0.75rem 1.4rem;
        font-size: 0.82rem;
        border-top: 1px solid var(--border);
        box-shadow: 0 -10px 26px rgba(15, 23, 42, 0.06);
        display: flex;
        align-items: center;
        margin-top: 2rem;
    }

    .footer-inner {
        max-width: 1240px;
        width: 100%;
        margin: 0 auto;
        display: grid;
        grid-template-columns: 1.2fr 1fr 1.2fr;
        align-items: center;
        gap: 1.25rem;
    }

    .footer-left,
    .footer-center,
    .footer-right {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        flex-wrap: wrap;
    }

    .footer-center {
        justify-content: center;
        text-align: center;
        color: var(--muted);
        font-weight: 700;
    }

    .footer-right {
        justify-content: flex-end;
    }

    .footer-brand {
        color: var(--text);
        font-weight: 850;
    }

    .footer-dot {
        width: 0.38rem;
        height: 0.38rem;
        border-radius: 999px;
        background: var(--primary);
        display: inline-block;
    }

    .footer-status {
        color: var(--primary-dark);
        font-weight: 800;
        background: #ecfdf5;
        border: 1px solid #a7f3d0;
        border-radius: 999px;
        padding: 0.22rem 0.55rem;
    }

    header[data-testid="stHeader"] {visibility: hidden;}
    footer[data-testid="stFooter"] {visibility: hidden;}
    #MainMenu {visibility: hidden;}

    section[data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid var(--border);
        box-shadow: 12px 0 30px rgba(15, 23, 42, 0.04);
    }

    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    section[data-testid="stSidebar"] label {
        color: var(--text);
    }

    section[data-testid="stSidebar"] [role="radiogroup"] label {
        border: 1px solid transparent;
        border-radius: 0.7rem;
        padding: 0.55rem 0.6rem;
        margin-bottom: 0.2rem;
        transition: all 0.16s ease;
    }

    section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: #f0fdf4;
        border-color: #bbf7d0;
        transform: translateX(2px);
    }

    .page-intro {
        background: linear-gradient(135deg, #ffffff 0%, #f8fbff 100%);
        border: 1px solid var(--border);
        border-left: 5px solid var(--primary);
        border-radius: 0.75rem;
        box-shadow: var(--shadow-soft);
        padding: 1.25rem 1.35rem;
        margin-bottom: 1.2rem;
    }

    .page-intro h1 {
        font-size: 2rem;
        line-height: 1.15;
        margin: 0 0 0.35rem 0;
    }

    .page-intro p {
        color: var(--muted);
        font-size: 1rem;
        margin: 0;
        max-width: 860px;
    }

    .status-strip {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 0.85rem;
        margin: 0.25rem 0 1.3rem;
    }

    .status-chip {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 0.7rem;
        box-shadow: var(--shadow-soft);
        padding: 0.85rem 0.95rem;
    }

    .status-chip span {
        display: block;
        color: var(--muted);
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }

    .status-chip strong {
        display: block;
        color: var(--text);
        font-size: 1.15rem;
        margin-top: 0.15rem;
    }

    .section-panel {
        background: rgba(255,255,255,0.90);
        border: 1px solid var(--border);
        border-radius: 0.75rem;
        box-shadow: var(--shadow-soft);
        padding: 1rem 1.05rem 0.8rem;
        margin: 0.8rem 0 1rem;
    }

    .section-title {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        color: var(--text);
        font-weight: 800;
        font-size: 1rem;
        margin-bottom: 0.75rem;
    }

    div[data-testid="metric-container"] {
        background: var(--surface);
        border: 1px solid var(--border);
        padding: 1rem;
        border-radius: 0.75rem;
        box-shadow: var(--shadow-soft);
        border-top: 4px solid var(--primary);
        color: var(--text);
        transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
    }

    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow);
        border-color: rgba(15, 159, 122, 0.35);
    }

    div.stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: transparent;
        border-bottom: 1px solid var(--border);
    }

    div.stTabs [data-baseweb="tab"] {
        height: 46px;
        background-color: #eef3f8;
        border-radius: 0.65rem 0.65rem 0 0;
        padding: 0 20px;
        font-weight: 750;
        color: #334155;
        border: 1px solid var(--border);
        border-bottom: none;
        transition: all 0.16s ease;
    }

    div.stTabs [data-baseweb="tab"]:hover {
        background: #e0f2fe;
        color: #075985;
    }

    div.stTabs [aria-selected="true"] {
        background-color: var(--primary) !important;
        color: #ffffff !important;
        border-color: var(--primary) !important;
    }

    .stButton > button {
        border-radius: 0.65rem !important;
        border: 1px solid var(--border) !important;
        font-weight: 800 !important;
        min-height: 2.65rem;
        transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
    }

    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: var(--shadow-soft);
        border-color: rgba(15, 159, 122, 0.45) !important;
    }

    .stButton > button[kind="primary"] {
        background: var(--primary) !important;
        border-color: var(--primary) !important;
        color: #ffffff !important;
    }

    .stButton > button[kind="primary"]:hover {
        background: var(--primary-dark) !important;
    }

    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stTextArea textarea {
        background-color: #ffffff !important;
        color: #111827 !important;
        border: 1px solid var(--border) !important;
        border-radius: 0.65rem !important;
        font-weight: 500 !important;
        min-height: 2.6rem;
    }

    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stTextArea textarea:focus {
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 3px rgba(15, 159, 122, 0.14) !important;
    }

    .stTextInput > div > div > input::placeholder {
        color: #9ca3af !important;
    }

    .stSelectbox > div > div > div {
        background-color: #ffffff !important;
        color: #111827 !important;
        border: 1px solid var(--border) !important;
        border-radius: 0.65rem !important;
        min-height: 2.6rem;
    }

    .stAlert {
        border-radius: 0.75rem !important;
        border: 1px solid var(--border) !important;
        box-shadow: var(--shadow-soft);
    }

    .streamlit-expanderHeader {
        font-weight: 800;
        color: var(--text);
    }

    [data-testid="stExpander"] {
        border: 1px solid var(--border);
        border-radius: 0.75rem;
        box-shadow: var(--shadow-soft);
        background: #ffffff;
    }

    div[data-testid="stProgress"] > div > div > div {
        background-color: var(--primary);
    }

    @media (max-width: 1100px) {
        .custom-header {
            padding: 0.8rem 1.2rem;
            gap: 0.85rem;
        }

        .header-brand {
            min-width: 220px;
        }

        .brand-tagline {
            font-size: 0.72rem;
        }

        .header-actions {
            gap: 0.4rem;
        }

        .header-badge {
            font-size: 0.8rem;
            padding: 0.42rem 0.62rem;
        }

        .footer-inner {
            grid-template-columns: 1fr 1fr;
        }

        .footer-center {
            display: none;
        }
    }

    @media (max-width: 900px) {
        .custom-header {
            padding: 0.8rem 1rem;
            align-items: center;
            gap: 0.5rem;
        }

        .brand-mark {
            width: 2.25rem;
            height: 2.25rem;
        }

        .brand-name {
            font-size: 0.98rem;
        }

        .brand-tagline {
            display: none;
        }

        .header-actions {
            grid-template-columns: repeat(3, minmax(0, 1fr));
            width: min(100%, 25rem);
        }

        .header-badge {
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .footer-inner {
            grid-template-columns: 1fr;
            text-align: center;
        }

        .footer-left {
            justify-content: center;
        }

        .footer-right {
            display: none;
        }

        .block-container {
            padding-top: 5.5rem !important;
        }

        .status-strip {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
    }

    @media (max-width: 560px) {
        .custom-header {
            flex-direction: column;
            align-items: stretch;
            padding: 0.7rem 0.75rem;
            min-height: 6.4rem;
        }

        .header-brand {
            min-width: 0;
            width: 100%;
            justify-content: center;
        }

        .header-actions {
            width: 100%;
        }

        .header-badge {
            font-size: 0.72rem;
            padding: 0.42rem 0.28rem;
        }

        .block-container {
            padding-top: 7.6rem !important;
            padding-bottom: 1.5rem !important;
        }

        .custom-footer {
            padding: 0.7rem 0.85rem;
        }

        .status-strip {
            grid-template-columns: 1fr;
        }

        .page-intro h1 {
            font-size: 1.55rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------
# HEADER & FOOTER HTML
# -----------------------------------------
st.markdown("""
<div class="custom-header">
    <div class="header-brand">
        <div class="brand-mark">🍏</div>
        <div class="brand-copy">
            <div class="brand-name">AI Nutrition Pro</div>
            <div class="brand-tagline">Personalized diet intelligence and macro tracking</div>
        </div>
    </div>
    <div class="header-actions">
        <div class="header-badge primary">Dashboard Ready</div>
        
    
</div>
""", unsafe_allow_html=True)

# -----------------------------------------
# SIDEBAR NAVIGATION
# -----------------------------------------
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2964/2964096.png", width=60)
    st.title("Navigation")
    st.caption(f"Goal: **{st.session_state.diet_goal}**")
    st.caption(f"Preference: **{st.session_state.diet_pref}**")
    
    # Use radio buttons to act as navigation links
    page = st.radio(
        "Menu",
        ["🏠 Dashboard", "🔍 Quick Search", "🤖 AI Agent", "⚙️ Profile & Settings"],
        label_visibility="collapsed"
    )
    
    st.divider()
    st.markdown("### 📊 Today's Progress")
    if st.session_state.daily_log:
        total_p = sum(item["protein"] for item in st.session_state.daily_log)
        total_c = sum(item["carbs"] for item in st.session_state.daily_log)
        total_f = sum(item["fat"] for item in st.session_state.daily_log)
        st.caption(f"**Protein:** {total_p}g / {st.session_state.target_protein}g")
        st.progress(min(total_p / st.session_state.target_protein, 1.0) if st.session_state.target_protein > 0 else 0)
        st.caption(f"**Carbs:** {total_c}g / {st.session_state.target_carbs}g")
        st.progress(min(total_c / st.session_state.target_carbs, 1.0) if st.session_state.target_carbs > 0 else 0)
        st.caption(f"**Fat:** {total_f}g / {st.session_state.target_fat}g")
        st.progress(min(total_f / st.session_state.target_fat, 1.0) if st.session_state.target_fat > 0 else 0)
    else:
        st.caption("No food logged today yet.")

# -----------------------------------------
# HELPER FUNCTIONS
# -----------------------------------------
def extract_macro(pattern, text):
    match = re.search(pattern, text, re.IGNORECASE)
    return float(match.group(1)) if match else 0.0


def build_agent_context_payload(extra_context=None):
    payload = {
        "diet_goal": st.session_state.diet_goal,
        "diet_pref": st.session_state.diet_pref,
        "macro_targets": {
            "protein": st.session_state.target_protein,
            "carbs": st.session_state.target_carbs,
            "fat": st.session_state.target_fat,
        },
        "daily_log": [
            {
                "food": item.get("food"),
                "quantity": item.get("quantity"),
                "unit": item.get("unit"),
                "meal_type": item.get("meal_type"),
                "calories": item.get("calories", 0),
                "protein": item.get("protein", 0),
                "carbs": item.get("carbs", 0),
                "fat": item.get("fat", 0),
                "fiber": item.get("fiber", 0),
            }
            for item in st.session_state.daily_log
        ],
        "macro_gaps": get_macro_gaps(),
    }
    if extra_context:
        payload["extra_context"] = extra_context
    return payload


def send_food_chat(prompt, food_item=""):
    """Send message to food chat API and update history"""
    st.session_state.food_chat_history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.chat_message("assistant"):
        with st.spinner("🤖 AI is analyzing your food question..."):
            try:
                response = requests.post(
                    f"{API_BASE_URL}/food-chat",
                    json={
                        "message": prompt,
                        "food_item": food_item,
                        "conversation_history": st.session_state.food_chat_history[:-1],
                    },
                    timeout=12,
                )
                if response.status_code == 200:
                    reply = response.json()["reply"]
                    st.markdown(reply)
                    st.session_state.food_chat_history.append({"role": "assistant", "content": reply})
                else:
                    st.error("Failed to get response from AI food chat.")
            except Exception as exc:
                st.error(f"Could not connect to AI backend: {str(exc)}")
    st.rerun()


def render_agent_response(response_text):
    st.markdown(response_text)


def get_macro_gaps():
    totals = {
        "calories": sum(item.get("calories", 0) for item in st.session_state.daily_log),
        "protein": sum(item.get("protein", 0) for item in st.session_state.daily_log),
        "carbs": sum(item.get("carbs", 0) for item in st.session_state.daily_log),
        "fat": sum(item.get("fat", 0) for item in st.session_state.daily_log),
        "fiber": sum(item.get("fiber", 0) for item in st.session_state.daily_log),
    }
    targets = {
        "protein": st.session_state.target_protein,
        "carbs": st.session_state.target_carbs,
        "fat": st.session_state.target_fat,
    }
    return {
        "totals": totals,
        "targets": targets,
        "protein_gap": targets["protein"] - totals["protein"],
        "carbs_gap": targets["carbs"] - totals["carbs"],
        "fat_gap": targets["fat"] - totals["fat"],
    }


def post_agent_request(endpoint, payload, timeout=15):
    response = requests.post(f"{API_BASE_URL}{endpoint}", json=payload, timeout=timeout)
    if response.status_code != 200:
        st.error("AI Agent API error.")
        return None
    return response.json()["reply"]


def render_page_intro(title, subtitle):
    st.markdown(
        f"""
        <div class="page-intro">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_status_strip():
    gaps = get_macro_gaps()
    meal_count = len(st.session_state.daily_log)
    calories = gaps["totals"]["calories"]
    protein_progress = (
        min((gaps["totals"]["protein"] / st.session_state.target_protein) * 100, 100)
        if st.session_state.target_protein
        else 0
    )
    st.markdown(
        f"""
        <div class="status-strip">
            <div class="status-chip"><span>Meals Logged</span><strong>{meal_count}</strong></div>
            <div class="status-chip"><span>Estimated Calories</span><strong>{calories:.0f} kcal</strong></div>
            <div class="status-chip"><span>Protein Progress</span><strong>{protein_progress:.0f}%</strong></div>
            <div class="status-chip"><span>Goal Mode</span><strong>{st.session_state.diet_goal}</strong></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_title(title):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


# -----------------------------------------
# PAGE 1: DASHBOARD (Daily Tracker)
# -----------------------------------------
if page == "🏠 Dashboard":
    render_page_intro(
        "Daily Nutrition Dashboard",
        "Track meals, monitor macro progress, and receive practical AI guidance from your current daily intake.",
    )
    render_status_strip()
    
    # Input Section
    with st.container():
        render_section_title("➕ Log a Meal")
        # Split into columns for a more interactive form layout
        col_food, col_qty, col_unit, col_type, col_btn = st.columns([4, 1.5, 1.5, 2, 2])
        with col_food:
            food_input = st.text_input("Enter foods:", placeholder="e.g., Apple, eggs, avocado toast", label_visibility="collapsed")
        with col_qty:
            quantity_input = st.number_input("Amount", min_value=1.0, value=100.0, step=1.0, label_visibility="collapsed")
        with col_unit:
            unit_input = st.selectbox("Unit", ["g", "ml", "pieces", "numbers", "cups", "slices"], label_visibility="collapsed")
        with col_type:
            meal_type = st.selectbox("Meal Type", ["Breakfast", "Lunch", "Dinner", "Snack"], label_visibility="collapsed")
        with col_btn:
            add_btn = st.button("Log Food", use_container_width=True, type="primary")
            
    if add_btn and food_input.strip():
        foods_to_add = [f.strip() for f in food_input.split(",") if f.strip()]
        
        with st.spinner(f"AI is analyzing {len(foods_to_add)} item(s) at ~{quantity_input} {unit_input} each..."):
            for food_item in foods_to_add:
                try:
                    url = f"{API_BASE_URL}/analyze/{food_item}?quantity={quantity_input}&unit={unit_input}"
                    response = requests.get(url, timeout=5)

                    if response.status_code == 200:
                        data = response.json()
                        nutrition_text = data["nutrition_analysis"]
                        
                        protein = extract_macro(r"Protein:\s*(\d+\.?\d*)\s?g", nutrition_text)
                        fat = extract_macro(r"Fat:\s*(\d+\.?\d*)\s?g", nutrition_text)
                        carbs = extract_macro(r"Carbohydrates:\s*(\d+\.?\d*)\s?g", nutrition_text)
                        fiber = extract_macro(r"Fiber:\s*(\d+\.?\d*)\s?g", nutrition_text)
                        
                        # Rough calorie estimation: (Protein*4) + (Carbs*4) + (Fat*9)
                        calories = int((protein * 4) + (carbs * 4) + (fat * 9))
                        
                        st.session_state.daily_log.append({
                            "food": food_item.title(),
                            "quantity": quantity_input,
                            "unit": unit_input,
                            "meal_type": meal_type,
                            "calories": calories,
                            "protein": protein,
                            "fat": fat,
                            "carbs": carbs,
                            "fiber": fiber,
                            "raw_data": data
                        })
                        st.toast(f"Logged {food_item.title()} ({quantity_input} {unit_input}) for {meal_type}!", icon="✅")
                    else:
                        st.error(f"❌ API error for {food_item}.")
                except Exception as e:
                    st.error(f"❌ Error adding {food_item}: {str(e)}")

    st.divider()

    # Dashboard Metrics
    if st.session_state.daily_log:
        render_section_title("📈 Macro & Calorie Summary")
        total_cal = sum(item.get("calories", 0) for item in st.session_state.daily_log)
        total_p = sum(item["protein"] for item in st.session_state.daily_log)
        total_c = sum(item["carbs"] for item in st.session_state.daily_log)
        total_f = sum(item["fat"] for item in st.session_state.daily_log)
        
        m0, m1, m2, m3 = st.columns(4)
        m0.metric("🔥 Calories (Est.)", f"{total_cal} kcal")
        
        def get_delta_label(current, target):
            diff = target - current
            return f"{diff:.1f}g left" if diff > 0 else f"{abs(diff):.1f}g over"

        m1.metric("🥩 Protein", f"{total_p:.1f}g", get_delta_label(total_p, st.session_state.target_protein), 
                  delta_color="normal" if total_p <= st.session_state.target_protein else "inverse")
        m2.metric("🍞 Carbs", f"{total_c:.1f}g", get_delta_label(total_c, st.session_state.target_carbs), 
                  delta_color="normal" if total_c <= st.session_state.target_carbs else "inverse")
        m3.metric("🥑 Fat", f"{total_f:.1f}g", get_delta_label(total_f, st.session_state.target_fat), 
                  delta_color="normal" if total_f <= st.session_state.target_fat else "inverse")
        
        # AI-Generated Quick Guidance
        if len(st.session_state.daily_log) >= 1:
            render_section_title("🤖 AI-Powered Quick Guidance")
            
            with st.spinner("🤖 AI is analyzing your food log..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/agent/daily-insights",
                        json=build_agent_context_payload(),
                        timeout=8,
                    )
                    if response.status_code == 200:
                        st.markdown(response.json()["reply"])
                    else:
                        st.error("AI guidance temporarily unavailable.")
                except Exception as exc:
                    st.error(f"Could not connect to AI: {str(exc)}")
        
        # --- NEW INTERACTIVE FEATURE: Macro Distribution Chart ---
        render_section_title("🍩 Macro Distribution")
        chart_data = {"Macronutrients": ["Protein", "Carbs", "Fat"], "Grams": [total_p, total_c, total_f]}
        
        import pandas as pd
        df = pd.DataFrame(chart_data)
        st.bar_chart(df.set_index("Macronutrients"), color="#10b981")
        
        st.divider()
        render_section_title("🍽️ Your Logged Meals by Category")
        
        # Group log by meal type
        grouped_meals = {"Breakfast": [], "Lunch": [], "Dinner": [], "Snack": []}
        for idx, item in enumerate(st.session_state.daily_log):
            item["original_idx"] = idx
            m_type = item.get("meal_type", "Snack")
            grouped_meals[m_type].append(item)
            
        # Display as grouped accordions with interactive delete buttons
        for m_type, items in grouped_meals.items():
            if items:
                st.markdown(f"**{m_type}**")
                for item in items:
                    idx = item["original_idx"]
                    qty_label = f"({item.get('quantity', 100.0)} {item.get('unit', 'g')})"
                    with st.expander(f"▫️ **{item['food']}** {qty_label} —  ~{item.get('calories', 0)} kcal | P: {item['protein']}g | C: {item['carbs']}g | F: {item['fat']}g"):
                        data = item["raw_data"]
                        
                        t_info, t_actions = st.tabs(["📝 Nutrition Details", "⚙️ Actions"])
                        
                        with t_info:
                            st.write(data["nutrition_analysis"])
                            st.info(f"**Fun Fact:** {data.get('fun_fact', '')}")
                                        
                        with t_actions:
                            if st.button("🗑️ Delete this item", key=f"del_{idx}"):
                                st.session_state.daily_log.pop(idx)
                                st.rerun()
                                        
        st.write("")
        if st.button("🗑️ Clear Entire Log", type="secondary"):
            st.session_state.daily_log = []
            st.rerun()
    else:
        st.info("Start logging your meals above to see your dashboard come to life! 🚀")

# -----------------------------------------
# PAGE 4: AI AGENT
# -----------------------------------------
elif page == "🤖 AI Agent":
    render_page_intro(
        "AI Dietitian Agent",
        "Use a goal-aware nutrition coach for chat, macro coaching, meal planning, optimization, habit support, and saved notes.",
    )
    render_status_strip()

    agent_goal = st.selectbox(
        "Primary Goal",
        ["Maintain Health", "Weight Loss", "Muscle Gain", "Energy Boost"],
        index=["Maintain Health", "Weight Loss", "Muscle Gain", "Energy Boost"].index(st.session_state.diet_goal),
        key="agent_goal_select",
    )
    st.session_state.diet_goal = agent_goal

    agent_pref = st.selectbox(
        "Dietary Preference",
        ["None", "Vegan", "Keto", "Paleo", "Low Carb"],
        index=["None", "Vegan", "Keto", "Paleo", "Low Carb"].index(st.session_state.diet_pref),
        key="agent_pref_select",
    )
    st.session_state.diet_pref = agent_pref

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Protein Target", f"{st.session_state.target_protein}g")
    with c2:
        st.metric("Carbs Target", f"{st.session_state.target_carbs}g")
    with c3:
        st.metric("Fat Target", f"{st.session_state.target_fat}g")

    st.divider()

    def send_agent_chat(prompt, food_context="general wellness"):
        st.session_state.agent_chat_history.append({"role": "user", "content": prompt})
        with st.spinner("AI Agent is thinking..."):
            try:
                reply = post_agent_request(
                    "/agent",
                    {
                        **build_agent_context_payload(),
                        "message": prompt,
                        "food_context": food_context,
                        "conversation_history": list(st.session_state.agent_chat_history)[:-1],
                    },
                )
                if reply:
                    st.session_state.agent_chat_history.append({"role": "assistant", "content": reply})
            except Exception as exc:
                st.error(f"Could not connect to AI Agent backend: {str(exc)}")
        st.rerun()

    agent_tabs = st.tabs([
        "💬 AI Chat",
        "📊 Macro Coach",
        "🍱 Meal Plan",
        "🍽️ Meal Optimizer",
        "✅ Habit Coach",
        "📝 Saved Notes",
    ])

    with agent_tabs[0]:
        render_section_title("💬 Chat with your AI Dietitian")
        if not st.session_state.agent_chat_history:
            st.info("Ask anything about your meals, macros, goals, or dietary preferences.")

        quick_actions = {
            "Boost Protein": "Suggest high-protein foods I can add today based on my remaining protein target.",
            "Lower Carbs": "Help me lower carbs for the rest of the day without feeling hungry.",
            "Weight Loss": "Give me a safe weight-loss strategy for today based on my logged meals.",
            "Muscle Gain": "Suggest what I should eat next to support muscle gain.",
        }
        quick_cols = st.columns(len(quick_actions))
        for idx, (label, prompt) in enumerate(quick_actions.items()):
            if quick_cols[idx].button(label, use_container_width=True):
                send_agent_chat(prompt, "quick action")

        st.divider()

        for chat in st.session_state.agent_chat_history[-12:]:
            with st.chat_message(chat["role"]):
                st.markdown(chat["content"])

        food_context = st.text_input("Context", value="general wellness", key="agent_food_context")

        if prompt := st.chat_input("Ask your AI dietitian...", key="agent_chat_input"):
            send_agent_chat(prompt, food_context)

        if st.button("Clear Agent Chat", key="clear_agent_chat"):
            st.session_state.agent_chat_history = []
            st.rerun()

    with agent_tabs[1]:
        render_section_title("📊 Interactive Macro Coach")
        gaps = get_macro_gaps()
        macro_cards = st.columns(3)
        macro_items = [
            ("Protein", gaps["protein_gap"], gaps["targets"]["protein"]),
            ("Carbs", gaps["carbs_gap"], gaps["targets"]["carbs"]),
            ("Fat", gaps["fat_gap"], gaps["targets"]["fat"]),
        ]
        for idx, (name, gap, target) in enumerate(macro_items):
            with macro_cards[idx]:
                direction = "left" if gap >= 0 else "over"
                st.metric(name, f"{abs(gap):.1f}g {direction}")
                progress = min(abs(gap) / target, 1.0) if target else 0
                st.progress(progress)
                st.caption(f"Target: {target}g")

        st.info(f"Today's calories: {gaps['totals']['calories']:.0f} kcal | Fiber: {gaps['totals']['fiber']:.1f}g")

        if st.button("Ask AI to Explain My Macro Gaps", key="ask_macro_gaps", type="primary"):
            with st.spinner("AI Agent is analyzing your macro gaps..."):
                try:
                    reply = post_agent_request(
                        "/agent",
                        {
                            **build_agent_context_payload(),
                            "message": "Explain my current macro gaps and give me 5 practical food actions for the rest of the day.",
                            "food_context": "macro coaching",
                            "conversation_history": [],
                        },
                    )
                    if reply:
                        render_agent_response(reply)
                except Exception as exc:
                    st.error(f"Could not connect to AI Agent backend: {str(exc)}")

    with agent_tabs[2]:
        render_section_title("🍱 AI Meal Plan Generator")
        st.write("Generate a practical meal plan based on your current goal, preference, and already logged meals.")

        c1, c2 = st.columns(2)
        with c1:
            servings = st.number_input("Servings", min_value=1, max_value=10, value=1, step=1)
        with c2:
            meal_count = st.number_input("Meals", min_value=1, max_value=6, value=3, step=1)

        if st.button("Generate Meal Plan", key="agent_generate_meal_plan", type="primary"):
            with st.spinner("AI Agent is building your meal plan..."):
                try:
                    reply = post_agent_request(
                        "/agent/meal-plan",
                        {
                            **build_agent_context_payload(),
                            "servings": servings,
                            "meals": meal_count,
                        },
                    )
                    if reply:
                        render_agent_response(reply)
                except Exception as exc:
                    st.error(f"Could not connect to AI Agent backend: {str(exc)}")

    with agent_tabs[3]:
        render_section_title("🍽️ Interactive Meal Optimizer")
        st.write("Enter foods you want to eat and the AI will optimize portions, substitutions, and balance.")

        optimizer_foods = st.text_input(
            "Foods in your meal",
            placeholder="e.g., rice, dal, paneer, salad, curd",
            key="optimizer_foods",
        )
        optimizer_meal = st.selectbox(
            "Meal Type",
            ["Breakfast", "Lunch", "Dinner", "Snack"],
            key="optimizer_meal_type",
        )
        optimizer_notes = st.text_area("Notes", placeholder="e.g., I want more protein, less oil, vegetarian only", key="optimizer_notes")

        if st.button("Optimize This Meal", key="agent_optimize_meal", type="primary"):
            food_items = [item.strip() for item in optimizer_foods.split(",") if item.strip()]
            if not food_items:
                st.warning("Enter at least one food item.")
            else:
                with st.spinner("AI Agent is optimizing your meal..."):
                    try:
                        reply = post_agent_request(
                            "/agent/meal-optimizer",
                            {
                                **build_agent_context_payload(),
                                "food_items": food_items,
                                "meal_type": optimizer_meal,
                                "notes": optimizer_notes,
                            },
                        )
                        if reply:
                            render_agent_response(reply)
                    except Exception as exc:
                        st.error(f"Could not connect to AI Agent backend: {str(exc)}")

    with agent_tabs[4]:
        render_section_title("✅ Habit Coach")
        st.write("Select habits you completed today. The agent will create a small action plan.")

        habit_labels = {
            "water": "Drank enough water",
            "sleep": "Slept on time / 7+ hours",
            "activity": "Moved or walked today",
            "mindful_eating": "Ate slowly and mindfully",
            "meal_prep": "Prepared or planned meals",
        }
        for key, label in habit_labels.items():
            st.session_state.habit_tracker[key] = st.checkbox(
                label,
                value=st.session_state.habit_tracker.get(key, False),
                key=f"habit_{key}",
            )

        if st.button("Generate Habit Plan", key="agent_habit_plan", type="primary"):
            with st.spinner("AI Agent is creating your habit plan..."):
                try:
                    reply = post_agent_request(
                        "/agent/habit-coach",
                        {
                            **build_agent_context_payload(),
                            "habits": st.session_state.habit_tracker,
                        },
                    )
                    if reply:
                        render_agent_response(reply)
                except Exception as exc:
                    st.error(f"Could not connect to AI Agent backend: {str(exc)}")

    with agent_tabs[5]:
        render_section_title("📝 Saved Notes")
        note_text = st.text_area("Add a personal note", key="agent_note_text")
        if st.button("Save Note", key="save_agent_note"):
            if note_text.strip():
                st.session_state.agent_notes.append(note_text.strip())
                st.success("Note saved.")
                st.rerun()

        if st.session_state.agent_notes:
            for idx, note in enumerate(st.session_state.agent_notes):
                with st.expander(f"Note {idx + 1}"):
                    st.write(note)
                    if st.button("Delete", key=f"delete_agent_note_{idx}"):
                        st.session_state.agent_notes.pop(idx)
                        st.rerun()
        else:
            st.info("No saved notes yet.")

        if st.button("Clear All Notes", key="clear_agent_notes"):
            st.session_state.agent_notes = []
            st.rerun()

# -----------------------------------------
# PAGE 2: QUICK SEARCH & COMPARE
# -----------------------------------------
elif page == "🔍 Quick Search":
    render_page_intro(
        "Quick Food Intelligence",
        "Search nutrition estimates for one food, compare two foods side by side, and turn results into simple macro decisions.",
    )
    render_status_strip()
    
    tab_search, tab_compare = st.tabs(["🔍 Single Search", "⚖️ Compare Foods"])
    
    with tab_search:
        col1, col2 = st.columns([4, 1])
        with col1:
            search_query = st.text_input("Search Food", placeholder="e.g., sweet potato", label_visibility="collapsed")
        with col2:
            search_btn = st.button("Search", use_container_width=True, type="primary")
            
        if search_btn and search_query.strip():
            with st.spinner("Retrieving intelligence..."):
                try:
                    url = f"{API_BASE_URL}/analyze/{search_query}"
                    response = requests.get(url, timeout=5)
                    if response.status_code == 200:
                        data = response.json()
                        st.success(f"Analysis complete for **{search_query.title()}**")
                        
                        c1, c2 = st.columns([2, 1])
                        with c1:
                            render_section_title("Nutrition Profile")
                            st.write(data["nutrition_analysis"])
                            st.info(f"💡 {data.get('fun_fact', '')}")
                        with c2:
                            protein = extract_macro(r"Protein:\s*(\d+\.?\d*)\s?g", data["nutrition_analysis"])
                            fat = extract_macro(r"Fat:\s*(\d+\.?\d*)\s?g", data["nutrition_analysis"])
                            carbs = extract_macro(r"Carbohydrates:\s*(\d+\.?\d*)\s?g", data["nutrition_analysis"])
                            fiber = extract_macro(r"Fiber:\s*(\d+\.?\d*)\s?g", data["nutrition_analysis"])
                            st.bar_chart({"Grams": {"Protein": protein, "Fat": fat, "Carbs": carbs, "Fiber": fiber}})

                    else:
                        st.error("API error.")
                except:
                    st.error("Could not connect to backend.")

    with tab_compare:
        render_section_title("Compare Macronutrients")
        colA, colB, colC = st.columns([3, 3, 1])
        with colA:
            food1 = st.text_input("Food 1", placeholder="e.g., Apple")
        with colB:
            food2 = st.text_input("Food 2", placeholder="e.g., Banana")
        with colC:
            st.write("")
            st.write("")
            compare_btn = st.button("⚖️ Compare", use_container_width=True, type="primary")
            
        if compare_btn and food1.strip() and food2.strip():
            with st.spinner(f"Comparing {food1} vs {food2}..."):
                try:
                    res1 = requests.get(f"{API_BASE_URL}/analyze/{food1}").json()
                    res2 = requests.get(f"{API_BASE_URL}/analyze/{food2}").json()
                    
                    p1 = extract_macro(r"Protein:\s*(\d+\.?\d*)\s?g", res1["nutrition_analysis"])
                    c1 = extract_macro(r"Carbohydrates:\s*(\d+\.?\d*)\s?g", res1["nutrition_analysis"])
                    f1 = extract_macro(r"Fat:\s*(\d+\.?\d*)\s?g", res1["nutrition_analysis"])
                    
                    p2 = extract_macro(r"Protein:\s*(\d+\.?\d*)\s?g", res2["nutrition_analysis"])
                    c2 = extract_macro(r"Carbohydrates:\s*(\d+\.?\d*)\s?g", res2["nutrition_analysis"])
                    f2 = extract_macro(r"Fat:\s*(\d+\.?\d*)\s?g", res2["nutrition_analysis"])
                    
                    import pandas as pd
                    compare_df = pd.DataFrame({
                        "Macronutrient": ["Protein", "Carbs", "Fat"],
                        f"{food1.title()}": [p1, c1, f1],
                        f"{food2.title()}": [p2, c2, f2]
                    }).set_index("Macronutrient")
                    
                    st.markdown(f"### 📊 {food1.title()} vs {food2.title()}")
                    st.bar_chart(compare_df)
                    
                    col_res1, col_res2 = st.columns(2)
                    with col_res1:
                        st.info(f"**{food1.title()}**\nP: {p1}g | C: {c1}g | F: {f1}g")
                    with col_res2:
                        st.success(f"**{food2.title()}**\nP: {p2}g | C: {c2}g | F: {f2}g")
                        
                except Exception as e:
                    st.error("Error during comparison. Ensure backend is running.")

# -----------------------------------------
# PAGE 3: PROFILE & SETTINGS
# -----------------------------------------
elif page == "⚙️ Profile & Settings":
    render_page_intro(
        "Profile & Settings",
        "Tune your macro targets, health goal, and dietary preference so the dashboard and AI coach stay personalized.",
    )
    render_status_strip()
    
    with st.container():
        render_section_title("🎯 Daily Macro Targets")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.session_state.target_protein = st.number_input("Protein Target (g)", min_value=10, max_value=500, value=st.session_state.target_protein)
        with c2:
            st.session_state.target_carbs = st.number_input("Carbs Target (g)", min_value=10, max_value=1000, value=st.session_state.target_carbs)
        with c3:
            st.session_state.target_fat = st.number_input("Fat Target (g)", min_value=10, max_value=300, value=st.session_state.target_fat)
            
    st.divider()
    
    with st.container():
        render_section_title("🤖 AI Preferences")
        c1, c2 = st.columns(2)
        with c1:
            st.session_state.diet_goal = st.selectbox("Primary Goal", ["Maintain Health", "Weight Loss", "Muscle Gain", "Energy Boost"], index=["Maintain Health", "Weight Loss", "Muscle Gain", "Energy Boost"].index(st.session_state.diet_goal))
        with c2:
            st.session_state.diet_pref = st.selectbox("Dietary Preference", ["None", "Vegan", "Keto", "Paleo", "Low Carb"], index=["None", "Vegan", "Keto", "Paleo", "Low Carb"].index(st.session_state.diet_pref))
            
        st.info(f"The AI Dietitian is currently optimizing advice for **{st.session_state.diet_goal}** while adhering to a **{st.session_state.diet_pref}** lifestyle.")
        
    st.success("Settings saved automatically! Your dashboard and AI Chat will now reflect these preferences.")


# -----------------------------------------
# PAGE FOOTER
# -----------------------------------------
st.markdown("""
<div class="custom-footer">
    <div class="footer-inner">
        <div class="footer-left">
            <span class="footer-brand">AI Nutrition Pro</span>
            <span class="footer-dot"></span>
            <span>Smart daily nutrition decisions</span>
        </div>
        <div class="footer-center">
            <span>Track meals, compare foods, and get AI-guided macro coaching.</span>
        </div>
        <div class="footer-right">
            <span>&copy; 2026 AI Nutrition Pro</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)
