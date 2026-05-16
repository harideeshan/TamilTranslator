import streamlit as st
import folium
from streamlit_folium import st_folium
import requests
from math import atan2, cos, radians, sin, sqrt
from urllib.parse import quote_plus
from utils import load_css
from streamlit_js_eval import get_geolocation


SERVICE_QUERIES = {
    "🏥 Hospitals": {
        "label": "medical services",
        "icon": "plus-sign",
        "search_terms": ["hospital", "clinic", "doctor", "medical centre"],
        "filters": [
            ("amenity", "hospital"),
            ("amenity", "clinic"),
            ("amenity", "doctors"),
            ("healthcare", "hospital"),
            ("healthcare", "clinic"),
            ("healthcare", "doctor"),
            ("healthcare", "centre"),
        ],
    },
    "👮 Police": {
        "label": "police stations",
        "icon": "shield",
        "search_terms": ["police station", "police"],
        "filters": [
            ("amenity", "police"),
            ("government", "police"),
            ("office", "government"),
            ("emergency", "police"),
        ],
    },
    "💊 Pharmacy": {
        "label": "pharmacies",
        "icon": "plus-sign",
        "search_terms": ["pharmacy", "medical shop", "chemist"],
        "filters": [
            ("amenity", "pharmacy"),
            ("healthcare", "pharmacy"),
            ("shop", "chemist"),
        ],
    },
    "🏧 ATM": {
        "label": "ATMs",
        "icon": "credit-card",
        "search_terms": ["atm", "bank atm"],
        "filters": [
            ("amenity", "atm"),
            ("atm", "yes"),
        ],
    },
    "🚽 Restroom": {
        "label": "restrooms",
        "icon": "info-sign",
        "search_terms": ["toilet", "restroom", "public toilet"],
        "filters": [("amenity", "toilets")],
    },
}


def distance_km(lat1, lon1, lat2, lon2):
    radius = 6371
    d_lat = radians(lat2 - lat1)
    d_lon = radians(lon2 - lon1)
    a = (
        sin(d_lat / 2) ** 2
        + cos(radians(lat1)) * cos(radians(lat2)) * sin(d_lon / 2) ** 2
    )
    return radius * 2 * atan2(sqrt(a), sqrt(1 - a))


def element_location(element):
    if "lat" in element and "lon" in element:
        return element["lat"], element["lon"]
    if "center" in element:
        return element["center"]["lat"], element["center"]["lon"]
    return None, None


def element_name(element, selected_service):
    tags = element.get("tags", {})
    fallback = SERVICE_QUERIES[selected_service]["label"].title()
    return tags.get("name") or tags.get("operator") or fallback


def fetch_places(selected_service, search_lat, search_lon, radius):
    service = SERVICE_QUERIES[selected_service]
    filter_queries = []

    for key, value in service["filters"]:
        filter_queries.extend(
            [
                f'node["{key}"="{value}"](around:{radius}, {search_lat}, {search_lon});',
                f'way["{key}"="{value}"](around:{radius}, {search_lat}, {search_lon});',
                f'relation["{key}"="{value}"](around:{radius}, {search_lat}, {search_lon});',
            ]
        )

    query = f"""
    [out:json][timeout:25];
    (
        {' '.join(filter_queries)}
    );
    out center;
    """

    for overpass_url in (
        "https://overpass-api.de/api/interpreter",
        "https://lz4.overpass-api.de/api/interpreter",
    ):
        try:
            response = requests.get(overpass_url, params={"data": query}, timeout=30)
            if response.status_code == 200:
                return response.json().get("elements", [])
        except requests.RequestException:
            continue

    return []


def fetch_nominatim_places(selected_service, search_lat, search_lon, radius_km):
    delta = radius_km / 111
    viewbox = ",".join(
        [
            str(search_lon - delta),
            str(search_lat + delta),
            str(search_lon + delta),
            str(search_lat - delta),
        ]
    )
    results = []
    headers = {"User-Agent": "tamil-translator-local-streamlit-app"}

    for term in SERVICE_QUERIES[selected_service]["search_terms"]:
        try:
            response = requests.get(
                "https://nominatim.openstreetmap.org/search",
                params={
                    "q": term,
                    "format": "json",
                    "limit": 10,
                    "bounded": 1,
                    "viewbox": viewbox,
                },
                headers=headers,
                timeout=12,
            )
            if response.status_code != 200:
                continue

            for item in response.json():
                lat = float(item["lat"])
                lon = float(item["lon"])
                if distance_km(search_lat, search_lon, lat, lon) <= radius_km:
                    results.append(
                        {
                            "lat": lat,
                            "lon": lon,
                            "tags": {
                                "name": item.get("name")
                                or item.get("display_name", "").split(",")[0]
                                or SERVICE_QUERIES[selected_service]["label"].title()
                            },
                        }
                    )
        except (requests.RequestException, KeyError, TypeError, ValueError):
            continue

    return results


def build_markers(elements, selected_service, search_lat, search_lon):
    markers = []
    seen = set()

    for element in elements:
        elat, elon = element_location(element)
        if elat is None or elon is None:
            continue

        name = element_name(element, selected_service)
        marker_key = (round(elat, 5), round(elon, 5), name)
        if marker_key in seen:
            continue

        seen.add(marker_key)
        markers.append(
            {
                "lat": elat,
                "lon": elon,
                "name": name,
                "distance": distance_km(search_lat, search_lon, elat, elon),
            }
        )

    return sorted(markers, key=lambda item: item["distance"])


def map_zoom_for_markers(markers):
    if not markers:
        return 14

    closest = markers[0]["distance"]
    if closest <= 3:
        return 14
    if closest <= 10:
        return 12
    if closest <= 25:
        return 10
    return 9


# Page Setup
st.set_page_config(page_title="Nearby Services", page_icon="📍", layout="wide")
load_css()

st.title("📍 Nearby Services")
st.caption("Find essential facilities around you.")

col1, col2 = st.columns([1, 2])

with col1:
    st.info("ℹ️ This feature uses your **Live Location** to find services nearby.")
    selected_amenity = st.selectbox("Looking for:", list(SERVICE_QUERIES.keys()))

    loc = get_geolocation()
    live_lat, live_lon = None, None

    if loc:
        coords = loc.get("coords", loc)
        live_lat = coords.get("latitude")
        live_lon = coords.get("longitude")

    if live_lat is not None and live_lon is not None:
        st.success("✅ Location Detected")
    else:
        st.warning("⚠️ Waiting for location... (Please allow location access)")

if "map_data" not in st.session_state:
    st.session_state.map_data = {"lat": None, "lon": None, "markers": [], "zoom": 13}

if live_lat is not None and live_lon is not None:
    service = SERVICE_QUERIES[selected_amenity]
    st.session_state.map_data["lat"] = live_lat
    st.session_state.map_data["lon"] = live_lon
    st.session_state.map_data["markers"] = []

    elements = []
    radius_used = None

    for radius in (5000, 15000, 30000):
        radius_km = radius // 1000
        with st.spinner(f"Searching for {service['label']} within {radius_km}km..."):
            elements = fetch_places(selected_amenity, live_lat, live_lon, radius)
            radius_used = radius_km

        if elements:
            break

    if not elements:
        with st.spinner(f"Trying wider place-name search for {service['label']}..."):
            elements = fetch_nominatim_places(selected_amenity, live_lat, live_lon, 50)
            radius_used = 50

    if elements:
        markers = build_markers(elements, selected_amenity, live_lat, live_lon)
        st.session_state.map_data["markers"] = markers
        st.session_state.map_data["zoom"] = map_zoom_for_markers(markers)
        st.success(f"Found {len(markers)} places within {radius_used}km.")
    else:
        st.warning(
            f"No mapped {service['label']} found within 30km. "
            "This usually means OpenStreetMap has incomplete data for this area."
        )

with col1:
    if st.session_state.map_data["markers"]:
        st.markdown("### Closest results")
        for marker in st.session_state.map_data["markers"][:5]:
            st.markdown(f"**{marker['name']}**  \n{marker['distance']:.1f} km away")
    elif live_lat is not None and live_lon is not None:
        maps_query = quote_plus(
            f"{SERVICE_QUERIES[selected_amenity]['label']} near {live_lat},{live_lon}"
        )
        st.link_button(
            "Open live search in Google Maps",
            f"https://www.google.com/maps/search/?api=1&query={maps_query}",
            use_container_width=True,
        )

with col2:
    if st.session_state.map_data["lat"] is not None:
        m = folium.Map(
            location=[st.session_state.map_data["lat"], st.session_state.map_data["lon"]],
            zoom_start=st.session_state.map_data["zoom"],
        )

        folium.Marker(
            [st.session_state.map_data["lat"], st.session_state.map_data["lon"]],
            popup="You are here",
            icon=folium.Icon(color="blue", icon="home"),
        ).add_to(m)

        for marker in st.session_state.map_data["markers"]:
            folium.Marker(
                [marker["lat"], marker["lon"]],
                popup=f"{marker['name']} ({marker['distance']:.1f} km)",
                icon=folium.Icon(
                    color="red",
                    icon=SERVICE_QUERIES[selected_amenity]["icon"],
                ),
            ).add_to(m)

        st_folium(m, width=700, height=500)
    else:
        st.info("Waiting for Live Location...")
