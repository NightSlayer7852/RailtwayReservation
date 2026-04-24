import streamlit as st
from api import book_ticket

MULTIPLIERS = {"Sleeper (SL)": 1.0, "AC 3-Tier (3A)": 1.8, "AC 2-Tier (2A)": 2.5, "AC First Class (1A)": 4.0}


def render():

    st.markdown("""
    <h1 style="font-family:'Space Grotesk',sans-serif;font-size:28px;font-weight:700;
               color:#f1f5f9;margin-bottom:20px">Book Ticket</h1>
    """, unsafe_allow_html=True)

    if st.button("← Back to Search"):
        st.session_state.page = "Search Trains"
        st.rerun()

    t = st.session_state.get("selected_train")

    if not t:
        st.markdown("""
        <div style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);
                    border-radius:20px;padding:60px;text-align:center">
            <div style="font-size:48px;margin-bottom:16px">🎫</div>
            <h3 style="color:#94a3b8;font-weight:600;margin-bottom:8px">No train selected</h3>
            <p style="color:#cbd5e1;font-size:14px">Go to Search Trains and click "Book Now"</p>
        </div>
        """, unsafe_allow_html=True)
        return

    # Train summary
    st.markdown(f"""
    <div style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);
                border-radius:16px;padding:20px;margin-bottom:20px">
        <p style="font-size:12px;color:#64748b;text-transform:uppercase;letter-spacing:0.05em;
                  font-weight:500;margin-bottom:12px">Selected Train</p>
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:14px">
            <span style="font-family:'Space Grotesk',sans-serif;font-size:17px;font-weight:700;color:#f1f5f9">{t['name']}</span>
            <span style="font-size:11px;padding:3px 10px;border-radius:20px;background:#f5f3ff;color:#8b5cf6;font-weight:600">{t.get('type','—')}</span>
            <span style="font-size:12px;color:#94a3b8">{t['id']}</span>
        </div>
        <div style="display:flex;gap:32px;align-items:center">
            <div>
                <div style="font-family:'Space Grotesk',sans-serif;font-size:22px;font-weight:700;color:#f1f5f9">{t.get('dep','—')}</div>
                <div style="font-size:13px;color:#64748b">{t['from']}</div>
            </div>
            <div style="flex:1;text-align:center">
                <div style="font-size:12px;color:#94a3b8;margin-bottom:4px">⏱ {t.get('duration','—')}</div>
                <div style="height:2px;background:linear-gradient(90deg,#6366f1,#8b5cf6);border-radius:2px"></div>
            </div>
            <div style="text-align:right">
                <div style="font-family:'Space Grotesk',sans-serif;font-size:22px;font-weight:700;color:#f1f5f9">{t.get('arr','—')}</div>
                <div style="font-size:13px;color:#64748b">{t['to']}</div>
            </div>
        </div>
        <div style="display:flex;gap:16px;margin-top:14px;padding-top:14px;
                border-top:1px solid rgba(255,255,255,0.06);font-size:13px;color:#cbd5e1">
            <span>📅 {t.get('date','—')}</span>
            <span>👤 {t.get('passengers',1)} Passenger{'s' if t.get('passengers',1)>1 else ''}</span>
            <span>🚃 {t.get('travel_class','—')}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_form, col_fare = st.columns([3, 2])

    with col_form:
        st.markdown("""
        <div style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);
                    border-radius:16px;padding:20px">
        <p style="font-size:12px;color:#64748b;text-transform:uppercase;letter-spacing:0.05em;
                  font-weight:500;margin-bottom:16px">Passenger Details</p>
        """, unsafe_allow_html=True)

        r1, r2 = st.columns(2)
        with r1:
            st.markdown('<p style="font-size:12px;color:#cbd5e1;margin-bottom:4px">Full Name</p>', unsafe_allow_html=True)
            name = st.text_input("Name", placeholder="Rahul Sharma", label_visibility="collapsed", key="p_name")
        with r2:
            st.markdown('<p style="font-size:12px;color:#cbd5e1;margin-bottom:4px">Age</p>', unsafe_allow_html=True)
            age = st.number_input("Age", min_value=1, max_value=120, value=28, label_visibility="collapsed", key="p_age")

        r3, r4 = st.columns(2)
        with r3:
            st.markdown('<p style="font-size:12px;color:#cbd5e1;margin-bottom:4px">Gender</p>', unsafe_allow_html=True)
            gender = st.selectbox("Gender", ["Male","Female","Other"], label_visibility="collapsed", key="p_gender")
        with r4:
            st.markdown('<p style="font-size:12px;color:#cbd5e1;margin-bottom:4px">Email</p>', unsafe_allow_html=True)
            email = st.text_input("Email", placeholder="rahul@example.com", label_visibility="collapsed", key="p_email")

        st.markdown('<p style="font-size:12px;color:#cbd5e1;margin-bottom:4px">Phone</p>', unsafe_allow_html=True)
        phone = st.text_input("Phone", placeholder="+91 98765 43210", label_visibility="collapsed", key="p_phone")
        st.markdown('</div>', unsafe_allow_html=True)

    with col_fare:
        price  = float(t.get("price", 0))
        mult   = MULTIPLIERS.get(t.get("travel_class","Sleeper (SL)"), 1.0)
        pax    = t.get("passengers", 1)
        sub    = int(price * mult * pax)
        upg    = int((mult - 1) * price * pax)
        tax    = int(sub * 0.05)
        total  = sub + tax

        st.markdown(f"""
        <div style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);
                    border-radius:16px;padding:20px">
            <p style="font-size:12px;color:#64748b;text-transform:uppercase;letter-spacing:0.05em;
                      font-weight:500;margin-bottom:16px">Fare Summary</p>
            <div style="display:flex;justify-content:space-between;font-size:14px;color:#cbd5e1;margin-bottom:10px">
                <span>Base fare × {pax}</span><span style="color:#94a3b8">₹{int(price*pax):,}</span>
            </div>
            <div style="display:flex;justify-content:space-between;font-size:14px;color:#cbd5e1;margin-bottom:10px">
                <span>Class upgrade</span><span style="color:#94a3b8">₹{upg:,}</span>
            </div>
            <div style="display:flex;justify-content:space-between;font-size:14px;color:#cbd5e1;margin-bottom:14px">
                <span>GST (5%)</span><span style="color:#94a3b8">₹{tax:,}</span>
            </div>
            <div style="border-top:1px solid rgba(255,255,255,0.08);padding-top:14px;
                        display:flex;justify-content:space-between;align-items:baseline">
                <span style="font-size:15px;font-weight:600;color:#f1f5f9">Total</span>
                <span style="font-family:'Space Grotesk',sans-serif;font-size:26px;font-weight:700;
                             background:linear-gradient(135deg,#a5b4fc,#c084fc);
                             -webkit-background-clip:text;-webkit-text-fill-color:transparent">
                    {'₹' + f'{total:,}' if price > 0 else 'Server price'}
                </span>
            </div>
            <p style="font-size:12px;color:#94a3b8;text-align:center;margin-top:12px">
                🔒 Secured via your FastAPI backend
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    if st.button("✅  Confirm & Pay →", key="confirm_pay"):
        if not name or not email or not phone:
            st.error("Please fill in Name, Email, and Phone.")
            return

        username = st.session_state.get("username", "")
        train_id = t.get("id") or t.get("train_id", "")

        with st.spinner("Confirming booking with server…"):
            try:
                resp = book_ticket(username, train_id)
                # Accept various success shapes
                pnr = (resp.get("pnr") or resp.get("booking_id") or
                       resp.get("id") or resp.get("ticket_id") or "N/A")
                success = (resp.get("message","").lower() in ("booking confirmed","success","booked") or
                           pnr != "N/A" or "booking" in resp)

                if success:
                    st.session_state.selected_train = None
                    st.markdown(f"""
                    <div style="background:rgba(5,150,105,0.12);border:1px solid rgba(5,150,105,0.35);
                                border-radius:16px;padding:28px;text-align:center;margin-top:20px">
                        <div style="width:60px;height:60px;background:linear-gradient(135deg,#22c55e,#16a34a);
                                    border-radius:50%;display:flex;align-items:center;justify-content:center;
                                    font-size:26px;margin:0 auto 14px">✓</div>
                        <h3 style="font-family:'Space Grotesk',sans-serif;color:#f1f5f9;font-size:20px;
                                   font-weight:700;margin-bottom:6px">Booking Confirmed!</h3>
                        <p style="color:#cbd5e1;font-size:14px;margin-bottom:16px">Your e-ticket has been issued by the server</p>
                        <div style="background:rgba(99,102,241,0.12);border:1px solid rgba(99,102,241,0.25);
                                    border-radius:10px;padding:12px 20px;display:inline-block">
                            <div style="font-size:11px;color:#64748b;margin-bottom:4px">PNR / BOOKING ID</div>
                            <div style="font-family:monospace;font-size:22px;font-weight:700;
                                         color:#a5b4fc;letter-spacing:0.1em">{pnr}</div>
                        </div>
                        <p style="color:#94a3b8;font-size:13px;margin-top:14px">
                            {t['name']} · {t['from']} → {t['to']} · {t.get('date','—')}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

                    if st.button("View My Bookings →", key="goto_bookings"):
                        st.session_state.page = "My Bookings"
                        st.rerun()
                else:
                    err = resp.get("detail") or resp.get("message") or str(resp)
                    st.error(f"Booking failed: {err}")

            except Exception as e:
                st.error(f"Could not reach server: {e}")
                st.info("Make sure your FastAPI backend is running at `http://127.0.0.1:8000`", icon="ℹ️")