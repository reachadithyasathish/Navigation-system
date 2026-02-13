import streamlit as st
import folium
from streamlit_folium import st_folium
import requests
import time

st.set_page_config(page_title="Navigation App", layout="wide")
st.title("🗺️ Navigation App")


@st.cache_data(ttl=3600)
def geocode_address(address: str) -> tuple[float, float] | None:
    """Convert address to coordinates using Nominatim with retries."""
    # Append India if not already present
    if "india" not in address.lower():
        search_address = f"{address}, India"
    else:
        search_address = address
    
    # Use requests directly for better control
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": search_address,
        "format": "json",
        "limit": 1,
        "countrycodes": "in",
    }
    headers = {
        "User-Agent": "IndiaNavigationApp/1.0 (educational project)"
    }
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            time.sleep(1.5)  # Rate limiting
            response = requests.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data:
                    return (float(data[0]["lat"]), float(data[0]["lon"]))
                return None
            elif response.status_code == 429 or response.status_code == 509:
                # Rate limited, wait and retry
                time.sleep(3 * (attempt + 1))
                continue
            else:
                return None
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(2)
                continue
            st.error(f"Geocoding error: {e}")
            return None
    return None


def get_route(start_coords: tuple, end_coords: tuple) -> dict | None:
    """Get route from OSRM API."""
    url = (
        f"http://router.project-osrm.org/route/v1/driving/"
        f"{start_coords[1]},{start_coords[0]};{end_coords[1]},{end_coords[0]}"
        f"?overview=full&geometries=geojson"
    )
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Routing error: {e}")
        return None


# Initialize session state
if "route_data" not in st.session_state:
    st.session_state.route_data = None
if "start_coords" not in st.session_state:
    st.session_state.start_coords = None
if "end_coords" not in st.session_state:
    st.session_state.end_coords = None
if "start_address" not in st.session_state:
    st.session_state.start_address_display = ""
if "end_address" not in st.session_state:
    st.session_state.end_address_display = ""

# Sidebar inputs
with st.sidebar:
    st.header("Enter Locations")
    start_address = st.text_input("Starting Location", placeholder="e.g., Chennai, Tamil Nadu")
    end_address = st.text_input("Destination", placeholder="e.g., Kochi, Kerala")
    calculate_btn = st.button("Calculate Route", type="primary")
    
    if st.button("Clear Route"):
        st.session_state.route_data = None
        st.session_state.start_coords = None
        st.session_state.end_coords = None
        st.rerun()

# Initialize map center (India)
map_center = [20.5937, 78.9629]  # Default: Center of India
zoom_level = 5

# Process route when button is clicked
if calculate_btn and start_address and end_address:
    with st.spinner("Calculating route..."):
        # Geocode addresses
        start_coords = geocode_address(start_address)
        end_coords = geocode_address(end_address)

        if start_coords and end_coords:
            # Get route
            route_data = get_route(start_coords, end_coords)

            if route_data and route_data.get("routes"):
                # Store in session state
                st.session_state.route_data = route_data
                st.session_state.start_coords = start_coords
                st.session_state.end_coords = end_coords
                st.session_state.start_address_display = start_address
                st.session_state.end_address_display = end_address
            else:
                st.error("Could not calculate route. Please try different locations.")
        else:
            if not start_coords:
                st.error(f"Could not find: {start_address}")
            if not end_coords:
                st.error(f"Could not find: {end_address}")

# Display route if available in session state
if st.session_state.route_data and st.session_state.start_coords and st.session_state.end_coords:
    route = st.session_state.route_data["routes"][0]
    geometry = route["geometry"]["coordinates"]
    start_coords = st.session_state.start_coords
    end_coords = st.session_state.end_coords

    # Convert coordinates from [lon, lat] to [lat, lon] for Folium
    route_coords = [[coord[1], coord[0]] for coord in geometry]

    # Calculate map center
    map_center = [
        (start_coords[0] + end_coords[0]) / 2,
        (start_coords[1] + end_coords[1]) / 2,
    ]

    # Create map
    m = folium.Map(location=map_center, zoom_start=7)

    # Add route polyline
    folium.PolyLine(
        route_coords,
        weight=5,
        color="blue",
        opacity=0.8,
    ).add_to(m)

    # Add start marker
    folium.Marker(
        location=start_coords,
        popup=f"Start: {st.session_state.start_address_display}",
        icon=folium.Icon(color="green", icon="play"),
    ).add_to(m)

    # Add end marker
    folium.Marker(
        location=end_coords,
        popup=f"Destination: {st.session_state.end_address_display}",
        icon=folium.Icon(color="red", icon="stop"),
    ).add_to(m)

    # Fit map to route bounds
    m.fit_bounds([start_coords, end_coords])

    # Display route info
    distance_km = route["distance"] / 1000
    duration_min = route["duration"] / 60

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Distance", f"{distance_km:.2f} km")
    with col2:
        hours = int(duration_min // 60)
        mins = int(duration_min % 60)
        if hours > 0:
            st.metric("Estimated Time", f"{hours}h {mins}m")
        else:
            st.metric("Estimated Time", f"{mins} min")

    # Display map (use returned_objects=[] to prevent rerun)
    st_folium(m, width=None, height=500, returned_objects=[])

else:
    # Show default map
    m = folium.Map(location=map_center, zoom_start=zoom_level)
    st.info("Enter a starting location and destination in the sidebar, then click 'Calculate Route'.")
    st_folium(m, width=None, height=500, returned_objects=[])
