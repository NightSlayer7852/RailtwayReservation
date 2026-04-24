import streamlit as st
from api import get_user_bookings, cancel_booking


STATUS_COLORS = {
    "confirmed": ("#16a34a", "#dcfce7"),
    "active": ("#16a34a", "#dcfce7"),
    "booked": ("#16a34a", "#dcfce7"),
    "cancelled": ("#dc2626", "#fee2e2"),
}


def render():
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-note">
                <p class="sidebar-note-title">Booking Control</p>
                <p class="sidebar-note-copy">Refresh after booking or cancellation to see the latest trip status.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div style="margin-bottom:28px">
            <h1 style="font-family:'Space Grotesk',sans-serif;font-size:30px;font-weight:700;
                       letter-spacing:-0.5px;margin-bottom:6px;color:#f8fafc">
                My Bookings
            </h1>
            <p style="color:#cbd5e1;font-size:15px;margin:0">
                View and manage your reservations from one place.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    username = st.session_state.get("username", "")

    top_left, top_right = st.columns([1, 6])
    with top_left:
        refresh = st.button("🔄 Refresh", key="refresh_bookings", use_container_width=True)
    with top_right:
        st.markdown(
            f"""
            <div style="padding:0.7rem 1rem;border-radius:12px;background:rgba(255,255,255,0.05);
                        border:1px solid rgba(255,255,255,0.08);color:#cbd5e1;font-size:13px">
                Signed in as <strong style="color:#f8fafc">{username or 'Guest'}</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if refresh or "user_bookings" not in st.session_state:
        with st.spinner("Loading bookings…"):
            try:
                data = get_user_bookings(username)
                if isinstance(data, dict):
                    data = data.get("bookings", data.get("data", []))
                st.session_state.user_bookings = data or []
                st.session_state.bookings_error = None
            except Exception as exc:
                st.session_state.bookings_error = str(exc)
                st.session_state.user_bookings = []

    if st.session_state.get("bookings_error"):
        st.error(f"Could not reach server: {st.session_state.bookings_error}")
        st.info("Make sure your FastAPI backend is running at http://127.0.0.1:8000", icon="ℹ️")
        return

    bookings = st.session_state.get("user_bookings", [])

    total_trips = len(bookings)
    confirmed = sum(1 for item in bookings if str(item.get("status", "")).lower() in ("confirmed", "active", "booked"))
    cancelled = sum(1 for item in bookings if str(item.get("status", "")).lower() == "cancelled")
    total_spent = sum(float(item.get("amount") or item.get("fare") or item.get("price") or 0) for item in bookings)

    metric_cols = st.columns(4)
    metric_data = [
        ("Total Trips", str(total_trips), "🗺️"),
        ("Confirmed", str(confirmed), "✅"),
        ("Cancelled", str(cancelled), "❌"),
        ("Total Spent", f"₹{int(total_spent):,}" if total_spent else "₹0", "💰"),
    ]

    for column, (label, value, icon) in zip(metric_cols, metric_data):
        with column:
            st.markdown(
                f"""
                <div style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.08);
                            border-radius:16px;padding:16px 18px;box-shadow:0 10px 24px rgba(2,6,23,0.18)">
                    <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px">
                        <div>
                            <p style="font-size:11px;color:#94a3b8;text-transform:uppercase;letter-spacing:0.06em;
                                      font-weight:600;margin:0 0 6px 0">{label}</p>
                            <p style="font-family:'Space Grotesk',sans-serif;font-size:23px;font-weight:700;
                                      color:#f8fafc;margin:0">{value}</p>
                        </div>
                        <span style="font-size:20px">{icon}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:22px'></div>", unsafe_allow_html=True)

    if not bookings:
        st.markdown(
            """
            <div style="background:rgba(255,255,255,0.04);border:1px solid rgba(255,255,255,0.08);
                        border-radius:20px;padding:64px 28px;text-align:center">
                <div style="font-size:52px;margin-bottom:14px">🎫</div>
                <h3 style="color:#e2e8f0;font-family:'Space Grotesk',sans-serif;font-size:20px;margin:0 0 8px 0">
                    No bookings yet
                </h3>
                <p style="color:#94a3b8;font-size:14px;margin:0 0 18px 0">
                    Search for trains and create your first reservation.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Search Trains →", key="go_search_trains"):
            st.session_state.page = "Search Trains"
            st.rerun()
        return

    st.markdown(
        f"<p style='font-size:14px;color:#94a3b8;margin-bottom:14px'><strong style='color:#f8fafc'>{len(bookings)}</strong> booking(s) found</p>",
        unsafe_allow_html=True,
    )

    for index, booking in enumerate(bookings):
        pnr = booking.get("pnr") or booking.get("booking_id") or booking.get("id", "N/A")
        train_name = booking.get("train_name") or booking.get("train") or booking.get("name", "Unknown Train")
        source = booking.get("source") or booking.get("from") or booking.get("origin", "—")
        destination = booking.get("destination") or booking.get("to", "—")
        travel_date = booking.get("date") or booking.get("travel_date") or booking.get("journey_date", "—")
        passengers = booking.get("passengers") or booking.get("seats_booked") or booking.get("count", 1)
        travel_class = booking.get("class") or booking.get("travel_class") or booking.get("seat_class", "—")
        amount = float(booking.get("amount") or booking.get("fare") or booking.get("price") or 0)
        status = str(booking.get("status", "confirmed"))

        status_key = status.lower()
        status_color, status_bg = STATUS_COLORS.get(status_key, ("#2563eb", "#dbeafe"))

        st.markdown(
            f"""
            <div style="background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.08);
                        border-radius:18px;padding:18px 20px;margin-bottom:10px;box-shadow:0 10px 24px rgba(2,6,23,0.18)">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:20px;flex-wrap:wrap">
                    <div style="flex:1;min-width:260px">
                        <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:wrap">
                            <span style="font-family:'Space Grotesk',sans-serif;font-size:18px;font-weight:700;color:#f8fafc">{train_name}</span>
                            <span style="font-size:11px;font-weight:700;padding:4px 10px;border-radius:20px;background:{status_bg};color:{status_color};text-transform:uppercase;letter-spacing:0.03em">
                                {status}
                            </span>
                        </div>
                        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px">
                            <span style="font-family:'Space Grotesk',sans-serif;font-size:18px;font-weight:700;color:#f8fafc">{source}</span>
                            <span style="color:#94a3b8;font-size:16px">→</span>
                            <span style="font-family:'Space Grotesk',sans-serif;font-size:18px;font-weight:700;color:#f8fafc">{destination}</span>
                        </div>
                        <div style="display:flex;flex-wrap:wrap;gap:14px;font-size:12px;color:#cbd5e1">
                            <span>📅 {travel_date}</span>
                            <span>👤 {passengers} pax</span>
                            <span>🚃 {travel_class}</span>
                            <span style="font-family:monospace;color:#a5b4fc">PNR: {pnr}</span>
                        </div>
                    </div>
                    <div style="text-align:right;min-width:120px">
                        <div style="font-family:'Space Grotesk',sans-serif;font-size:24px;font-weight:700;
                                    background:linear-gradient(135deg,#a5b4fc,#c084fc);
                                    -webkit-background-clip:text;-webkit-text-fill-color:transparent">
                            {'₹' + f'{int(amount):,}' if amount else '—'}
                        </div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        left_action, right_action, _ = st.columns([1, 1, 5])
        with left_action:
            st.button("📥 Download", key=f"download_{index}_{pnr}", use_container_width=True)
        with right_action:
            if status_key != "cancelled":
                if st.button("❌ Cancel", key=f"cancel_{index}_{pnr}", use_container_width=True):
                    with st.spinner("Cancelling booking…"):
                        try:
                            response = cancel_booking(pnr)
                            message = response.get("message") or response.get("detail") or "Booking cancelled."
                            st.success(message)
                            st.session_state.pop("user_bookings", None)
                            st.rerun()
                        except Exception as exc:
                            st.error(f"Could not reach server: {exc}")
            else:
                st.button("Closed", key=f"closed_{index}_{pnr}", use_container_width=True, disabled=True)
