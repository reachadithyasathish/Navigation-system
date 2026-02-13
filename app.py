import streamlit as st
import folium
from streamlit_folium import st_folium
import requests
import time

st.set_page_config(page_title="Navigation App", layout="wide")
st.title("🚌 TN-Kerala Bus Navigation")

# Sample bus database (replace with real API data)
BUS_ROUTES = [
    # Chennai - Kerala routes
    {"from": "chennai", "to": "kochi", "operator": "KSRTC", "bus_name": "Garuda Premium", "departure": "18:00", "arrival": "06:30", "duration": "12h 30m", "type": "AC Sleeper", "fare": 1200},
    {"from": "chennai", "to": "kochi", "operator": "TNSTC", "bus_name": "Ultra Deluxe", "departure": "19:30", "arrival": "08:00", "duration": "12h 30m", "type": "AC Seater", "fare": 950},
    {"from": "chennai", "to": "kochi", "operator": "KPN Travels", "bus_name": "Super Deluxe", "departure": "20:00", "arrival": "07:30", "duration": "11h 30m", "type": "AC Sleeper", "fare": 1400},
    {"from": "chennai", "to": "kochi", "operator": "SRS Travels", "bus_name": "Mercedes Multi-Axle", "departure": "21:00", "arrival": "08:30", "duration": "11h 30m", "type": "AC Sleeper", "fare": 1600},
    
    {"from": "chennai", "to": "thiruvananthapuram", "operator": "KSRTC", "bus_name": "Super Fast", "departure": "17:00", "arrival": "08:00", "duration": "15h", "type": "AC Sleeper", "fare": 1400},
    {"from": "chennai", "to": "thiruvananthapuram", "operator": "Kallada Travels", "bus_name": "G4", "departure": "18:30", "arrival": "09:00", "duration": "14h 30m", "type": "AC Sleeper", "fare": 1800},
    {"from": "chennai", "to": "thiruvananthapuram", "operator": "TNSTC", "bus_name": "Express", "departure": "16:00", "arrival": "07:30", "duration": "15h 30m", "type": "Non-AC Seater", "fare": 800},
    
    # Coimbatore - Kerala routes
    {"from": "coimbatore", "to": "kochi", "operator": "KSRTC", "bus_name": "Swift", "departure": "06:00", "arrival": "10:30", "duration": "4h 30m", "type": "AC Seater", "fare": 450},
    {"from": "coimbatore", "to": "kochi", "operator": "KSRTC", "bus_name": "Super Express", "departure": "08:00", "arrival": "12:30", "duration": "4h 30m", "type": "Non-AC Seater", "fare": 280},
    {"from": "coimbatore", "to": "kochi", "operator": "Private", "bus_name": "Rajdhani", "departure": "07:30", "arrival": "11:45", "duration": "4h 15m", "type": "AC Seater", "fare": 500},
    {"from": "coimbatore", "to": "kochi", "operator": "TNSTC", "bus_name": "Deluxe", "departure": "09:00", "arrival": "13:30", "duration": "4h 30m", "type": "Non-AC Seater", "fare": 250},
    
    {"from": "coimbatore", "to": "thiruvananthapuram", "operator": "KSRTC", "bus_name": "Garuda", "departure": "20:00", "arrival": "06:00", "duration": "10h", "type": "AC Sleeper", "fare": 900},
    {"from": "coimbatore", "to": "thiruvananthapuram", "operator": "Kallada Travels", "bus_name": "Volvo", "departure": "21:30", "arrival": "07:00", "duration": "9h 30m", "type": "AC Sleeper", "fare": 1100},
    
    {"from": "coimbatore", "to": "kozhikode", "operator": "KSRTC", "bus_name": "Fast Passenger", "departure": "05:30", "arrival": "11:00", "duration": "5h 30m", "type": "Non-AC Seater", "fare": 300},
    {"from": "coimbatore", "to": "kozhikode", "operator": "KSRTC", "bus_name": "Super Deluxe", "departure": "07:00", "arrival": "12:00", "duration": "5h", "type": "AC Seater", "fare": 480},
    
    # Madurai - Kerala routes
    {"from": "madurai", "to": "kochi", "operator": "KSRTC", "bus_name": "Super Fast", "departure": "22:00", "arrival": "05:30", "duration": "7h 30m", "type": "AC Sleeper", "fare": 700},
    {"from": "madurai", "to": "kochi", "operator": "TNSTC", "bus_name": "Express", "departure": "21:00", "arrival": "05:00", "duration": "8h", "type": "Non-AC Seater", "fare": 400},
    {"from": "madurai", "to": "kochi", "operator": "Parveen Travels", "bus_name": "Sleeper", "departure": "23:00", "arrival": "06:30", "duration": "7h 30m", "type": "AC Sleeper", "fare": 850},
    
    {"from": "madurai", "to": "thiruvananthapuram", "operator": "KSRTC", "bus_name": "Super Deluxe", "departure": "20:00", "arrival": "04:00", "duration": "8h", "type": "AC Sleeper", "fare": 750},
    {"from": "madurai", "to": "thiruvananthapuram", "operator": "TNSTC", "bus_name": "Night Rider", "departure": "21:30", "arrival": "05:30", "duration": "8h", "type": "Non-AC Sleeper", "fare": 500},
    
    # Salem - Kerala routes  
    {"from": "salem", "to": "kochi", "operator": "KSRTC", "bus_name": "Express", "departure": "19:00", "arrival": "05:00", "duration": "10h", "type": "AC Seater", "fare": 650},
    {"from": "salem", "to": "kochi", "operator": "SRS Travels", "bus_name": "Volvo", "departure": "20:30", "arrival": "05:30", "duration": "9h", "type": "AC Sleeper", "fare": 950},
    
    # Bangalore connecting routes
    {"from": "bangalore", "to": "kochi", "operator": "KSRTC", "bus_name": "Airavat", "departure": "22:00", "arrival": "08:00", "duration": "10h", "type": "AC Sleeper", "fare": 1100},
    {"from": "bangalore", "to": "kochi", "operator": "RedBus", "bus_name": "Volvo Multi-Axle", "departure": "21:00", "arrival": "06:30", "duration": "9h 30m", "type": "AC Sleeper", "fare": 1300},
    {"from": "bangalore", "to": "thiruvananthapuram", "operator": "KSRTC", "bus_name": "Garuda Premium", "departure": "18:00", "arrival": "06:00", "duration": "12h", "type": "AC Sleeper", "fare": 1400},
    
    # Reverse routes (Kerala to TN)
    {"from": "kochi", "to": "chennai", "operator": "KSRTC", "bus_name": "Garuda Premium", "departure": "18:00", "arrival": "06:30", "duration": "12h 30m", "type": "AC Sleeper", "fare": 1200},
    {"from": "kochi", "to": "chennai", "operator": "KPN Travels", "bus_name": "Super Deluxe", "departure": "19:00", "arrival": "06:30", "duration": "11h 30m", "type": "AC Sleeper", "fare": 1400},
    {"from": "kochi", "to": "coimbatore", "operator": "KSRTC", "bus_name": "Swift", "departure": "06:00", "arrival": "10:30", "duration": "4h 30m", "type": "AC Seater", "fare": 450},
    {"from": "kochi", "to": "coimbatore", "operator": "KSRTC", "bus_name": "Super Express", "departure": "14:00", "arrival": "18:30", "duration": "4h 30m", "type": "Non-AC Seater", "fare": 280},
    {"from": "kochi", "to": "madurai", "operator": "KSRTC", "bus_name": "Night Express", "departure": "22:00", "arrival": "05:30", "duration": "7h 30m", "type": "AC Sleeper", "fare": 700},
    
    {"from": "thiruvananthapuram", "to": "chennai", "operator": "KSRTC", "bus_name": "Super Fast", "departure": "17:00", "arrival": "08:00", "duration": "15h", "type": "AC Sleeper", "fare": 1400},
    {"from": "thiruvananthapuram", "to": "coimbatore", "operator": "KSRTC", "bus_name": "Garuda", "departure": "20:00", "arrival": "06:00", "duration": "10h", "type": "AC Sleeper", "fare": 900},
    {"from": "thiruvananthapuram", "to": "madurai", "operator": "KSRTC", "bus_name": "Express", "departure": "21:00", "arrival": "05:00", "duration": "8h", "type": "AC Sleeper", "fare": 750},
]

# City name mappings for matching
CITY_ALIASES = {
    "chennai": ["chennai", "madras"],
    "kochi": ["kochi", "cochin", "ernakulam"],
    "thiruvananthapuram": ["thiruvananthapuram", "trivandrum"],
    "coimbatore": ["coimbatore", "kovai"],
    "madurai": ["madurai"],
    "salem": ["salem"],
    "kozhikode": ["kozhikode", "calicut"],
    "bangalore": ["bangalore", "bengaluru"],
}

def normalize_city(city_name: str) -> str:
    """Normalize city name for matching."""
    city_lower = city_name.lower().strip()
    for standard, aliases in CITY_ALIASES.items():
        if any(alias in city_lower for alias in aliases):
            return standard
    return city_lower

def find_buses(from_city: str, to_city: str) -> list:
    """Find buses between two cities."""
    from_normalized = normalize_city(from_city)
    to_normalized = normalize_city(to_city)
    
    matching_buses = []
    for bus in BUS_ROUTES:
        if bus["from"] == from_normalized and bus["to"] == to_normalized:
            matching_buses.append(bus)
    
    return sorted(matching_buses, key=lambda x: x["departure"])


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
if "buses" not in st.session_state:
    st.session_state.buses = []

# Sidebar inputs
with st.sidebar:
    st.header("📍 Enter Locations")
    start_address = st.text_input("Starting Location", placeholder="e.g., Chennai")
    end_address = st.text_input("Destination", placeholder="e.g., Kochi")
    calculate_btn = st.button("🔍 Search Route & Buses", type="primary", use_container_width=True)
    
    if st.button("🗑️ Clear", use_container_width=True):
        st.session_state.route_data = None
        st.session_state.start_coords = None
        st.session_state.end_coords = None
        st.session_state.buses = []
        st.rerun()
    
    st.divider()
    st.caption("**Supported Cities:**")
    st.caption("Tamil Nadu: Chennai, Coimbatore, Madurai, Salem")
    st.caption("Kerala: Kochi, Thiruvananthapuram, Kozhikode")
    st.caption("Also: Bangalore")

# Initialize map center (India - TN/Kerala region)
map_center = [10.8505, 77.2711]  # Center between TN and Kerala
zoom_level = 6

# Process route when button is clicked
if calculate_btn and start_address and end_address:
    with st.spinner("Searching routes and buses..."):
        # Geocode addresses
        start_coords = geocode_address(start_address)
        end_coords = geocode_address(end_address)

        if start_coords and end_coords:
            # Get route
            route_data = get_route(start_coords, end_coords)
            # Find buses
            buses = find_buses(start_address, end_address)

            if route_data and route_data.get("routes"):
                # Store in session state
                st.session_state.route_data = route_data
                st.session_state.start_coords = start_coords
                st.session_state.end_coords = end_coords
                st.session_state.start_address_display = start_address
                st.session_state.end_address_display = end_address
                st.session_state.buses = buses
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
        color="#2E86AB",
        opacity=0.8,
    ).add_to(m)

    # Add start marker
    folium.Marker(
        location=start_coords,
        popup=f"<b>Start:</b> {st.session_state.start_address_display}",
        icon=folium.Icon(color="green", icon="play"),
    ).add_to(m)

    # Add end marker
    folium.Marker(
        location=end_coords,
        popup=f"<b>Destination:</b> {st.session_state.end_address_display}",
        icon=folium.Icon(color="red", icon="stop"),
    ).add_to(m)

    # Fit map to route bounds
    m.fit_bounds([start_coords, end_coords])

    # Display route info
    distance_km = route["distance"] / 1000
    duration_min = route["duration"] / 60

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📍 Distance", f"{distance_km:.0f} km")
    with col2:
        hours = int(duration_min // 60)
        mins = int(duration_min % 60)
        if hours > 0:
            st.metric("⏱️ Drive Time", f"{hours}h {mins}m")
        else:
            st.metric("⏱️ Drive Time", f"{mins} min")
    with col3:
        st.metric("🚌 Buses Found", len(st.session_state.buses))

    # Display map
    st_folium(m, width=None, height=400, returned_objects=[])
    
    # Display bus schedules
    st.subheader("🚌 Available Buses")
    
    if st.session_state.buses:
        # Filter options
        col1, col2 = st.columns(2)
        with col1:
            bus_types = ["All"] + list(set(b["type"] for b in st.session_state.buses))
            selected_type = st.selectbox("Filter by Type", bus_types)
        with col2:
            operators = ["All"] + list(set(b["operator"] for b in st.session_state.buses))
            selected_operator = st.selectbox("Filter by Operator", operators)
        
        # Filter buses
        filtered_buses = st.session_state.buses
        if selected_type != "All":
            filtered_buses = [b for b in filtered_buses if b["type"] == selected_type]
        if selected_operator != "All":
            filtered_buses = [b for b in filtered_buses if b["operator"] == selected_operator]
        
        # Display buses as cards
        for bus in filtered_buses:
            with st.container():
                col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                with col1:
                    st.markdown(f"**{bus['operator']}** - {bus['bus_name']}")
                    st.caption(f"🎫 {bus['type']}")
                with col2:
                    st.markdown(f"🕛 **{bus['departure']}** → **{bus['arrival']}**")
                    st.caption(f"Duration: {bus['duration']}")
                with col3:
                    st.markdown(f"💰 **₹{bus['fare']}**")
                with col4:
                    st.button("Book", key=f"book_{bus['operator']}_{bus['departure']}", disabled=True)
                st.divider()
    else:
        st.info(f"No direct buses found between {st.session_state.start_address_display} and {st.session_state.end_address_display}. Try major cities like Chennai, Coimbatore, Kochi, or Thiruvananthapuram.")

else:
    # Show default map
    m = folium.Map(location=map_center, zoom_start=zoom_level)
    st.info("👆 Enter a starting location and destination in the sidebar, then click 'Search Route & Buses'.")
    st_folium(m, width=None, height=500, returned_objects=[])
    
    # Show sample routes
    st.subheader("📍 Popular TN-Kerala Routes")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""            
        - **Chennai → Kochi** (4 buses)
        - **Chennai → Trivandrum** (3 buses)
        - **Coimbatore → Kochi** (4 buses)
        - **Madurai → Kochi** (3 buses)
        """)
    with col2:
        st.markdown("""
        - **Coimbatore → Trivandrum** (2 buses)
        - **Coimbatore → Kozhikode** (2 buses)
        - **Bangalore → Kochi** (2 buses)
        - **Salem → Kochi** (2 buses)
        """)
