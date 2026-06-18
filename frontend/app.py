import streamlit as st
import requests
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import pandas as pd

# ── Config ─────────────────────────────────────────────────────────────────────
API_BASE = "http://localhost:8000/api/v1"

st.set_page_config(
    page_title="Delhi Air Guardian",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #0e1117; }
    .aqi-card {
        background: #1e2130;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        border: 1px solid #2d3147;
    }
    .aqi-value { font-size: 48px; font-weight: 800; margin: 0; }
    .aqi-label { font-size: 13px; color: #888; margin-top: 4px; }
    .aqi-category { font-size: 14px; font-weight: 600; margin-top: 8px; }
    .metric-row { display: flex; gap: 12px; margin-top: 12px; }
    .metric-box {
        flex: 1;
        background: #252838;
        border-radius: 8px;
        padding: 10px;
        text-align: center;
    }
    .metric-val { font-size: 20px; font-weight: 700; }
    .metric-lbl { font-size: 11px; color: #888; }
</style>
""", unsafe_allow_html=True)

# ── Helpers ─────────────────────────────────────────────────────────────────────
CATEGORY_COLORS = {
    "Good": "#00e400",
    "Moderate": "#ffff00",
    "Unhealthy for Sensitive Groups": "#ff7e00",
    "Unhealthy": "#ff0000",
    "Very Unhealthy": "#8f3f97",
    "Hazardous": "#7e0023",
}

def aqi_color(category: str) -> str:
    return CATEGORY_COLORS.get(category, "#888888")

@st.cache_data(ttl=60)  # cache API responses for 60 seconds
def fetch(endpoint: str):
    try:
        r = requests.get(f"{API_BASE}{endpoint}", timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"API error: {e}")
        return None

def post(endpoint: str, payload: dict):
    try:
        r = requests.post(f"{API_BASE}{endpoint}", json=payload, timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"API error: {e}")
        return None

# ── Sidebar ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🌿 Delhi Air Guardian")
    st.caption("AI-Powered AQI Monitoring")
    st.divider()

    stations_data = fetch("/aqi/stations") or []
    station_names = {s["name"]: s["id"] for s in stations_data}

    selected_name = st.selectbox("📍 Station", list(station_names.keys()))
    selected_id = station_names.get(selected_name, "delhi-anand-vihar")

    trend_hours = st.slider("📈 Trend window (hours)", 6, 72, 24)

    st.divider()

    if st.button("🔄 Refresh data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.caption(f"Last updated: {datetime.now().strftime('%H:%M:%S')}")

# ── Main tabs ───────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["🏙️ Dashboard", "📈 Trends", "🔮 Predictions", "🤖 Chatbot"])

# ═══════════════════════════════════════════════════════════════════
# TAB 1 — Dashboard
# ═══════════════════════════════════════════════════════════════════
with tab1:
    st.subheader("Live AQI — All Delhi Stations")

    stats = fetch("/analytics/stats") or []

    if stats:
        # Station cards grid
        cols = st.columns(3)
        for i, s in enumerate(stats):
            aqi_val = s.get("current_aqi")
            cat = s.get("category", "Unknown")
            color = aqi_color(cat)
            with cols[i % 3]:
                st.markdown(f"""
                <div class="aqi-card">
                    <div class="aqi-label">{s['station_name']}</div>
                    <div class="aqi-value" style="color:{color}">
                        {int(aqi_val) if aqi_val else "N/A"}
                    </div>
                    <div class="aqi-category" style="color:{color}">{cat}</div>
                    <div class="metric-row">
                        <div class="metric-box">
                            <div class="metric-val">{s.get('avg_aqi_24h') or 'N/A'}</div>
                            <div class="metric-lbl">24h avg</div>
                        </div>
                        <div class="metric-box">
                            <div class="metric-val">{s.get('avg_aqi_7d') or 'N/A'}</div>
                            <div class="metric-lbl">7d avg</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)

    st.divider()

    # Health advisory for selected station
    st.subheader(f"🏥 Health Advisory — {selected_name}")
    advisory = fetch(f"/health/advisory/{selected_id}")
    if advisory:
        color = aqi_color(advisory["category"])
        st.markdown(f"""
        <div style="background:#1e2130; border-left: 4px solid {color};
                    border-radius:8px; padding:16px; margin-bottom:12px;">
            <span style="font-size:22px; font-weight:700; color:{color}">
                AQI {int(advisory['aqi_value'])} — {advisory['category']}
            </span><br>
            <span style="color:#ccc; font-size:14px">{advisory['message']}</span>
        </div>
        """, unsafe_allow_html=True)

        if advisory["precautions"]:
            st.markdown("**Precautions:**")
            for p in advisory["precautions"]:
                st.markdown(f"- {p}")

    st.divider()

    # AQI category legend
    with st.expander("📖 AQI Category Reference"):
        cats = fetch("/health/categories") or []
        if cats:
            df_cats = pd.DataFrame(cats)
            st.dataframe(df_cats[["category", "range", "message"]],
                        use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════════════
# TAB 2 — Trends
# ═══════════════════════════════════════════════════════════════════
with tab2:
    st.subheader(f"📈 AQI Trend — {selected_name} (last {trend_hours}h)")

    trends = fetch(f"/analytics/trends/{selected_id}?hours={trend_hours}")
    if trends:
        df = pd.DataFrame(trends)
        df["recorded_at"] = pd.to_datetime(df["recorded_at"])

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["recorded_at"], y=df["aqi_value"],
            mode="lines+markers",
            name="AQI",
            line=dict(color="#00c8ff", width=2),
            marker=dict(size=4),
            fill="tozeroy",
            fillcolor="rgba(0, 200, 255, 0.08)",
        ))

        # AQI threshold lines
        for level, color, label in [
            (50, "#00e400", "Good"), (100, "#ffff00", "Moderate"),
            (150, "#ff7e00", "Sensitive"), (200, "#ff0000", "Unhealthy"),
            (300, "#8f3f97", "Very Unhealthy"),
        ]:
            fig.add_hline(y=level, line_dash="dot", line_color=color,
                         annotation_text=label, annotation_position="right",
                         line_width=1)

        fig.update_layout(
            template="plotly_dark",
            height=400,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis_title="Time",
            yaxis_title="AQI",
            showlegend=False,
            margin=dict(l=0, r=60, t=20, b=0),
        )
        st.plotly_chart(fig, use_container_width=True)

        # PM2.5 and PM10 sub-chart
        if "pm25" in df.columns:
            st.subheader("Pollutant Breakdown")
            fig2 = go.Figure()
            if df["pm25"].notna().any():
                fig2.add_trace(go.Scatter(x=df["recorded_at"], y=df["pm25"],
                    name="PM2.5", line=dict(color="#ff6b6b", width=2)))
            if "pm10" in df.columns and df["pm10"].notna().any():
                fig2.add_trace(go.Scatter(x=df["recorded_at"], y=df["pm10"],
                    name="PM10", line=dict(color="#ffd93d", width=2)))
            fig2.update_layout(
                template="plotly_dark", height=280,
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=10, b=0),
            )
            st.plotly_chart(fig2, use_container_width=True)

    # 7-day daily summary bar chart
    st.subheader(f"📅 7-Day Daily Summary — {selected_name}")
    summary = fetch(f"/analytics/summary/{selected_id}?days=7")
    if summary:
        df_s = pd.DataFrame(summary)
        colors = [aqi_color(c) for c in df_s["dominant_category"]]
        fig3 = go.Figure([go.Bar(
            x=df_s["date"], y=df_s["avg_aqi"],
            marker_color=colors,
            text=df_s["avg_aqi"].astype(str),
            textposition="outside",
        )])
        fig3.update_layout(
            template="plotly_dark", height=300,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=10, b=0),
            yaxis_title="Avg AQI",
        )
        st.plotly_chart(fig3, use_container_width=True)

    # Worst hours
    st.subheader(f"⏰ Worst Hours of Day — {selected_name}")
    worst = fetch(f"/analytics/worst-hours/{selected_id}?days=30")
    if worst:
        df_w = pd.DataFrame(worst).sort_values("hour")
        fig4 = px.bar(df_w, x="hour", y="avg_aqi",
                      color="avg_aqi", color_continuous_scale="RdYlGn_r",
                      labels={"hour": "Hour of Day", "avg_aqi": "Avg AQI"})
        fig4.update_layout(
            template="plotly_dark", height=280,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=10, b=0),
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig4, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════
# TAB 3 — Predictions
# ═══════════════════════════════════════════════════════════════════
with tab3:
    st.subheader(f"🔮 24-Hour AQI Forecast — {selected_name}")

    preds = fetch(f"/predictions/{selected_id}")
    if preds:
        df_p = pd.DataFrame(preds)
        df_p["predicted_for"] = pd.to_datetime(df_p["predicted_for"])
        df_p["hour_label"] = df_p["predicted_for"].dt.strftime("%H:%M")

        # Confidence band
        df_p["upper"] = df_p["predicted_aqi"] * (1 + (1 - df_p["confidence_score"]))
        df_p["lower"] = df_p["predicted_aqi"] * df_p["confidence_score"]

        fig5 = go.Figure()
        # Confidence band
        fig5.add_trace(go.Scatter(
            x=pd.concat([df_p["predicted_for"], df_p["predicted_for"][::-1]]),
            y=pd.concat([df_p["upper"], df_p["lower"][::-1]]),
            fill="toself", fillcolor="rgba(255,165,0,0.1)",
            line=dict(color="rgba(255,255,255,0)"),
            name="Confidence band",
        ))
        # Prediction line
        fig5.add_trace(go.Scatter(
            x=df_p["predicted_for"], y=df_p["predicted_aqi"],
            mode="lines+markers",
            name="Predicted AQI",
            line=dict(color="#ffa500", width=2.5),
            marker=dict(size=5),
        ))

        for level, color, label in [
            (100, "#ffff00", "Moderate"), (200, "#ff0000", "Unhealthy"), (300, "#8f3f97", "Very Unhealthy")
        ]:
            fig5.add_hline(y=level, line_dash="dot", line_color=color,
                          annotation_text=label, line_width=1)

        fig5.update_layout(
            template="plotly_dark", height=400,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            xaxis_title="Time", yaxis_title="Predicted AQI",
            margin=dict(l=0, r=60, t=20, b=0),
        )
        st.plotly_chart(fig5, use_container_width=True)

        # Prediction table
        st.subheader("Hourly Forecast Table")
        df_display = df_p[["hour_label", "predicted_aqi", "predicted_category", "confidence_score"]].copy()
        df_display.columns = ["Time", "Predicted AQI", "Category", "Confidence"]
        df_display["Confidence"] = (df_display["Confidence"] * 100).round(0).astype(int).astype(str) + "%"
        st.dataframe(df_display, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════════════
# TAB 4 — Chatbot
# ═══════════════════════════════════════════════════════════════════
with tab4:
    st.subheader("🤖 Ask Delhi Air Guardian")
    st.caption("Ask about air quality, safety, health recommendations for Delhi.")

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hi! I'm Delhi Air Guardian. Ask me about current air quality, whether it's safe to go out, or what precautions to take. 🌿"}
        ]

    # Render chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Input
    if prompt := st.chat_input("e.g. Can I go for a run today?"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Checking AQI data..."):
                result = post("/chat/message", {
                    "message": prompt,
                    "station_id": selected_id,
                })
            if result:
                reply = result["reply"]
                st.markdown(reply)
                if result.get("aqi_value"):
                    color = aqi_color(result.get("category", ""))
                    st.markdown(
                        f'<span style="font-size:12px; color:{color}">●</span> '
                        f'<span style="font-size:12px; color:#888">'
                        f'AQI {result["aqi_value"]:.0f} · {result.get("category", "")} · '
                        f'Intent: {result.get("intent", "")}</span>',
                        unsafe_allow_html=True
                    )
            else:
                reply = "Sorry, I couldn't fetch data right now."
                st.markdown(reply)

            st.session_state.messages.append({"role": "assistant", "content": reply})

    # Quick question buttons
    st.divider()
    st.caption("Quick questions:")
    q_cols = st.columns(3)
    quick_questions = [
        "Can I go for a run today?",
        "Is the air dangerous?",
        "Should children wear masks?",
        "What's the current AQI?",
        "Is it safe for elderly people?",
        "Do I need to wear a mask?",
    ]
    for i, q in enumerate(quick_questions):
        with q_cols[i % 3]:
            if st.button(q, use_container_width=True, key=f"qq_{i}"):
                st.session_state.messages.append({"role": "user", "content": q})
                result = post("/chat/message", {"message": q, "station_id": selected_id})
                if result:
                    st.session_state.messages.append({"role": "assistant", "content": result["reply"]})
                st.rerun()