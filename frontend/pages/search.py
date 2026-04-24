import streamlit as st
from api import search_trains, check_availability

CITIES = ["Mumbai", "Delhi", "Kolkata", "Chennai", "Bangalore", "Pune", "Goa", "Hyderabad"]
CLASSES = ["Sleeper (SL)", "AC 3-Tier (3A)", "AC 2-Tier (2A)", "AC First Class (1A)"]
MULTIPLIERS = {"Sleeper (SL)": 1.0, "AC 3-Tier (3A)": 1.8, "AC 2-Tier (2A)": 2.5, "AC First Class (1A)": 4.0}
TYPE_COLORS = {"Express": "#1a6ef5", "Premium": "#8b5cf6", "Economy": "#059669"}
TYPE_BG    = {"Express": "#eff6ff", "Premium": "#f5f3ff", "Economy": "#ecfdf5"}


def render():

    st.markdown("""
    <div style="margin-bottom:28px">
        <h1 style="font-family:'Space Grotesk',sans-serif;font-size:30px;font-weight:700;
                   letter-spacing:-0.5px;margin-bottom:6px;color:#f1f5f9">
            Find your <span style="background:linear-gradient(135deg,#a5b4fc,#c084fc);
            -webkit-background-clip:text;-webkit-text-fill-color:transparent">perfect journey</span>
        </h1>
        <p style="color:#cbd5e1;font-size:15px;margin:0">Search live trains and compare options instantly</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);border-radius:20px;padding:24px;margin-bottom:24px">', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown('<p style="font-size:12px;color:#cbd5e1;font-weight:500;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:4px">From</p>', unsafe_allow_html=True)
        from_city = st.selectbox("From", CITIES, key="from_city", label_visibility="collapsed")
    with c2:
        st.markdown('<p style="font-size:12px;color:#cbd5e1;font-weight:500;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:4px">To</p>', unsafe_allow_html=True)
        to_city = st.selectbox("To", CITIES, index=1, key="to_city", label_visibility="collapsed")
    with c3:
        st.markdown('<p style="font-size:12px;color:#cbd5e1;font-weight:500;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:4px">Date</p>', unsafe_allow_html=True)
        travel_date = st.date_input("Date", key="travel_date", label_visibility="collapsed")
    with c4:
        st.markdown('<p style="font-size:12px;color:#cbd5e1;font-weight:500;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:4px">Passengers</p>', unsafe_allow_html=True)
        passengers = st.number_input("Passengers", min_value=1, max_value=6, value=1, key="passengers", label_visibility="collapsed")

    c5, c6 = st.columns([3, 1])
    with c5:
        st.markdown('<p style="font-size:12px;color:#cbd5e1;font-weight:500;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:4px;margin-top:12px">Travel Class</p>', unsafe_allow_html=True)
        travel_class = st.selectbox("Class", CLASSES, index=1, key="travel_class", label_visibility="collapsed")
    with c6:
        st.markdown('<div style="height:28px"></div>', unsafe_allow_html=True)
        search_clicked = st.button("🔍  Search Trains", use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

    filter_type = st.radio("Filter by Service", ["All", "Express", "Premium", "Economy"], horizontal=True, key="filter_type")

    if search_clicked:
        st.session_state.last_search = {
            "from": from_city, "to": to_city,
            "date": str(travel_date), "passengers": passengers,
            "travel_class": travel_class,
        }
        with st.spinner("Fetching trains from server…"):
            try:
                results = search_trains(from_city, to_city)
                if isinstance(results, dict):
                    results = results.get("trains", results.get("data", []))
                st.session_state.search_results = results or []
                st.session_state.search_done = True
                st.session_state.search_error = None
            except Exception as e:
                st.session_state.search_error = str(e)
                st.session_state.search_done = True
                st.session_state.search_results = []

    if st.session_state.get("search_done"):
        if st.session_state.get("search_error"):
            st.error(f"❌ Could not reach server: {st.session_state.search_error}")
            st.info("Make sure your FastAPI backend is running at `http://127.0.0.1:8000`", icon="ℹ️")
            return

        results = st.session_state.get("search_results", [])
        if filter_type != "All":
            results = [t for t in results if t.get("type", t.get("train_type", "Express")) == filter_type]

        if not results:
            st.markdown("""
            <div style="text-align:center;padding:60px 0">
                <div style="font-size:48px;margin-bottom:12px">🚉</div>
                <div style="font-size:18px;font-weight:600;color:#cbd5e1">No trains found</div>
                <div style="font-size:14px;color:#94a3b8;margin-top:6px">Try a different route or date</div>
            </div>
            """, unsafe_allow_html=True)
            return

        last = st.session_state.get("last_search", {})
        tc   = last.get("travel_class", "AC 3-Tier (3A)")
        pax  = last.get("passengers", 1)
        mult = MULTIPLIERS.get(tc, 1.0)

        st.markdown(f'<p style="font-size:14px;color:#94a3b8;margin-bottom:16px"><span style="color:white;font-weight:600">{len(results)}</span> trains found</p>', unsafe_allow_html=True)

        for t in results:
            tid   = t.get("id") or t.get("train_id", "N/A")
            tname = t.get("name") or t.get("train_name", "Unknown Train")
            src   = t.get("source") or t.get("from", "—")
            dst   = t.get("destination") or t.get("to", "—")
            dep   = t.get("departure") or t.get("dep", "—")
            arr   = t.get("arrival") or t.get("arr", "—")
            dur   = t.get("duration", "—")
            price = float(t.get("price") or t.get("fare") or t.get("base_fare") or 0)
            seats = t.get("available_seats") or t.get("seats", "?")
            ttype = t.get("type") or t.get("train_type", "Express")

            total = int(price * mult * pax)
            badge_color = TYPE_COLORS.get(ttype, "#1a6ef5")
            badge_bg    = TYPE_BG.get(ttype, "#eff6ff")

            try:
                avail = check_availability(tid)
                live_seats = avail.get("available_seats") or avail.get("seats")
                if live_seats is not None:
                    seats = live_seats
                avail_dot = "<span style='color:#22c55e;font-size:12px'>● Live</span>"
            except Exception:
                avail_dot = "<span style='color:#475569;font-size:12px'>● Offline</span>"

            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.08);
                        border-radius:16px;padding:20px;margin-bottom:4px">
                <div style="display:flex;align-items:center;gap:10px;margin-bottom:14px">
                    <span style="font-family:'Space Grotesk',sans-serif;font-size:16px;font-weight:600;color:#f1f5f9">{tname}</span>
                    <span style="font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;background:{badge_bg};color:{badge_color}">{ttype}</span>
                    <span style="font-size:12px;color:#94a3b8">{tid}</span>
                    {avail_dot}
                </div>
                <div style="display:flex;align-items:center;margin-bottom:14px">
                    <div>
                        <div style="font-family:'Space Grotesk',sans-serif;font-size:24px;font-weight:700;color:#f1f5f9">{dep}</div>
                        <div style="font-size:13px;color:#64748b;margin-top:2px">{src}</div>
                    </div>
                    <div style="flex:1;text-align:center;padding:0 16px">
                        <div style="font-size:12px;color:#94a3b8;margin-bottom:5px">⏱ {dur}</div>
                        <div style="height:2px;background:linear-gradient(90deg,#6366f1,#8b5cf6);border-radius:2px"></div>
                    </div>
                    <div style="text-align:right">
                        <div style="font-family:'Space Grotesk',sans-serif;font-size:24px;font-weight:700;color:#f1f5f9">{arr}</div>
                        <div style="font-size:13px;color:#64748b;margin-top:2px">{dst}</div>
                    </div>
                    <div style="margin-left:32px;text-align:right">
                        <div style="font-family:'Space Grotesk',sans-serif;font-size:26px;font-weight:700;
                                    background:linear-gradient(135deg,#a5b4fc,#c084fc);
                                    -webkit-background-clip:text;-webkit-text-fill-color:transparent">
                            {'₹' + f'{total:,}' if price > 0 else '—'}
                        </div>
                        <div style="font-size:12px;color:#cbd5e1;margin-top:3px">{seats} seats left</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            col_btn, _ = st.columns([1, 5])
            with col_btn:
                if st.button("Book Now →", key=f"book_{tid}"):
                    st.session_state.selected_train = {
                        **t,
                        "id": tid, "name": tname,
                        "from": src, "to": dst,
                        "dep": dep, "arr": arr, "duration": dur,
                        "price": price, "seats": seats, "type": ttype,
                        "travel_class": tc, "passengers": pax,
                        "date": last.get("date", ""),
                        "total": total,
                    }
                    st.session_state.page = "Book Ticket"
                    st.rerun()

    else:
        cols = st.columns(3)
        tiles = [("🏔️","Mountain Routes","Scenic Himalayan journeys"),
                 ("🌊","Coastal Rail","Konkan & Southern coasts"),
                 ("🏙️","Metro Connect","Inter-city express services")]
        for col, (icon, title, desc) in zip(cols, tiles):
            with col:
                st.markdown(f"""
                <div style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);
                            border-radius:14px;padding:22px;text-align:center">
                    <div style="font-size:30px;margin-bottom:10px">{icon}</div>
                    <div style="font-size:14px;font-weight:600;color:#e2e8f0;margin-bottom:4px">{title}</div>
                    <div style="font-size:12px;color:#94a3b8">{desc}</div>
                </div>
                """, unsafe_allow_html=True)