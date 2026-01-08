import streamlit as st
import folium
from streamlit_folium import st_folium
import osmnx as ox
import networkx as nx

# -------------------------------
# PAGE CONFIG
# -------------------------------
st.set_page_config(page_title="Smart Traffic System", layout="wide")
st.title("🚦 Smart City Traffic Prediction & Shortest Route")

# -------------------------------
# OSMNX GLOBAL SETTINGS
# -------------------------------
ox.settings.use_cache = True
ox.settings.cache_folder = ".osmnx_cache"
ox.settings.timeout = 60
ox.settings.overpass_rate_limit = True
ox.settings.log_console = False

# -------------------------------
# SESSION STATE (FOR MAP CLICKS)
# -------------------------------
if "start" not in st.session_state:
    st.session_state.start = None

if "end" not in st.session_state:
    st.session_state.end = None

# -------------------------------
# TRAFFIC PREDICTION
# -------------------------------
st.subheader("🚦 Traffic Prediction")
hour = st.slider("Select Hour of Travel", 0, 23, 9)

def predict_traffic(hour):
    if 7 <= hour <= 10 or 17 <= hour <= 20:
        return "High"
    elif 11 <= hour <= 16:
        return "Medium"
    else:
        return "Low"

traffic = predict_traffic(hour)
st.success(f"Predicted Traffic Level: {traffic}")

# -------------------------------
# CLICKABLE MAP FOR ROUTE
# -------------------------------
st.subheader("🗺️ Click on Map to Select Route")

base_map = folium.Map(
    location=[17.44, 78.36],  # Hyderabad center
    zoom_start=13,
    tiles="OpenStreetMap"
)

map_data = st_folium(base_map, width=1000, height=500)

# -------------------------------
# CAPTURE MAP CLICKS
# -------------------------------
if map_data and map_data.get("last_clicked"):
    lat = map_data["last_clicked"]["lat"]
    lon = map_data["last_clicked"]["lng"]

    if st.session_state.start is None:
        st.session_state.start = (lat, lon)
        st.success("🟢 Start point selected")

    elif st.session_state.end is None:
        st.session_state.end = (lat, lon)
        st.success("🔴 Destination selected")

# -------------------------------
# ROUTE COMPUTATION
# -------------------------------
if st.session_state.start and st.session_state.end:

    START_POINT = st.session_state.start
    END_POINT   = st.session_state.end

    with st.spinner("Fetching road network from OpenStreetMap..."):
        try:
            G = ox.graph_from_point(
                START_POINT,
                dist=3000,
                network_type="drive",
                simplify=True,
                retain_all=False
            )

            orig_node = ox.distance.nearest_nodes(G, START_POINT[1], START_POINT[0])
            dest_node = ox.distance.nearest_nodes(G, END_POINT[1], END_POINT[0])

            route = nx.shortest_path(G, orig_node, dest_node, weight="length")

            st.success(f"Route computed successfully ({len(route)} nodes)")

            # Draw final map
            m = folium.Map(location=START_POINT, zoom_start=14)

            folium.Marker(
                START_POINT,
                tooltip="Start",
                icon=folium.Icon(color="green")
            ).add_to(m)

            folium.Marker(
                END_POINT,
                tooltip="Destination",
                icon=folium.Icon(color="red")
            ).add_to(m)

            folium.PolyLine(
                [(G.nodes[n]["y"], G.nodes[n]["x"]) for n in route],
                color="blue",
                weight=5
            ).add_to(m)

            st_folium(m, width=1000, height=600)

        except Exception as e:
            st.error("❌ Route computation failed. Try shorter distance.")
            st.exception(e)

# -------------------------------
# RESET BUTTON
# -------------------------------
if st.button("🔄 Reset Route"):
    st.session_state.start = None
    st.session_state.end = None
    st.rerun()

