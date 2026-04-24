import streamlit as st

st.set_page_config(
    page_title="RailBooker — Railway Reservation",
    page_icon="🚆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Global CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --text-primary: #f8fafc;
    --text-secondary: #cbd5e1;
    --text-muted: #94a3b8;
    --accent: #6366f1;
    --accent-2: #8b5cf6;
    --surface: rgba(255, 255, 255, 0.06);
    --surface-border: rgba(255, 255, 255, 0.12);
}

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

.stApp {
    background:
        radial-gradient(circle at 12% 10%, rgba(14, 165, 233, 0.22), transparent 28%),
        radial-gradient(circle at 88% 8%, rgba(99, 102, 241, 0.18), transparent 25%),
        linear-gradient(140deg, #0b1120 0%, #17153a 52%, #0b1120 100%);
    color: var(--text-primary);
}

[data-testid="stSidebarNav"] { display: none; }
section[data-testid="stSidebar"] > div:first-child { padding-top: 0 !important; }

section[data-testid="stSidebar"] {
    background:
        radial-gradient(circle at 90% 6%, rgba(99, 102, 241, 0.26), transparent 30%),
        linear-gradient(180deg, rgba(15, 23, 42, 0.98), rgba(8, 47, 73, 0.95));
    border-right: 1px solid rgba(255,255,255,0.07) !important;
    backdrop-filter: blur(20px);
}
section[data-testid="stSidebar"] .block-container {
    padding: 0 !important;
    max-width: 100% !important;
}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding-top: 0 !important;
}

section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
    padding: 0 !important;
}

@media (max-width: 768px) {
    .block-container { padding: 1.2rem !important; }
    section[data-testid="stSidebar"] {
        width: 100% !important;
        min-width: 0 !important;
    }
}

.block-container { padding: 2rem 2.5rem !important; max-width: 1100px; }

.top-hero {
    background: linear-gradient(120deg, rgba(99, 102, 241, 0.22), rgba(14, 116, 144, 0.22));
    border: 1px solid var(--surface-border);
    border-radius: 18px;
    padding: 1rem 1.2rem;
    margin-bottom: 1rem;
    box-shadow: 0 16px 34px rgba(2, 6, 23, 0.35);
}

.top-hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 22px;
    font-weight: 700;
    margin: 0;
    color: var(--text-primary);
}

.top-hero-subtitle {
    margin: 4px 0 0 0;
    color: var(--text-secondary);
    font-size: 13px;
}

.stButton > button {
    background: linear-gradient(135deg, var(--accent), var(--accent-2)) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    padding: 0.55rem 1.4rem !important;
    transition: all 0.2s !important;
    box-shadow: 0 6px 16px rgba(99,102,241,0.32) !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 20px rgba(99,102,241,0.45) !important;
}

.stTextInput > div > div > input,
.stSelectbox > div > div,
.stDateInput > div > div > input,
.stNumberInput > div > div > input {
    background: var(--surface) !important;
    border: 1px solid var(--surface-border) !important;
    border-radius: 10px !important;
    color: var(--text-primary) !important;
    font-family: 'DM Sans', sans-serif !important;
}

.stAlert {
    border-radius: 12px !important;
}

hr { border-color: rgba(255,255,255,0.08) !important; }

section[data-testid="stSidebar"] [data-baseweb="radio"] {
    gap: 8px;
}

section[data-testid="stSidebar"] [data-baseweb="radio"] > div {
    padding: 10px 12px !important;
    border-radius: 12px !important;
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    margin-bottom: 8px !important;
}

section[data-testid="stSidebar"] [data-baseweb="radio"] label {
    color: var(--text-secondary) !important;
    font-weight: 600 !important;
    cursor: pointer !important;
}

section[data-testid="stSidebar"] [data-baseweb="radio"] input {
    cursor: pointer !important;
}

.sidebar-note {
    margin: 12px 16px 0 16px;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.12);
    background: rgba(255, 255, 255, 0.06);
    padding: 10px 12px;
}

.sidebar-note-title {
    color: #e2e8f0;
    font-size: 12px;
    font-weight: 700;
    margin: 0;
}

.sidebar-note-copy {
    color: #cbd5e1;
    font-size: 12px;
    line-height: 1.45;
    margin: 4px 0 0 0;
}
</style>
""", unsafe_allow_html=True)

# ── Session defaults ─────────────────────────────────────────────────────────
for key, val in {
    "page": "Search Trains",
    "logged_in": False,
    "username": "",
    "selected_train": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:28px 24px 20px;border-bottom:1px solid rgba(255,255,255,0.07)">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px">
            <div style="width:38px;height:38px;background:linear-gradient(135deg,#6366f1,#8b5cf6);
                        border-radius:10px;display:flex;align-items:center;justify-content:center;
                        font-size:18px">🚆</div>
            <span style="font-family:'Space Grotesk',sans-serif;font-size:20px;font-weight:700;
                         color:#f1f5f9;letter-spacing:-0.3px">RailBooker</span>
        </div>
        <p style="font-size:12px;color:#94a3b8;margin:0;padding-left:48px">India's Smart Rail Booking</p>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.logged_in:
        uname = st.session_state.username
        initials = uname[:2].upper() if uname else "U"
        st.markdown(f"""
        <div style="margin:14px 16px 6px;background:rgba(99,102,241,0.14);
                    border:1px solid rgba(99,102,241,0.28);border-radius:12px;
                    padding:10px 14px;display:flex;align-items:center;gap:10px">
            <div style="width:32px;height:32px;border-radius:50%;
                        background:linear-gradient(135deg,#6366f1,#8b5cf6);
                        display:flex;align-items:center;justify-content:center;
                        font-size:12px;font-weight:700;color:white;flex-shrink:0">{initials}</div>
            <div>
                <div style="font-size:13px;font-weight:600;color:#a5b4fc">{uname}</div>
                <div style="font-size:11px;color:#cbd5e1">Logged in</div>
            </div>
            <div style="margin-left:auto;width:7px;height:7px;border-radius:50%;background:#22c55e"></div>
        </div>
        """, unsafe_allow_html=True)

        nav_items = {
            "Search Trains": "🔍  Search Trains",
            "Book Ticket": "🎫  Book Ticket",
            "My Bookings": "📋  My Bookings",
        }

        selected_label = st.radio(
            "Navigate",
            options=list(nav_items.keys()),
            format_func=lambda item: nav_items[item],
            key="sidebar_nav",
            label_visibility="collapsed",
        )
        st.session_state.page = selected_label

        st.markdown(
            """
            <div class="sidebar-note">
                <p class="sidebar-note-title">Travel Tip</p>
                <p class="sidebar-note-copy">Book at least 3 days early for higher seat availability.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("""
        <div style="position:absolute;bottom:0;left:0;right:0;
                    padding:16px 20px;border-top:1px solid rgba(255,255,255,0.07)">
        """, unsafe_allow_html=True)
        if st.button("🚪  Logout", key="logout_btn"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.selected_train = None
            st.session_state.page = "Search Trains"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.markdown(
            """
            <div class="sidebar-note" style="margin-top:16px;">
                <p class="sidebar-note-title">RailBooker Experience</p>
                <p class="sidebar-note-copy">Discover trains, reserve seats, and manage bookings in one elegant workspace.</p>
            </div>
            <div class="sidebar-note">
                <p class="sidebar-note-title">Get Started</p>
                <p class="sidebar-note-copy">Login or register to access live routes and instant booking.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ── Auth gate ────────────────────────────────────────────────────────────────
if not st.session_state.logged_in:
    import pages.auth as auth
    auth.render()
    st.stop()

st.markdown(
    f"""
    <div class="top-hero">
        <p class="top-hero-title">Welcome back, {st.session_state.username}</p>
        <p class="top-hero-subtitle">Plan trips, confirm bookings, and manage travel in one streamlined dashboard.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Route pages ──────────────────────────────────────────────────────────────
if st.session_state.page == "Search Trains":
    import pages.search as search
    search.render()
elif st.session_state.page == "Book Ticket":
    import pages.booking as booking
    booking.render()
elif st.session_state.page == "My Bookings":
    import pages.my_bookings as my_bookings
    my_bookings.render()
    
    
    
