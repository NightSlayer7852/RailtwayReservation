import streamlit as st
from api import login, register

def render():

    # Center the auth card on the page
    st.markdown("""
    <style>
    .auth-wrap { display:flex; justify-content:center; padding-top:60px; }
    </style>
    <div style="max-width:440px;margin:60px auto 0">
    """, unsafe_allow_html=True)

    # Brand header
    st.markdown("""
    <div style="text-align:center;margin-bottom:32px">
        <div style="width:52px;height:52px;background:linear-gradient(135deg,#6366f1,#8b5cf6);
                    border-radius:14px;display:flex;align-items:center;justify-content:center;
                    font-size:24px;margin:0 auto 14px">🚆</div>
        <h1 style="font-family:'Space Grotesk',sans-serif;font-size:26px;font-weight:700;
                   color:#f1f5f9;letter-spacing:-0.4px;margin-bottom:6px">Welcome to RailBooker</h1>
        <p style="color:#cbd5e1;font-size:14px;margin:0">India's smartest rail reservation platform</p>
    </div>
    """, unsafe_allow_html=True)

    # Tab toggle
    tab_login, tab_register = st.tabs(["🔑  Login", "📝  Register"])

    # ── LOGIN ──────────────────────────────────────────────────────────────
    with tab_login:
        st.markdown("""
        <div style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);
                    border-radius:18px;padding:24px;margin-top:8px">
        """, unsafe_allow_html=True)

        st.markdown('<p style="font-size:12px;color:#cbd5e1;font-weight:500;margin-bottom:4px;text-transform:uppercase;letter-spacing:0.05em">Username</p>', unsafe_allow_html=True)
        login_user = st.text_input("Username", placeholder="e.g. rahul_sharma", label_visibility="collapsed", key="login_user")

        st.markdown('<p style="font-size:12px;color:#cbd5e1;font-weight:500;margin-bottom:4px;margin-top:12px;text-transform:uppercase;letter-spacing:0.05em">Password</p>', unsafe_allow_html=True)
        login_pass = st.text_input("Password", type="password", placeholder="Enter your password", label_visibility="collapsed", key="login_pass")

        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        do_login = st.button("Login →", key="do_login", use_container_width=True)

        if do_login:
            if not login_user or not login_pass:
                st.error("Please enter both username and password.")
            else:
                with st.spinner("Authenticating…"):
                    try:
                        resp = login(login_user, login_pass)
                        # Accept {"message": "Login successful"} or {"access_token": ...}
                        if resp.get("message", "").lower() == "login successful" or "access_token" in resp:
                            st.session_state.logged_in = True
                            st.session_state.username = login_user
                            st.success("Login successful! Redirecting…")
                            st.rerun()
                        else:
                            err = resp.get("detail") or resp.get("message") or "Invalid credentials."
                            st.error(f"Login failed: {err}")
                    except Exception as e:
                        st.error(f"Could not reach server: {e}")

        st.markdown("</div>", unsafe_allow_html=True)

    # ── REGISTER ───────────────────────────────────────────────────────────
    with tab_register:
        st.markdown("""
        <div style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);
                    border-radius:18px;padding:24px;margin-top:8px">
        """, unsafe_allow_html=True)

        st.markdown('<p style="font-size:12px;color:#cbd5e1;font-weight:500;margin-bottom:4px;text-transform:uppercase;letter-spacing:0.05em">Username</p>', unsafe_allow_html=True)
        reg_user = st.text_input("Username", placeholder="Choose a username", label_visibility="collapsed", key="reg_user")

        st.markdown('<p style="font-size:12px;color:#cbd5e1;font-weight:500;margin-bottom:4px;margin-top:12px;text-transform:uppercase;letter-spacing:0.05em">Password</p>', unsafe_allow_html=True)
        reg_pass = st.text_input("Password", type="password", placeholder="Choose a strong password", label_visibility="collapsed", key="reg_pass")

        st.markdown('<p style="font-size:12px;color:#cbd5e1;font-weight:500;margin-bottom:4px;margin-top:12px;text-transform:uppercase;letter-spacing:0.05em">Confirm Password</p>', unsafe_allow_html=True)
        reg_pass2 = st.text_input("Confirm Password", type="password", placeholder="Repeat password", label_visibility="collapsed", key="reg_pass2")

        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
        do_register = st.button("Create Account →", key="do_register", use_container_width=True)

        if do_register:
            if not reg_user or not reg_pass or not reg_pass2:
                st.error("Please fill in all fields.")
            elif reg_pass != reg_pass2:
                st.error("Passwords do not match.")
            elif len(reg_pass) < 6:
                st.error("Password must be at least 6 characters.")
            else:
                with st.spinner("Creating account…"):
                    try:
                        resp = register(reg_user, reg_pass)
                        if resp.get("message", "").lower() in ("user registered successfully", "registered", "success") or "id" in resp:
                            st.success("Account created! Please login.")
                        else:
                            err = resp.get("detail") or resp.get("message") or "Registration failed."
                            st.error(f"Error: {err}")
                    except Exception as e:
                        st.error(f"Could not reach server: {e}")

        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("""
    <p style="text-align:center;font-size:12px;color:#94a3b8;margin-top:24px">
        🔒 Secured · 2,000+ trains across India
    </p>
    </div>
    """, unsafe_allow_html=True)