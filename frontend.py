# app.py
# Airline Network Copilot — Streamlit UI

import os
import json
from datetime import datetime

import requests
import streamlit as st
import streamlit.components.v1 as components

try:
    import pydeck as pdk
    PYDECK_AVAILABLE = True
except ImportError:
    PYDECK_AVAILABLE = False


# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="Airline Network Copilot",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")


# =====================================================
# AIRPORT REFERENCE DATA
# Loads ~7,800 airports from `airportsdata` if installed.
# Falls back to the static 700+ airport dict below.
# Install full coverage with: pip install airportsdata
# =====================================================

try:
    import airportsdata
    _airport_lib = airportsdata.load("IATA")
    AIRPORTS = {
        code: {
            "name": a["name"],
            "city": a["city"],
            "country": a["country"],
            "lat": round(a["lat"], 4),
            "lon": round(a["lon"], 4),
        }
        for code, a in _airport_lib.items()
    }
    AIRPORT_SOURCE = f"airportsdata library ({len(AIRPORTS):,} airports)"
except ImportError:
    AIRPORTS = {}
    AIRPORT_SOURCE = f"built-in fallback ({{count}} airports)"

# Static fallback — also used as a supplement if the library is installed.
AIRPORTS_FALLBACK = {
    "AAL": {"name": "Aalborg Airport", "city": "Aalborg", "country": "DK", "lat": 57.0928, "lon": 9.8492},
    "ABJ": {"name": "Port Bouet Airport", "city": "Abidjan", "country": "CI", "lat": 5.2614, "lon": -3.9263},
    "ABQ": {"name": "Albuquerque International Sunport Airport", "city": "Albuquerque", "country": "US", "lat": 35.0389, "lon": -106.6083},
    "ABV": {"name": "Nnamdi Azikiwe International Airport", "city": "Abuja", "country": "NG", "lat": 9.0068, "lon": 7.2632},
    "ABZ": {"name": "Aberdeen Dyce Airport", "city": "Aberdeen", "country": "GB", "lat": 57.2019, "lon": -2.1978},
    "ACC": {"name": "Kotoka International Airport", "city": "Accra", "country": "GH", "lat": 5.6052, "lon": -0.1668},
    "ACE": {"name": "Lanzarote Airport", "city": "Lanzarote Island", "country": "ES", "lat": 28.9455, "lon": -13.6052},
    "ADA": {"name": "Adana Airport", "city": "Adana", "country": "TR", "lat": 36.9822, "lon": 35.2804},
    "ADB": {"name": "Adnan Menderes International Airport", "city": "Izmir", "country": "TR", "lat": 38.2924, "lon": 27.157},
    "ADD": {"name": "Bole International Airport", "city": "Addis Ababa", "country": "ET", "lat": 8.9779, "lon": 38.7993},
    "ADE": {"name": "Aden International Airport", "city": "Aden", "country": "YE", "lat": 12.8295, "lon": 45.0288},
    "ADL": {"name": "Adelaide International Airport", "city": "Adelaide", "country": "AU", "lat": -34.945, "lon": 138.531},
    "AEP": {"name": "Jorge Newbery Airpark", "city": "Buenos Aires", "country": "AR", "lat": -34.5592, "lon": -58.4156},
    "AGA": {"name": "Al Massira Airport", "city": "Agadir", "country": "MA", "lat": 30.325, "lon": -9.4131},
    "AGP": {"name": "Malaga Airport", "city": "Malaga", "country": "ES", "lat": 36.6749, "lon": -4.4991},
    "AKL": {"name": "Auckland International Airport", "city": "Auckland", "country": "NZ", "lat": -37.0081, "lon": 174.792},
    "ALA": {"name": "Almaty International Airport", "city": "Almaty", "country": "KZ", "lat": 43.3521, "lon": 77.0405},
    "ALB": {"name": "Albany International Airport", "city": "Albany", "country": "US", "lat": 42.7491, "lon": -73.802},
    "ALC": {"name": "Alicante International Airport", "city": "Alicante", "country": "ES", "lat": 38.2822, "lon": -0.5582},
    "ALG": {"name": "Houari Boumediene Airport", "city": "Algiers", "country": "DZ", "lat": 36.691, "lon": 3.2154},
    "AMD": {"name": "Sardar Vallabhbhai Patel International Airport", "city": "Ahmedabad", "country": "IN", "lat": 23.0772, "lon": 72.6347},
    "AMM": {"name": "Queen Alia International Airport", "city": "Amman", "country": "JO", "lat": 31.7226, "lon": 35.9932},
    "AMS": {"name": "Amsterdam Airport Schiphol", "city": "Amsterdam", "country": "NL", "lat": 52.3086, "lon": 4.7639},
    "ANC": {"name": "Ted Stevens Anchorage International Airport", "city": "Anchorage", "country": "US", "lat": 61.1741, "lon": -149.9981},
    "ANR": {"name": "Antwerp International Airport (Deurne)", "city": "Antwerp", "country": "BE", "lat": 51.1122, "lon": 4.2737},
    "AOJ": {"name": "Aomori Airport", "city": "Aomori", "country": "JP", "lat": 40.7347, "lon": 140.691},
    "APW": {"name": "Faleolo International Airport", "city": "Apia", "country": "WS", "lat": -13.83, "lon": -172.008},
    "AQJ": {"name": "Aqaba King Hussein International Airport", "city": "Aqaba", "country": "JO", "lat": 29.6116, "lon": 35.0181},
    "AQP": {"name": "Rodriguez Ballon International Airport", "city": "Arequipa", "country": "PE", "lat": -16.3411, "lon": -71.5831},
    "ARN": {"name": "Stockholm-Arlanda Airport", "city": "Stockholm", "country": "SE", "lat": 59.6519, "lon": 17.9186},
    "ASB": {"name": "Ashgabat Airport", "city": "Ashgabat", "country": "TM", "lat": 37.9868, "lon": 58.361},
    "ASJ": {"name": "Amami Airport", "city": "Amami", "country": "JP", "lat": 28.4306, "lon": 129.713},
    "ASM": {"name": "Asmara International Airport", "city": "Asmara", "country": "ER", "lat": 15.2919, "lon": 38.9107},
    "ASP": {"name": "Alice Springs Airport", "city": "Alice Springs", "country": "AU", "lat": -23.8067, "lon": 133.902},
    "ASU": {"name": "Silvio Pettirossi International Airport", "city": "Asuncion", "country": "PY", "lat": -25.24, "lon": -57.52},
    "ATH": {"name": "Eleftherios Venizelos International Airport", "city": "Athens", "country": "GR", "lat": 37.9364, "lon": 23.9445},
    "ATL": {"name": "Hartsfield/Jackson Atlanta International Airport", "city": "Atlanta", "country": "US", "lat": 33.6367, "lon": -84.4279},
    "ATQ": {"name": "Sri Guru Ram Dass Jee International Airport Amritsar", "city": "Amritsar", "country": "IN", "lat": 31.7096, "lon": 74.7973},
    "ATW": {"name": "Appleton International Airport", "city": "Appleton", "country": "US", "lat": 44.2581, "lon": -88.5191},
    "AUA": {"name": "Queen Beatrix International Airport", "city": "Oranjestad", "country": "AW", "lat": 12.5014, "lon": -70.0152},
    "AUH": {"name": "Abu Dhabi International Airport", "city": "Abu Dhabi", "country": "AE", "lat": 24.433, "lon": 54.6511},
    "AUS": {"name": "Austin-Bergstrom International Airport", "city": "Austin", "country": "US", "lat": 30.1945, "lon": -97.6699},
    "AVV": {"name": "Avalon Airport", "city": "Melbourne", "country": "AU", "lat": -38.0394, "lon": 144.469},
    "AWZ": {"name": "Ahwaz Airport", "city": "Ahwaz", "country": "IR", "lat": 31.3374, "lon": 48.762},
    "AYT": {"name": "Antalya International Airport", "city": "Antalya", "country": "TR", "lat": 36.8987, "lon": 30.8005},
    "BAH": {"name": "Bahrain International Airport", "city": "Manama", "country": "BH", "lat": 26.2708, "lon": 50.6336},
    "BAQ": {"name": "Ernesto Cortissoz International Airport", "city": "Barranquilla", "country": "CO", "lat": 10.8896, "lon": -74.7808},
    "BBI": {"name": "Biju Patnaik Airport", "city": "Bhubaneswar", "country": "IN", "lat": 20.2444, "lon": 85.8178},
    "BCD": {"name": "Bacolod-Silay City International Airport", "city": "Bacolod City", "country": "PH", "lat": 10.7764, "lon": 123.015},
    "BCN": {"name": "Barcelona International Airport", "city": "Barcelona", "country": "ES", "lat": 41.2971, "lon": 2.0785},
    "BDJ": {"name": "Syamsudin Noor Airport", "city": "Banjarmasin, Borneo Island", "country": "ID", "lat": -3.4424, "lon": 114.763},
    "BDL": {"name": "Bradley International Airport", "city": "Windsor Locks", "country": "US", "lat": 41.939, "lon": -72.6843},
    "BEG": {"name": "Belgrade Nikola Tesla Airport", "city": "Belgrad", "country": "RS", "lat": 44.8184, "lon": 20.3091},
    "BEL": {"name": "Val de Cans/Julio Cezar Ribeiro International Airport", "city": "Belem", "country": "BR", "lat": -1.3793, "lon": -48.4763},
    "BEN": {"name": "Benina International Airport", "city": "Benghazi", "country": "LY", "lat": 32.0968, "lon": 20.2695},
    "BER": {"name": "Berlin Brandenburg Airport", "city": "Berlin", "country": "DE", "lat": 52.3622, "lon": 13.5007},
    "BEW": {"name": "Beira Airport", "city": "Beira", "country": "MZ", "lat": -19.7964, "lon": 34.9076},
    "BEY": {"name": "Beirut Rafic Hariri International Airport", "city": "Beirut", "country": "LB", "lat": 33.8209, "lon": 35.4884},
    "BFN": {"name": "J B M Hertzog International Airport", "city": "Bloemfontain", "country": "ZA", "lat": -29.0927, "lon": 26.3024},
    "BFS": {"name": "Belfast International Airport", "city": "Belfast", "country": "GB", "lat": 54.6575, "lon": -6.2158},
    "BGI": {"name": "Sir Grantley Adams International Airport", "city": "Bridgetown", "country": "BB", "lat": 13.0746, "lon": -59.4925},
    "BGO": {"name": "Bergen Airport Flesland", "city": "Bergen", "country": "NO", "lat": 60.2934, "lon": 5.2181},
    "BGW": {"name": "Baghdad International Airport", "city": "Baghdad", "country": "IQ", "lat": 33.2625, "lon": 44.2346},
    "BGY": {"name": "Bergamo / Orio Al Serio Airport", "city": "Bergamo", "country": "IT", "lat": 45.6739, "lon": 9.7042},
    "BHK": {"name": "Bukhara Airport", "city": "Bukhara", "country": "UZ", "lat": 39.775, "lon": 64.4833},
    "BHM": {"name": "Birmingham-Shuttlesworth International Airport", "city": "Birmingham", "country": "US", "lat": 33.5639, "lon": -86.7523},
    "BHX": {"name": "Birmingham International Airport", "city": "Birmingham", "country": "GB", "lat": 52.4539, "lon": -1.748},
    "BIA": {"name": "Bastia-Poretta Airport", "city": "Bastia/Poretta", "country": "FR", "lat": 42.5527, "lon": 9.4837},
    "BIO": {"name": "Bilbao Airport", "city": "Bilbao", "country": "ES", "lat": 43.3011, "lon": -2.9106},
    "BJL": {"name": "Banjul International Airport", "city": "Banjul", "country": "GM", "lat": 13.338, "lon": -16.6522},
    "BJM": {"name": "Bujumbura International Airport", "city": "Bujumbura", "country": "BI", "lat": -3.324, "lon": 29.3185},
    "BJV": {"name": "Milas Bodrum International Airport", "city": "Bodrum", "country": "TR", "lat": 37.2506, "lon": 27.6643},
    "BJX": {"name": "Del Bajio International Airport", "city": "Silao", "country": "MX", "lat": 20.9935, "lon": -101.481},
    "BKI": {"name": "Kota Kinabalu International Airport", "city": "Kota Kinabalu", "country": "MY", "lat": 5.9372, "lon": 116.051},
    "BKK": {"name": "Suvarnabhumi Airport", "city": "Bangkok", "country": "TH", "lat": 13.6811, "lon": 100.747},
    "BKO": {"name": "Senou Airport", "city": "Senou", "country": "ML", "lat": 12.5335, "lon": -7.9499},
    "BLL": {"name": "Billund Airport", "city": "Billund", "country": "DK", "lat": 55.7403, "lon": 9.1518},
    "BLQ": {"name": "Bologna / Borgo Panigale Airport", "city": "Bologna", "country": "IT", "lat": 44.5354, "lon": 11.2887},
    "BLR": {"name": "Bengaluru International Airport", "city": "Bangalore", "country": "IN", "lat": 13.1979, "lon": 77.7063},
    "BMA": {"name": "Stockholm-Bromma Airport", "city": "Stockholm", "country": "SE", "lat": 59.3544, "lon": 17.9417},
    "BME": {"name": "Broome International Airport", "city": "Broome", "country": "AU", "lat": -17.9447, "lon": 122.232},
    "BNA": {"name": "Nashville International Airport", "city": "Nashville", "country": "US", "lat": 36.1245, "lon": -86.6782},
    "BND": {"name": "Bandar Abbas International Airport", "city": "Bandar Abbas", "country": "IR", "lat": 27.2183, "lon": 56.3778},
    "BNE": {"name": "Brisbane International Airport", "city": "Brisbane", "country": "AU", "lat": -27.3842, "lon": 153.117},
    "BOD": {"name": "Bordeaux-Merignac (BA 106) Airport", "city": "Bordeaux/Merignac", "country": "FR", "lat": 44.8283, "lon": -0.7156},
    "BOG": {"name": "El Dorado International Airport", "city": "Bogota", "country": "CO", "lat": 4.7016, "lon": -74.1469},
    "BOJ": {"name": "Burgas Airport", "city": "Burgas", "country": "BG", "lat": 42.5696, "lon": 27.5152},
    "BOM": {"name": "Chhatrapati Shivaji International Airport", "city": "Mumbai", "country": "IN", "lat": 19.0887, "lon": 72.8679},
    "BOS": {"name": "General Edward Lawrence Logan International Airport", "city": "Boston", "country": "US", "lat": 42.3629, "lon": -71.0064},
    "BPN": {"name": "Sepinggan International Airport", "city": "Balikpapan, Borneo Island", "country": "ID", "lat": -1.2683, "lon": 116.894},
    "BRC": {"name": "San Carlos De Bariloche Airport", "city": "San Carlos de Bariloche", "country": "AR", "lat": -41.1512, "lon": -71.1575},
    "BRE": {"name": "Bremen Airport", "city": "Bremen", "country": "DE", "lat": 53.0475, "lon": 8.7867},
    "BRI": {"name": "Bari / Palese International Airport", "city": "Bari", "country": "IT", "lat": 41.1389, "lon": 16.7606},
    "BRN": {"name": "Bern Belp Airport", "city": "Bern", "country": "CH", "lat": 46.9141, "lon": 7.4972},
    "BRS": {"name": "Bristol International Airport", "city": "Bristol", "country": "GB", "lat": 51.3827, "lon": -2.7191},
    "BRU": {"name": "Brussels Airport", "city": "Brussels", "country": "BE", "lat": 50.5405, "lon": 4.2904},
    "BSB": {"name": "Presidente Juscelino Kubistschek International Airport", "city": "Brasilia", "country": "BR", "lat": -15.8692, "lon": -47.9208},
    "BSL": {"name": "EuroAirport Basel-Mulhouse-Freiburg Airport", "city": "Bale/Mulhouse", "country": "FR", "lat": 47.5896, "lon": 7.5299},
    "BSR": {"name": "Basrah International Airport", "city": "Basrah", "country": "IQ", "lat": 30.5491, "lon": 47.6621},
    "BTH": {"name": "Hang Nadim Airport", "city": "Batam, Batam Island", "country": "ID", "lat": 1.121, "lon": 104.119},
    "BTS": {"name": "M. R. Stefanik Airport", "city": "Bratislava", "country": "SK", "lat": 48.1702, "lon": 17.2127},
    "BTV": {"name": "Patrick Leahy Burlington International Airport", "city": "Burlington", "country": "US", "lat": 44.472, "lon": -73.1533},
    "BUD": {"name": "Budapest Ferenc Liszt International Airport", "city": "Budapest", "country": "HU", "lat": 47.4369, "lon": 19.2556},
    "BUF": {"name": "Buffalo Niagara International Airport", "city": "Buffalo", "country": "US", "lat": 42.9404, "lon": -78.7306},
    "BUQ": {"name": "Joshua Mqabuko Nkomo International Airport", "city": "Bulawayo", "country": "ZW", "lat": -20.0174, "lon": 28.6179},
    "BUR": {"name": "Bob Hope Airport", "city": "Burbank", "country": "US", "lat": 34.2007, "lon": -118.3587},
    "BWI": {"name": "Baltimore/Washington International Thurgood Marshall Airport", "city": "Baltimore", "country": "US", "lat": 39.1757, "lon": -76.669},
    "BWN": {"name": "Brunei International Airport", "city": "Bandar Seri Begawan", "country": "BN", "lat": 4.9442, "lon": 114.928},
    "BZV": {"name": "Maya-Maya Airport", "city": "Brazzaville", "country": "CG", "lat": -4.2517, "lon": 15.253},
    "CAG": {"name": "Cagliari / Elmas Airport", "city": "Cagliari", "country": "IT", "lat": 39.2515, "lon": 9.0543},
    "CAI": {"name": "Cairo International Airport", "city": "Cairo", "country": "EG", "lat": 30.1219, "lon": 31.4056},
    "CAN": {"name": "Guangzhou Baiyun International Airport", "city": "Guangzhou", "country": "CN", "lat": 23.3924, "lon": 113.299},
    "CBR": {"name": "Canberra International Airport", "city": "Canberra", "country": "AU", "lat": -35.3069, "lon": 149.195},
    "CCP": {"name": "Carriel Sur Airport", "city": "Concepcion", "country": "CL", "lat": -36.7727, "lon": -73.0631},
    "CCS": {"name": "Maiquetia (Simon Bolivar Internacional) Airport", "city": "Caracas", "country": "VE", "lat": 10.6031, "lon": -66.9906},
    "CCU": {"name": "Netaji Subhash Chandra Bose International Airport", "city": "Kolkata", "country": "IN", "lat": 22.6547, "lon": 88.4467},
    "CDG": {"name": "Charles de Gaulle International Airport", "city": "Paris", "country": "FR", "lat": 49.0128, "lon": 2.55},
    "CEB": {"name": "Mactan Cebu International Airport", "city": "Lapu-Lapu City", "country": "PH", "lat": 10.3075, "lon": 123.979},
    "CFU": {"name": "Ioannis Kapodistrias International Airport", "city": "Kerkyra Island", "country": "GR", "lat": 39.6019, "lon": 19.9117},
    "CGK": {"name": "Soekarno-Hatta International Airport", "city": "Jakarta", "country": "ID", "lat": -6.1256, "lon": 106.656},
    "CGN": {"name": "Cologne Bonn Airport", "city": "Cologne", "country": "DE", "lat": 50.8659, "lon": 7.1427},
    "CGO": {"name": "Xinzheng Airport", "city": "Zhengzhou", "country": "CN", "lat": 34.5197, "lon": 113.841},
    "CGP": {"name": "Shah Amanat International Airport", "city": "Chittagong", "country": "BD", "lat": 22.2496, "lon": 91.8133},
    "CHC": {"name": "Christchurch International Airport", "city": "Christchurch", "country": "NZ", "lat": -43.4894, "lon": 172.532},
    "CHQ": {"name": "Chania International Airport", "city": "Souda", "country": "GR", "lat": 35.5317, "lon": 24.1497},
    "CHS": {"name": "Charleston Afb/International Airport", "city": "Charleston", "country": "US", "lat": 32.8986, "lon": -80.0405},
    "CIA": {"name": "Ciampino Airport", "city": "Roma", "country": "IT", "lat": 41.7994, "lon": 12.5949},
    "CJB": {"name": "Coimbatore International Airport", "city": "Coimbatore", "country": "IN", "lat": 11.03, "lon": 77.0434},
    "CJS": {"name": "Abraham Gonzalez International Airport", "city": "Ciudad Juarez", "country": "MX", "lat": 31.6361, "lon": -106.429},
    "CJU": {"name": "Jeju International Airport", "city": "Jeju City", "country": "KR", "lat": 33.5113, "lon": 126.493},
    "CKG": {"name": "Chongqing Jiangbei International Airport", "city": "Chongqing", "country": "CN", "lat": 29.7192, "lon": 106.642},
    "CLE": {"name": "Cleveland-Hopkins International Airport", "city": "Cleveland", "country": "US", "lat": 41.4094, "lon": -81.8547},
    "CLJ": {"name": "Cluj-Napoca International Airport", "city": "Cluj-Napoca", "country": "RO", "lat": 46.7852, "lon": 23.6862},
    "CLO": {"name": "Alfonso Bonilla Aragon International Airport", "city": "Cali", "country": "CO", "lat": 3.5432, "lon": -76.3816},
    "CLT": {"name": "Charlotte/Douglas International Airport", "city": "Charlotte", "country": "US", "lat": 35.2132, "lon": -80.9514},
    "CMB": {"name": "Bandaranaike International Apt Colombo Airport", "city": "Colombo", "country": "LK", "lat": 7.1808, "lon": 79.8841},
    "CMH": {"name": "John Glenn Columbus International Airport", "city": "Columbus", "country": "US", "lat": 39.9969, "lon": -82.8922},
    "CMN": {"name": "Mohammed V International Airport", "city": "Casablanca", "country": "MA", "lat": 33.3675, "lon": -7.59},
    "CNF": {"name": "Tancredo Neves International Airport", "city": "Belo Horizonte", "country": "BR", "lat": -19.6244, "lon": -43.9719},
    "CNS": {"name": "Cairns International Airport", "city": "Cairns", "country": "AU", "lat": -16.8858, "lon": 145.755},
    "CNX": {"name": "Chiang Mai International Airport", "city": "Chiang Mai", "country": "TH", "lat": 18.7668, "lon": 98.9626},
    "COK": {"name": "Cochin International Airport", "city": "Cochin", "country": "IN", "lat": 10.152, "lon": 76.4019},
    "COO": {"name": "Cadjehoun Airport", "city": "Cotonou", "country": "BJ", "lat": 6.3572, "lon": 2.3843},
    "COR": {"name": "Ingeniero Ambrosio Taravella Airport", "city": "Cordoba", "country": "AR", "lat": -31.3236, "lon": -64.208},
    "CPH": {"name": "Copenhagen Kastrup Airport", "city": "Copenhagen", "country": "DK", "lat": 55.6179, "lon": 12.656},
    "CPT": {"name": "Cape Town International Airport", "city": "Cape Town", "country": "ZA", "lat": -33.9648, "lon": 18.6017},
    "CRL": {"name": "Brussels South Charleroi Airport", "city": "Brussels", "country": "BE", "lat": 50.2736, "lon": 4.271},
    "CSX": {"name": "Changsha Huanghua Airport", "city": "Changsha", "country": "CN", "lat": 28.1892, "lon": 113.22},
    "CTA": {"name": "Catania / Fontanarossa Airport", "city": "Catania", "country": "IT", "lat": 37.4668, "lon": 15.0664},
    "CTG": {"name": "Rafael Nunez International Airport", "city": "Cartagena", "country": "CO", "lat": 10.4424, "lon": -75.513},
    "CTS": {"name": "New Chitose Airport", "city": "Chitose / Tomakomai", "country": "JP", "lat": 42.7752, "lon": 141.692},
    "CTU": {"name": "Chengdu Shuangliu International Airport", "city": "Chengdu", "country": "CN", "lat": 30.5785, "lon": 103.947},
    "CUN": {"name": "Cancun International Airport", "city": "Cancun", "country": "MX", "lat": 21.0365, "lon": -86.8771},
    "CUR": {"name": "Hato International Airport", "city": "Willemstad", "country": "CW", "lat": 12.1889, "lon": -68.9598},
    "CUZ": {"name": "Alejandro Velasco Astete International Airport", "city": "Cusco", "country": "PE", "lat": -13.5357, "lon": -71.9388},
    "CWB": {"name": "Afonso Pena Airport", "city": "Curitiba", "country": "BR", "lat": -25.5285, "lon": -49.1758},
    "CXR": {"name": "Cam Ranh Airport", "city": "Nha Trang", "country": "VN", "lat": 11.9982, "lon": 109.219},
    "CZL": {"name": "Mohamed Boudiaf International Airport", "city": "Constantine", "country": "DZ", "lat": 36.276, "lon": 6.6204},
    "CZM": {"name": "Cozumel International Airport", "city": "Cozumel", "country": "MX", "lat": 20.5224, "lon": -86.9256},
    "DAC": {"name": "Dhaka / Hazrat Shahjalal International Airport", "city": "Dhaka", "country": "BD", "lat": 23.8434, "lon": 90.3978},
    "DAD": {"name": "Da Nang International Airport", "city": "Da Nang", "country": "VN", "lat": 16.0439, "lon": 108.199},
    "DAL": {"name": "Dallas Love Field", "city": "Dallas", "country": "US", "lat": 32.8459, "lon": -96.8509},
    "DAM": {"name": "Damascus International Airport", "city": "Damascus", "country": "SY", "lat": 33.4115, "lon": 36.5156},
    "DAR": {"name": "Mwalimu Julius K. Nyerere International Airport", "city": "Dar es Salaam", "country": "TZ", "lat": -6.8781, "lon": 39.2026},
    "DBV": {"name": "Dubrovnik Airport", "city": "Dubrovnik", "country": "HR", "lat": 42.5614, "lon": 18.2682},
    "DCA": {"name": "Ronald Reagan Washington Ntl Airport", "city": "Washington", "country": "US", "lat": 38.8514, "lon": -77.0377},
    "DEB": {"name": "Debrecen International Airport", "city": "Debrecen", "country": "HU", "lat": 47.4889, "lon": 21.6153},
    "DEL": {"name": "Indira Gandhi International Airport", "city": "New Delhi", "country": "IN", "lat": 28.5665, "lon": 77.1031},
    "DEN": {"name": "Denver International Airport", "city": "Denver", "country": "US", "lat": 39.8617, "lon": -104.6732},
    "DFW": {"name": "Dallas-Fort Worth International Airport", "city": "Dallas-Fort Worth", "country": "US", "lat": 32.8972, "lon": -97.0377},
    "DJE": {"name": "Djerba Zarzis International Airport", "city": "Djerba", "country": "TN", "lat": 33.875, "lon": 10.7755},
    "DKR": {"name": "Leopold Sedar Senghor International Airport", "city": "Dakar", "country": "SN", "lat": 14.7397, "lon": -17.4902},
    "DLC": {"name": "Zhoushuizi Airport", "city": "Dalian", "country": "CN", "lat": 38.9657, "lon": 121.539},
    "DLM": {"name": "Dalaman International Airport", "city": "Dalaman", "country": "TR", "lat": 36.7131, "lon": 28.7925},
    "DME": {"name": "Domodedovo International Airport", "city": "Moscow", "country": "RU", "lat": 55.4088, "lon": 37.9063},
    "DMK": {"name": "Don Mueang International Airport", "city": "Bangkok", "country": "TH", "lat": 13.9126, "lon": 100.607},
    "DMM": {"name": "King Fahd International Airport", "city": "Ad Dammam", "country": "SA", "lat": 26.4712, "lon": 49.7979},
    "DOH": {"name": "Hamad International Airport", "city": "Doha", "country": "QA", "lat": 25.2606, "lon": 51.6138},
    "DPS": {"name": "Ngurah Rai (Bali) International Airport", "city": "Denpasar-Bali Island", "country": "ID", "lat": -8.7482, "lon": 115.167},
    "DRS": {"name": "Dresden Airport", "city": "Dresden", "country": "DE", "lat": 51.1328, "lon": 13.7672},
    "DRW": {"name": "Darwin International Airport", "city": "Darwin", "country": "AU", "lat": -12.4147, "lon": 130.877},
    "DTM": {"name": "Dortmund Airport", "city": "Dortmund", "country": "DE", "lat": 51.5183, "lon": 7.6122},
    "DTW": {"name": "Detroit Metro Wayne County Airport", "city": "Detroit", "country": "US", "lat": 42.2124, "lon": -83.3534},
    "DUB": {"name": "Dublin Airport", "city": "Dublin", "country": "IE", "lat": 53.4213, "lon": -6.2701},
    "DUD": {"name": "Dunedin Airport", "city": "Dunedin", "country": "NZ", "lat": -45.9281, "lon": 170.198},
    "DUR": {"name": "King Shaka International Airport", "city": "Durban", "country": "ZA", "lat": -29.6144, "lon": 31.1197},
    "DUS": {"name": "Dusseldorf International Airport", "city": "Dusseldorf", "country": "DE", "lat": 51.2895, "lon": 6.7668},
    "DVO": {"name": "Francisco Bangoy International Airport", "city": "Davao City", "country": "PH", "lat": 7.1255, "lon": 125.646},
    "DXB": {"name": "Dubai International Airport", "city": "Dubai", "country": "AE", "lat": 25.2528, "lon": 55.3644},
    "DYU": {"name": "Dushanbe Airport", "city": "Dushanbe", "country": "TJ", "lat": 38.5433, "lon": 68.825},
    "EBB": {"name": "Entebbe International Airport", "city": "Kampala", "country": "UG", "lat": 0.0424, "lon": 32.4435},
    "EBL": {"name": "Erbil International Airport", "city": "Arbil", "country": "IQ", "lat": 36.2376, "lon": 43.9632},
    "ECP": {"name": "Northwest Florida Beaches International Airport", "city": "Panama City", "country": "US", "lat": 30.3582, "lon": -85.7956},
    "EDI": {"name": "Edinburgh Airport", "city": "Edinburgh", "country": "GB", "lat": 55.95, "lon": -3.3725},
    "EIN": {"name": "Eindhoven Airport", "city": "Eindhoven", "country": "NL", "lat": 51.4501, "lon": 5.3745},
    "ELP": {"name": "El Paso International Airport", "city": "El Paso", "country": "US", "lat": 31.8073, "lon": -106.3764},
    "ELS": {"name": "Ben Schoeman Airport", "city": "East London", "country": "ZA", "lat": -33.0356, "lon": 27.8259},
    "EMA": {"name": "East Midlands Airport", "city": "Nottingham", "country": "GB", "lat": 52.8311, "lon": -1.3281},
    "ESB": {"name": "Esenboga International Airport", "city": "Ankara", "country": "TR", "lat": 40.1281, "lon": 32.9951},
    "ETM": {"name": "Ilan and Asaf Ramon Airport", "city": "Eilat", "country": "IS", "lat": 29.7272, "lon": 35.0142},
    "EVN": {"name": "Zvartnots International Airport", "city": "Yerevan", "country": "AM", "lat": 40.1473, "lon": 44.3959},
    "EWR": {"name": "Newark Liberty International Airport", "city": "Newark", "country": "US", "lat": 40.6925, "lon": -74.1687},
    "EZE": {"name": "Ministro Pistarini International Airport", "city": "Ezeiza", "country": "AR", "lat": -34.8222, "lon": -58.5358},
    "FAO": {"name": "Faro Airport", "city": "Faro", "country": "PT", "lat": 37.0144, "lon": -7.9659},
    "FCO": {"name": "Leonardo Da Vinci (Fiumicino) International Airport", "city": "Rome", "country": "IT", "lat": 41.8045, "lon": 12.2508},
    "FEZ": {"name": "Saiss Airport", "city": "Fes", "country": "MA", "lat": 33.9273, "lon": -4.978},
    "FIH": {"name": "Ndjili International Airport", "city": "Kinshasa", "country": "CD", "lat": -4.3857, "lon": 15.4446},
    "FLL": {"name": "Fort Lauderdale/Hollywood International Airport", "city": "Fort Lauderdale", "country": "US", "lat": 26.0717, "lon": -80.1497},
    "FLN": {"name": "Hercilio Luz International Airport", "city": "Florianopolis", "country": "BR", "lat": -27.6703, "lon": -48.5525},
    "FLR": {"name": "Firenze / Peretola Airport", "city": "Firenze", "country": "IT", "lat": 43.81, "lon": 11.2051},
    "FNA": {"name": "Lungi International Airport", "city": "Freetown", "country": "SL", "lat": 8.6164, "lon": -13.1955},
    "FNC": {"name": "Madeira Airport", "city": "Funchal", "country": "PT", "lat": 32.6979, "lon": -16.7745},
    "FOC": {"name": "Fuzhou Changle International Airport", "city": "Fuzhou", "country": "CN", "lat": 25.9351, "lon": 119.663},
    "FOR": {"name": "Pinto Martins International Airport", "city": "Fortaleza", "country": "BR", "lat": -3.7763, "lon": -38.5326},
    "FPO": {"name": "Grand Bahama International Airport", "city": "Freeport", "country": "BS", "lat": 26.5587, "lon": -78.6956},
    "FRA": {"name": "Frankfurt am Main International Airport", "city": "Frankfurt am Main", "country": "DE", "lat": 50.0264, "lon": 8.5431},
    "FUE": {"name": "Fuerteventura Airport", "city": "Fuerteventura Island", "country": "ES", "lat": 28.4527, "lon": -13.8638},
    "FUK": {"name": "Fukuoka Airport", "city": "Fukuoka", "country": "JP", "lat": 33.5859, "lon": 130.451},
    "FUN": {"name": "Funafuti International Airport", "city": "Funafuti", "country": "TV", "lat": -8.525, "lon": 179.196},
    "GBE": {"name": "Sir Seretse Khama International Airport", "city": "Gaborone", "country": "BW", "lat": -24.5552, "lon": 25.9182},
    "GDL": {"name": "Don Miguel Hidalgo Y Costilla International Airport", "city": "Guadalajara", "country": "MX", "lat": 20.5218, "lon": -103.311},
    "GDN": {"name": "Gdańsk Lech Wałęsa Airport", "city": "Gdańsk", "country": "PL", "lat": 54.3776, "lon": 18.4662},
    "GIG": {"name": "Galeao - Antonio Carlos Jobim International Airport", "city": "Rio De Janeiro", "country": "BR", "lat": -22.81, "lon": -43.2506},
    "GLA": {"name": "Glasgow International Airport", "city": "Glasgow", "country": "GB", "lat": 55.8719, "lon": -4.4331},
    "GMP": {"name": "Gimpo International Airport", "city": "Seoul", "country": "KR", "lat": 37.5583, "lon": 126.791},
    "GOI": {"name": "Dabolim Airport", "city": "Dabolim", "country": "IN", "lat": 15.3808, "lon": 73.8314},
    "GOT": {"name": "Gothenburg-Landvetter Airport", "city": "Gothenburg", "country": "SE", "lat": 57.6628, "lon": 12.2798},
    "GRR": {"name": "Gerald R Ford International Airport", "city": "Grand Rapids", "country": "US", "lat": 42.8808, "lon": -85.5228},
    "GRU": {"name": "Guarulhos - Governador Andre Franco Montoro International Airport", "city": "Sao Paulo", "country": "BR", "lat": -23.4356, "lon": -46.4731},
    "GRZ": {"name": "Graz Airport", "city": "Graz", "country": "AT", "lat": 46.9911, "lon": 15.4396},
    "GSP": {"name": "Greenville Spartanburg International Airport", "city": "Greer", "country": "US", "lat": 34.8957, "lon": -82.2189},
    "GUA": {"name": "La Aurora Airport", "city": "Guatemala City", "country": "GT", "lat": 14.5833, "lon": -90.5275},
    "GUM": {"name": "Guam International Airport", "city": "Tamuning", "country": "GU", "lat": 13.484, "lon": 144.7971},
    "GVA": {"name": "Geneva Cointrin International Airport", "city": "Geneva", "country": "CH", "lat": 46.2381, "lon": 6.109},
    "GYD": {"name": "Heydar Aliyev International Airport", "city": "Baku", "country": "AZ", "lat": 40.4675, "lon": 50.0467},
    "GYE": {"name": "Simon Bolivar International Airport", "city": "Guayaquil", "country": "EC", "lat": -2.1574, "lon": -79.8836},
    "HAH": {"name": "Prince Said Ibrahim International Airport", "city": "Moroni", "country": "KM", "lat": -11.5337, "lon": 43.2719},
    "HAJ": {"name": "Hannover Airport", "city": "Hannover", "country": "DE", "lat": 52.4611, "lon": 9.6851},
    "HAK": {"name": "Haikou Meilan International Airport", "city": "Haikou", "country": "CN", "lat": 19.9349, "lon": 110.459},
    "HAM": {"name": "Hamburg Airport", "city": "Hamburg", "country": "DE", "lat": 53.6304, "lon": 9.9882},
    "HAN": {"name": "Noi Bai International Airport", "city": "Hanoi", "country": "VN", "lat": 21.2212, "lon": 105.807},
    "HAV": {"name": "Jose Marti International Airport", "city": "Havana", "country": "CU", "lat": 22.9892, "lon": -82.4091},
    "HBA": {"name": "Hobart International Airport", "city": "Hobart", "country": "AU", "lat": -42.8361, "lon": 147.51},
    "HEA": {"name": "Herat Airport", "city": "", "country": "AF", "lat": 34.21, "lon": 62.2283},
    "HEL": {"name": "Helsinki Vantaa Airport", "city": "Helsinki", "country": "FI", "lat": 60.3172, "lon": 24.9633},
    "HER": {"name": "Heraklion International Nikos Kazantzakis Airport", "city": "Heraklion", "country": "GR", "lat": 35.3397, "lon": 25.1803},
    "HET": {"name": "Baita International Airport", "city": "Hohhot", "country": "CN", "lat": 40.8514, "lon": 111.824},
    "HFE": {"name": "Hefei Xinqiao International Airport", "city": "Hefei", "country": "CN", "lat": 31.9867, "lon": 116.975},
    "HGA": {"name": "Egal International Airport", "city": "Hargeisa", "country": "SO", "lat": 9.5182, "lon": 44.0888},
    "HGH": {"name": "Hangzhou Xiaoshan International Airport", "city": "Hangzhou", "country": "CN", "lat": 30.2295, "lon": 120.434},
    "HIJ": {"name": "Hiroshima Airport", "city": "Hiroshima", "country": "JP", "lat": 34.4361, "lon": 132.919},
    "HIR": {"name": "Honiara International Airport", "city": "Honiara", "country": "SB", "lat": -9.428, "lon": 160.055},
    "HKD": {"name": "Hakodate Airport", "city": "Hakodate", "country": "JP", "lat": 41.77, "lon": 140.822},
    "HKG": {"name": "Chek Lap Kok International Airport", "city": "Hong Kong", "country": "HK", "lat": 22.3089, "lon": 113.915},
    "HKT": {"name": "Phuket International Airport", "city": "Phuket", "country": "TH", "lat": 8.1132, "lon": 98.3169},
    "HLP": {"name": "Halim Perdanakusuma International Airport", "city": "Jakarta", "country": "ID", "lat": -6.2666, "lon": 106.891},
    "HLZ": {"name": "Hamilton International Airport", "city": "Hamilton", "country": "NZ", "lat": -37.8667, "lon": 175.332},
    "HMO": {"name": "General Ignacio P. Garcia International Airport", "city": "Hermosillo", "country": "MX", "lat": 29.0959, "lon": -111.048},
    "HND": {"name": "Tokyo International Airport", "city": "Tokyo", "country": "JP", "lat": 35.5523, "lon": 139.78},
    "HNL": {"name": "Daniel K Inouye International Airport", "city": "Honolulu", "country": "US", "lat": 21.3178, "lon": -157.9203},
    "HOU": {"name": "William P Hobby Airport", "city": "Houston", "country": "US", "lat": 29.6458, "lon": -95.2772},
    "HRB": {"name": "Taiping Airport", "city": "Harbin", "country": "CN", "lat": 45.6234, "lon": 126.25},
    "HRE": {"name": "Harare International Airport", "city": "Harare", "country": "ZW", "lat": -17.9318, "lon": 31.0928},
    "HRG": {"name": "Hurghada International Airport", "city": "Hurghada", "country": "EG", "lat": 27.1783, "lon": 33.7994},
    "HRI": {"name": "Mattala Rajapaksa International Airport", "city": "Hambantota", "country": "LK", "lat": 6.2845, "lon": 81.1242},
    "HTI": {"name": "Hamilton Island Airport", "city": "Hamilton Island", "country": "AU", "lat": -20.3581, "lon": 148.952},
    "HUI": {"name": "Phu Bai Airport", "city": "Hue", "country": "VN", "lat": 16.4015, "lon": 107.703},
    "HYD": {"name": "Rajiv Gandhi International Airport Shamshabad", "city": "Hyderabad", "country": "IN", "lat": 17.2313, "lon": 78.4299},
    "IAD": {"name": "Washington Dulles International Airport", "city": "Washington", "country": "US", "lat": 38.9475, "lon": -77.4599},
    "IAH": {"name": "George Bush Intcntl/Houston Airport", "city": "Houston", "country": "US", "lat": 29.9844, "lon": -95.3414},
    "IBZ": {"name": "Ibiza Airport", "city": "Ibiza", "country": "ES", "lat": 38.8729, "lon": 1.3731},
    "ICN": {"name": "Incheon International Airport", "city": "Seoul", "country": "KR", "lat": 37.4691, "lon": 126.451},
    "IDR": {"name": "Devi Ahilyabai Holkar Airport", "city": "Indore", "country": "IN", "lat": 22.7218, "lon": 75.8011},
    "IEV": {"name": "Kyiv Zhuliany International Airport", "city": "Kyiv", "country": "UA", "lat": 50.4017, "lon": 30.4497},
    "IGR": {"name": "Cataratas Del Iguazu International Airport", "city": "Puerto Iguazu", "country": "AR", "lat": -25.7373, "lon": -54.4734},
    "IKA": {"name": "Imam Khomeini International Airport", "city": "Tehran", "country": "IR", "lat": 35.4161, "lon": 51.1522},
    "ILO": {"name": "Iloilo International Airport", "city": "Iloilo City", "country": "PH", "lat": 10.833, "lon": 122.4934},
    "INC": {"name": "Yinchuan Hedong International Airport", "city": "Yinchuan", "country": "CN", "lat": 38.321, "lon": 106.3898},
    "IND": {"name": "Indianapolis International Airport", "city": "Indianapolis", "country": "US", "lat": 39.7173, "lon": -86.2946},
    "INI": {"name": "Nis Airport", "city": "Nis", "country": "RS", "lat": 43.3373, "lon": 21.8537},
    "INN": {"name": "Innsbruck Airport", "city": "Innsbruck", "country": "AT", "lat": 47.2602, "lon": 11.344},
    "ISB": {"name": "Islamabad International Airport", "city": "Islamabad", "country": "PK", "lat": 33.5491, "lon": 72.8256},
    "IST": {"name": "Istanbul Airport", "city": "Istanbul", "country": "TR", "lat": 41.2753, "lon": 28.752},
    "ITM": {"name": "Osaka International Airport", "city": "Osaka", "country": "JP", "lat": 34.7855, "lon": 135.438},
    "ITO": {"name": "Hilo International Airport", "city": "Hilo", "country": "US", "lat": 19.7203, "lon": -155.0485},
    "IXC": {"name": "Chandigarh Airport", "city": "Chandigarh", "country": "IN", "lat": 30.6735, "lon": 76.7885},
    "IXM": {"name": "Madurai Airport", "city": "Madurai", "country": "IN", "lat": 9.8345, "lon": 78.0934},
    "IXR": {"name": "Birsa Munda Airport", "city": "Ranchi", "country": "IN", "lat": 23.3143, "lon": 85.3217},
    "JAI": {"name": "Jaipur International Airport", "city": "Jaipur", "country": "IN", "lat": 26.8242, "lon": 75.8122},
    "JAX": {"name": "Jacksonville International Airport", "city": "Jacksonville", "country": "US", "lat": 30.494, "lon": -81.6878},
    "JED": {"name": "King Abdulaziz International Airport", "city": "Jeddah", "country": "SA", "lat": 21.6796, "lon": 39.1565},
    "JFK": {"name": "John F Kennedy International Airport", "city": "New York", "country": "US", "lat": 40.6399, "lon": -73.7787},
    "JHB": {"name": "Senai International Airport", "city": "Senai", "country": "MY", "lat": 1.6413, "lon": 103.67},
    "JHG": {"name": "Xishuangbanna Gasa Airport", "city": "Jinghong", "country": "CN", "lat": 21.9739, "lon": 100.76},
    "JIB": {"name": "Djibouti-Ambouli Airport", "city": "Djibouti City", "country": "DJ", "lat": 11.5473, "lon": 43.1595},
    "JJN": {"name": "Quanzhou Airport", "city": "Quanzhou", "country": "CN", "lat": 24.7964, "lon": 118.59},
    "JLR": {"name": "Jabalpur Airport", "city": "", "country": "IN", "lat": 23.1778, "lon": 80.052},
    "JNB": {"name": "O. R. Tambo International Airport", "city": "Johannesburg", "country": "ZA", "lat": -26.1337, "lon": 28.2423},
    "JOG": {"name": "Adi Sutjipto International Airport", "city": "Yogyakarta, Java Island", "country": "ID", "lat": -7.7882, "lon": 110.432},
    "JRO": {"name": "Kilimanjaro International Airport", "city": "Arusha", "country": "TZ", "lat": -3.4294, "lon": 37.0745},
    "JTR": {"name": "Santorini Airport", "city": "Santorini Island", "country": "GR", "lat": 36.3992, "lon": 25.4793},
    "JUB": {"name": "Juba Airport", "city": "Juba", "country": "SS", "lat": 4.872, "lon": 31.6011},
    "KAN": {"name": "Mallam Aminu International Airport", "city": "Kano", "country": "NG", "lat": 12.0476, "lon": 8.5246},
    "KBL": {"name": "Kabul International Airport", "city": "Kabul", "country": "AF", "lat": 34.5659, "lon": 69.2123},
    "KBP": {"name": "Boryspil International Airport", "city": "Kyiv", "country": "UA", "lat": 50.345, "lon": 30.8947},
    "KBR": {"name": "Sultan Ismail Petra Airport", "city": "Kota Baharu", "country": "MY", "lat": 6.1669, "lon": 102.293},
    "KBV": {"name": "Krabi Airport", "city": "Krabi", "country": "TH", "lat": 8.0991, "lon": 98.9862},
    "KCH": {"name": "Kuching International Airport", "city": "Kuching", "country": "MY", "lat": 1.4847, "lon": 110.347},
    "KCZ": {"name": "Kochi Ryoma Airport", "city": "Nankoku", "country": "JP", "lat": 33.5461, "lon": 133.669},
    "KEF": {"name": "Keflavik International Airport", "city": "Reykjavik", "country": "IS", "lat": 63.985, "lon": -22.6056},
    "KER": {"name": "Kerman Airport", "city": "Kerman", "country": "IR", "lat": 30.2744, "lon": 56.9511},
    "KGD": {"name": "Khrabrovo Airport", "city": "Kaliningrad", "country": "RU", "lat": 54.89, "lon": 20.5926},
    "KGI": {"name": "Kalgoorlie-Boulder Airport", "city": "Kalgoorlie", "country": "AU", "lat": -30.7894, "lon": 121.4617},
    "KGL": {"name": "Kigali International Airport", "city": "Kigali", "country": "RW", "lat": -1.9686, "lon": 30.1395},
    "KGS": {"name": "Kos Airport", "city": "Kos Island", "country": "GR", "lat": 36.7933, "lon": 27.0917},
    "KHH": {"name": "Kaohsiung International Airport", "city": "Kaohsiung City", "country": "TW", "lat": 22.5771, "lon": 120.35},
    "KHI": {"name": "Jinnah International Airport", "city": "Karachi", "country": "PK", "lat": 24.9065, "lon": 67.1608},
    "KIN": {"name": "Norman Manley International Airport", "city": "Kingston", "country": "JM", "lat": 17.9357, "lon": -76.7875},
    "KIR": {"name": "Kerry Airport", "city": "Killarney", "country": "IE", "lat": 52.1809, "lon": -9.5238},
    "KIS": {"name": "Kisumu Airport", "city": "Kisumu", "country": "KE", "lat": -0.0861, "lon": 34.7289},
    "KIX": {"name": "Kansai International Airport", "city": "Osaka", "country": "JP", "lat": 34.4273, "lon": 135.244},
    "KJA": {"name": "Yemelyanovo Airport", "city": "Krasnoyarsk", "country": "RU", "lat": 56.1729, "lon": 92.4933},
    "KLO": {"name": "Kalibo International Airport", "city": "Kalibo", "country": "PH", "lat": 11.6794, "lon": 122.376},
    "KMG": {"name": "Kunming Wujiaba International Airport", "city": "Kunming", "country": "CN", "lat": 24.9924, "lon": 102.744},
    "KMI": {"name": "Miyazaki Airport", "city": "Miyazaki", "country": "JP", "lat": 31.8772, "lon": 131.449},
    "KMJ": {"name": "Kumamoto Airport", "city": "Kumamoto", "country": "JP", "lat": 32.8373, "lon": 130.855},
    "KMS": {"name": "Kumasi Airport", "city": "Kumasi", "country": "GH", "lat": 6.7146, "lon": -1.5908},
    "KNO": {"name": "Polonia International Airport", "city": "Medan, Sumatra Island", "country": "ID", "lat": 3.5581, "lon": 98.6717},
    "KOA": {"name": "Ellison Onizuka Kona International At Keahole Airport", "city": "Kailua-Kona", "country": "US", "lat": 19.7388, "lon": -156.0456},
    "KOJ": {"name": "Kagoshima Airport", "city": "Kagoshima", "country": "JP", "lat": 31.8034, "lon": 130.719},
    "KRK": {"name": "John Paul II International Airport Kraków-Balice Airport", "city": "Kraków", "country": "PL", "lat": 50.0777, "lon": 19.7848},
    "KRT": {"name": "Khartoum International Airport", "city": "Khartoum", "country": "SD", "lat": 15.5903, "lon": 32.553},
    "KSC": {"name": "Kosice Airport", "city": "Kosice", "country": "SK", "lat": 48.6631, "lon": 21.2411},
    "KTM": {"name": "Tribhuvan International Airport", "city": "Kathmandu", "country": "NP", "lat": 27.6966, "lon": 85.3591},
    "KTW": {"name": "Katowice International Airport", "city": "Katowice", "country": "PL", "lat": 50.4743, "lon": 19.08},
    "KUA": {"name": "Kuantan Airport", "city": "Kuantan", "country": "MY", "lat": 3.7754, "lon": 103.209},
    "KUL": {"name": "Kuala Lumpur International Airport", "city": "Kuala Lumpur", "country": "MY", "lat": 2.7456, "lon": 101.71},
    "KUN": {"name": "Kaunas International Airport", "city": "Kaunas", "country": "LT", "lat": 54.9639, "lon": 24.0848},
    "KWE": {"name": "Longdongbao Airport", "city": "Guiyang", "country": "CN", "lat": 26.5385, "lon": 106.801},
    "KWI": {"name": "Kuwait International Airport", "city": "Kuwait City", "country": "KW", "lat": 29.2268, "lon": 47.98},
    "KWJ": {"name": "Gwangju Airport", "city": "Gwangju", "country": "KR", "lat": 35.1264, "lon": 126.809},
    "KWL": {"name": "Guilin Liangjiang International Airport", "city": "Guilin City", "country": "CN", "lat": 25.2181, "lon": 110.039},
    "KZN": {"name": "Kazan International Airport", "city": "Kazan", "country": "RU", "lat": 55.6062, "lon": 49.2787},
    "LAD": {"name": "Quatro De Fevereiro Airport", "city": "Luanda", "country": "AO", "lat": -8.8584, "lon": 13.2312},
    "LAE": {"name": "Lae Nadzab Airport", "city": "Nadzab", "country": "PG", "lat": -6.5698, "lon": 146.726},
    "LAS": {"name": "Harry Reid International Airport", "city": "Las Vegas", "country": "US", "lat": 36.0803, "lon": -115.1524},
    "LAX": {"name": "Los Angeles International Airport", "city": "Los Angeles", "country": "US", "lat": 33.9425, "lon": -118.408},
    "LBV": {"name": "Leon M Ba Airport", "city": "Libreville", "country": "GA", "lat": 0.4586, "lon": 9.4123},
    "LCA": {"name": "Larnaca International Airport", "city": "Larnarca", "country": "CY", "lat": 34.8751, "lon": 33.6249},
    "LCG": {"name": "A Coruna Airport", "city": "Culleredo", "country": "ES", "lat": 43.3021, "lon": -8.3773},
    "LCY": {"name": "London City Airport", "city": "London", "country": "GB", "lat": 51.5053, "lon": 0.0553},
    "LED": {"name": "Pulkovo Airport", "city": "St. Petersburg", "country": "RU", "lat": 59.8003, "lon": 30.2625},
    "LEJ": {"name": "Leipzig Halle Airport", "city": "Leipzig", "country": "DE", "lat": 51.4324, "lon": 12.2416},
    "LFW": {"name": "Lome-Tokoin Airport", "city": "Lome", "country": "TG", "lat": 6.1656, "lon": 1.2545},
    "LGA": {"name": "Laguardia Airport", "city": "New York", "country": "US", "lat": 40.7772, "lon": -73.8726},
    "LGB": {"name": "Long Beach (Daugherty Field) Airport", "city": "Long Beach", "country": "US", "lat": 33.8179, "lon": -118.1519},
    "LGK": {"name": "Langkawi International Airport", "city": "Langkawi", "country": "MY", "lat": 6.3297, "lon": 99.7287},
    "LGW": {"name": "London Gatwick Airport", "city": "London", "country": "GB", "lat": 51.1481, "lon": -0.1903},
    "LHE": {"name": "Alama Iqbal International Airport", "city": "Lahore", "country": "PK", "lat": 31.5216, "lon": 74.4036},
    "LHR": {"name": "London Heathrow Airport", "city": "London", "country": "GB", "lat": 51.4706, "lon": -0.4619},
    "LHW": {"name": "Lanzhou Zhongchuan Airport", "city": "Lanzhou", "country": "CN", "lat": 36.5152, "lon": 103.62},
    "LIH": {"name": "Lihue Airport", "city": "Lihue", "country": "US", "lat": 21.976, "lon": -159.339},
    "LIL": {"name": "Lille-Lesquin Airport", "city": "Lille/Lesquin", "country": "FR", "lat": 50.5619, "lon": 3.0894},
    "LIM": {"name": "Jorge Chavez International Airport", "city": "Lima", "country": "PE", "lat": -12.0219, "lon": -77.1143},
    "LIN": {"name": "Linate Airport", "city": "Milan", "country": "IT", "lat": 45.4451, "lon": 9.2767},
    "LIS": {"name": "Lisbon Portela Airport", "city": "Lisbon", "country": "PT", "lat": 38.7813, "lon": -9.1359},
    "LJG": {"name": "Lijiang Airport", "city": "Lijiang", "country": "CN", "lat": 26.68, "lon": 100.246},
    "LJU": {"name": "Ljubljana Joze Pucnik Airport", "city": "Ljubljana", "country": "SI", "lat": 46.2237, "lon": 14.4576},
    "LKO": {"name": "Chaudhary Charan Singh International Airport", "city": "Lucknow", "country": "IN", "lat": 26.7606, "lon": 80.8893},
    "LOS": {"name": "Murtala Muhammed International Airport", "city": "Lagos", "country": "NG", "lat": 6.5774, "lon": 3.3212},
    "LPA": {"name": "Gran Canaria Airport", "city": "Gran Canaria Island", "country": "ES", "lat": 27.9319, "lon": -15.3866},
    "LPB": {"name": "El Alto International Airport", "city": "La Paz / El Alto", "country": "BO", "lat": -16.5133, "lon": -68.1923},
    "LPL": {"name": "Liverpool John Lennon Airport", "city": "Liverpool", "country": "GB", "lat": 53.3336, "lon": -2.8497},
    "LPQ": {"name": "Luang Phabang International Airport", "city": "Luang Phabang", "country": "LA", "lat": 19.8973, "lon": 102.161},
    "LST": {"name": "Launceston Airport", "city": "Launceston", "country": "AU", "lat": -41.5453, "lon": 147.214},
    "LTN": {"name": "London Luton Airport", "city": "London", "country": "GB", "lat": 51.8747, "lon": -0.3683},
    "LUN": {"name": "Kenneth Kaunda International Airport", "city": "Lusaka", "country": "ZM", "lat": -15.3308, "lon": 28.4526},
    "LUX": {"name": "Luxembourg-Findel International Airport", "city": "Luxembourg", "country": "LU", "lat": 49.3724, "lon": 6.1216},
    "LWO": {"name": "Lviv International Airport", "city": "Lviv", "country": "UA", "lat": 49.8125, "lon": 23.9561},
    "LXR": {"name": "Luxor International Airport", "city": "Luxor", "country": "EG", "lat": 25.671, "lon": 32.7066},
    "LYS": {"name": "Lyon Saint-Exupery Airport", "city": "Lyon", "country": "FR", "lat": 45.7264, "lon": 5.0908},
    "MAA": {"name": "Chennai International Airport", "city": "Chennai", "country": "IN", "lat": 12.99, "lon": 80.1693},
    "MAD": {"name": "Madrid Barajas International Airport", "city": "Madrid", "country": "ES", "lat": 40.4936, "lon": -3.5668},
    "MAJ": {"name": "Amata Kabua International Airport", "city": "Majuro Atoll", "country": "MH", "lat": 7.065, "lon": 171.272},
    "MAN": {"name": "Manchester Airport", "city": "Manchester", "country": "GB", "lat": 53.3537, "lon": -2.275},
    "MAO": {"name": "Eduardo Gomes International Airport", "city": "Manaus", "country": "BR", "lat": -3.0386, "lon": -60.0497},
    "MAR": {"name": "La Chinita International Airport", "city": "Maracaibo", "country": "VE", "lat": 10.5582, "lon": -71.7279},
    "MBA": {"name": "Mombasa Moi International Airport", "city": "Mombasa", "country": "KE", "lat": -4.0348, "lon": 39.5942},
    "MBJ": {"name": "Sangster International Airport", "city": "Montego Bay", "country": "JM", "lat": 18.5037, "lon": -77.9134},
    "MCI": {"name": "Kansas City International Airport", "city": "Kansas City", "country": "US", "lat": 39.2976, "lon": -94.7139},
    "MCO": {"name": "Orlando International Airport", "city": "Orlando", "country": "US", "lat": 28.4294, "lon": -81.309},
    "MCT": {"name": "Muscat International Airport", "city": "Muscat", "country": "OM", "lat": 23.5933, "lon": 58.2844},
    "MCY": {"name": "Sunshine Coast Airport", "city": "Maroochydore", "country": "AU", "lat": -26.6033, "lon": 153.091},
    "MDE": {"name": "Jose Maria Cordova International Airport", "city": "Rionegro", "country": "CO", "lat": 6.1645, "lon": -75.4231},
    "MDL": {"name": "Mandalay International Airport", "city": "Mandalay", "country": "MM", "lat": 21.7022, "lon": 95.9779},
    "MDW": {"name": "Chicago Midway International Airport", "city": "Chicago", "country": "US", "lat": 41.7856, "lon": -87.7527},
    "MDZ": {"name": "El Plumerillo Airport", "city": "Mendoza", "country": "AR", "lat": -32.8317, "lon": -68.7929},
    "MED": {"name": "Prince Mohammad Bin Abdulaziz Airport", "city": "Medina", "country": "SA", "lat": 24.5534, "lon": 39.7051},
    "MEL": {"name": "Melbourne International Airport", "city": "Melbourne", "country": "AU", "lat": -37.6733, "lon": 144.843},
    "MEM": {"name": "Frederick W Smith International Airport", "city": "Memphis", "country": "US", "lat": 35.0424, "lon": -89.9767},
    "MEX": {"name": "Licenciado Benito Juarez International Airport", "city": "Mexico City", "country": "MX", "lat": 19.4363, "lon": -99.0721},
    "MFM": {"name": "Macau International Airport", "city": "Taipa", "country": "MO", "lat": 22.1496, "lon": 113.592},
    "MGA": {"name": "Augusto C. Sandino (Managua) International Airport", "city": "Managua", "country": "NI", "lat": 12.1415, "lon": -86.1682},
    "MHD": {"name": "Mashhad International Airport", "city": "Mashhad", "country": "IR", "lat": 36.2352, "lon": 59.641},
    "MIA": {"name": "Miami International Airport", "city": "Miami", "country": "US", "lat": 25.7954, "lon": -80.2901},
    "MID": {"name": "Licenciado Manuel Crescencio Rejon Int Airport", "city": "Merida", "country": "MX", "lat": 20.937, "lon": -89.6577},
    "MJN": {"name": "Amborovy Airport", "city": "", "country": "MG", "lat": -15.6668, "lon": 46.3512},
    "MJT": {"name": "Mytilene International Airport", "city": "Mytilene", "country": "GR", "lat": 39.0567, "lon": 26.5983},
    "MKE": {"name": "General Mitchell International Airport", "city": "Milwaukee", "country": "US", "lat": 42.9469, "lon": -87.8971},
    "MKY": {"name": "Mackay Airport", "city": "Mackay", "country": "AU", "lat": -21.1717, "lon": 149.18},
    "MLA": {"name": "Luqa Airport", "city": "Luqa", "country": "MT", "lat": 35.8575, "lon": 14.4775},
    "MMX": {"name": "Malmo Sturup Airport", "city": "Malmo", "country": "SE", "lat": 55.5363, "lon": 13.3762},
    "MNL": {"name": "Ninoy Aquino International Airport", "city": "Manila", "country": "PH", "lat": 14.5086, "lon": 121.02},
    "MPL": {"name": "Montpellier-Mediterranee Airport", "city": "Montpellier/Mediterranee", "country": "FR", "lat": 43.5762, "lon": 3.963},
    "MPM": {"name": "Maputo Airport", "city": "Maputo", "country": "MZ", "lat": -25.9208, "lon": 32.5726},
    "MRS": {"name": "Marseille Provence Airport", "city": "Marseille", "country": "FR", "lat": 43.4393, "lon": 5.2214},
    "MRU": {"name": "Sir Seewoosagur Ramgoolam International Airport", "city": "Port Louis", "country": "MU", "lat": -20.4302, "lon": 57.6836},
    "MSP": {"name": "Minneapolis-St Paul International/Wold-Chamberlain Airport", "city": "Minneapolis", "country": "US", "lat": 44.882, "lon": -93.2218},
    "MSQ": {"name": "Minsk International Airport", "city": "Minsk", "country": "BY", "lat": 53.8825, "lon": 28.0307},
    "MST": {"name": "Maastricht Aachen Airport", "city": "Maastricht", "country": "NL", "lat": 50.9117, "lon": 5.7701},
    "MSY": {"name": "Louis Armstrong New Orleans International Airport", "city": "New Orleans", "country": "US", "lat": 29.9933, "lon": -90.259},
    "MTY": {"name": "General Mariano Escobedo International Airport", "city": "Monterrey", "country": "MX", "lat": 25.7785, "lon": -100.107},
    "MUC": {"name": "Munich International Airport", "city": "Munich", "country": "DE", "lat": 48.3538, "lon": 11.7861},
    "MUX": {"name": "Multan International Airport", "city": "Multan", "country": "PK", "lat": 30.2032, "lon": 71.4191},
    "MVD": {"name": "Carrasco International /General C L Berisso Airport", "city": "Montevideo", "country": "UY", "lat": -34.8384, "lon": -56.0308},
    "MXP": {"name": "Malpensa International Airport", "city": "Milan", "country": "IT", "lat": 45.6306, "lon": 8.7281},
    "MYJ": {"name": "Matsuyama Airport", "city": "Matsuyama", "country": "JP", "lat": 33.8272, "lon": 132.7},
    "NAG": {"name": "Dr. Babasaheb Ambedkar International Airport", "city": "Naqpur", "country": "IN", "lat": 21.0922, "lon": 79.0472},
    "NAN": {"name": "Nadi International Airport", "city": "Nadi", "country": "FJ", "lat": -17.7554, "lon": 177.443},
    "NAP": {"name": "Napoli / Capodichino International Airport", "city": "Napoli", "country": "IT", "lat": 40.886, "lon": 14.2908},
    "NAS": {"name": "Lynden Pindling International Airport", "city": "Nassau", "country": "BS", "lat": 25.039, "lon": -77.4662},
    "NBO": {"name": "Jomo Kenyatta International Airport", "city": "Nairobi", "country": "KE", "lat": -1.3192, "lon": 36.9278},
    "NCE": {"name": "Nice-Cote d'Azur Airport", "city": "Nice", "country": "FR", "lat": 43.6584, "lon": 7.2159},
    "NCL": {"name": "Newcastle Airport", "city": "Newcastle", "country": "GB", "lat": 55.0375, "lon": -1.6917},
    "NDJ": {"name": "N'Djamena International Airport", "city": "N'Djamena", "country": "TD", "lat": 12.1337, "lon": 15.034},
    "NDR": {"name": "Nador International Airport", "city": "Nador", "country": "MA", "lat": 34.9888, "lon": -3.0282},
    "NGB": {"name": "Ningbo Lishe International Airport", "city": "Ningbo", "country": "CN", "lat": 29.8267, "lon": 121.462},
    "NGO": {"name": "Chubu Centrair International Airport", "city": "Tokoname", "country": "JP", "lat": 34.8584, "lon": 136.805},
    "NGS": {"name": "Nagasaki Airport", "city": "Nagasaki", "country": "JP", "lat": 32.9169, "lon": 129.914},
    "NIM": {"name": "Diori Hamani International Airport", "city": "Niamey", "country": "NE", "lat": 13.4815, "lon": 2.1836},
    "NJF": {"name": "Al Najaf International Airport", "city": "Najaf", "country": "IQ", "lat": 31.9897, "lon": 44.4042},
    "NKG": {"name": "Nanjing Lukou Airport", "city": "Nanjing", "country": "CN", "lat": 31.742, "lon": 118.862},
    "NNG": {"name": "Nanning Wuxu Airport", "city": "Nanning", "country": "CN", "lat": 22.6083, "lon": 108.172},
    "NOC": {"name": "Ireland West Knock Airport", "city": "Charleston", "country": "IE", "lat": 53.9103, "lon": -8.8185},
    "NOU": {"name": "La Tontouta International Airport", "city": "Noumea", "country": "NC", "lat": -22.0146, "lon": 166.213},
    "NPL": {"name": "New Plymouth Airport", "city": "New Plymouth", "country": "NZ", "lat": -39.0086, "lon": 174.179},
    "NQZ": {"name": "Nursultan Nazarbayev International Airport", "city": "Astana", "country": "KZ", "lat": 51.0222, "lon": 71.4669},
    "NRT": {"name": "Narita International Airport", "city": "Tokyo", "country": "JP", "lat": 35.7647, "lon": 140.386},
    "NSN": {"name": "Nelson Airport", "city": "Nelson", "country": "NZ", "lat": -41.2983, "lon": 173.221},
    "NTE": {"name": "Nantes Atlantique Airport", "city": "Nantes", "country": "FR", "lat": 47.1532, "lon": -1.6107},
    "NTL": {"name": "Newcastle Airport", "city": "Williamtown", "country": "AU", "lat": -32.795, "lon": 151.834},
    "NUE": {"name": "Nuremberg Airport", "city": "Nuremberg", "country": "DE", "lat": 49.4987, "lon": 11.0669},
    "NUR": {"name": "Nullabor Motel Airport", "city": "", "country": "AU", "lat": -31.4417, "lon": 130.902},
    "NYU": {"name": "Bagan Airport", "city": "Nyaung U", "country": "MM", "lat": 21.1788, "lon": 94.9302},
    "OAK": {"name": "Oakland San Francisco Bay Airport", "city": "Oakland", "country": "US", "lat": 37.7213, "lon": -122.2212},
    "ODS": {"name": "Odesa International Airport", "city": "Odesa", "country": "UA", "lat": 46.4268, "lon": 30.6765},
    "OGG": {"name": "Kahului Airport", "city": "Kahului", "country": "US", "lat": 20.8986, "lon": -156.4305},
    "OKA": {"name": "Naha Airport", "city": "Naha", "country": "JP", "lat": 26.1958, "lon": 127.646},
    "OKC": {"name": "Okc Will Rogers International Airport", "city": "Oklahoma City", "country": "US", "lat": 35.3931, "lon": -97.6008},
    "OMA": {"name": "Eppley Airfield", "city": "Omaha", "country": "US", "lat": 41.3032, "lon": -95.8941},
    "ONT": {"name": "Ontario International Airport", "city": "Ontario", "country": "US", "lat": 34.056, "lon": -117.6012},
    "OOL": {"name": "Gold Coast Airport", "city": "Gold Coast", "country": "AU", "lat": -28.1644, "lon": 153.505},
    "OPO": {"name": "Francisco de Sá Carneiro Airport", "city": "Porto", "country": "PT", "lat": 41.2481, "lon": -8.6814},
    "ORD": {"name": "Chicago O'Hare International Airport", "city": "Chicago", "country": "US", "lat": 41.9769, "lon": -87.9082},
    "ORF": {"name": "Norfolk International Airport", "city": "Norfolk", "country": "US", "lat": 36.8946, "lon": -76.2012},
    "ORK": {"name": "Cork Airport", "city": "Cork", "country": "IE", "lat": 51.8413, "lon": -8.4911},
    "ORN": {"name": "Es Senia Airport", "city": "Oran", "country": "DZ", "lat": 35.6239, "lon": -0.6212},
    "ORY": {"name": "Paris-Orly Airport", "city": "Paris", "country": "FR", "lat": 48.7253, "lon": 2.3594},
    "OSL": {"name": "Oslo Gardermoen Airport", "city": "Oslo", "country": "NO", "lat": 60.1939, "lon": 11.1004},
    "OTP": {"name": "Henri Coanda International Airport", "city": "Bucharest", "country": "RO", "lat": 44.5722, "lon": 26.1022},
    "OUA": {"name": "Ouagadougou Airport", "city": "Ouagadougou", "country": "BF", "lat": 12.3532, "lon": -1.5124},
    "OUD": {"name": "Angads Airport", "city": "Oujda", "country": "MA", "lat": 34.7872, "lon": -1.924},
    "OUL": {"name": "Oulu Airport", "city": "Oulu / Oulunsalo", "country": "FI", "lat": 64.9301, "lon": 25.3546},
    "OVB": {"name": "Tolmachevo Airport", "city": "Novosibirsk", "country": "RU", "lat": 55.0126, "lon": 82.6507},
    "PAT": {"name": "Lok Nayak Jayaprakash Airport", "city": "Patna", "country": "IN", "lat": 25.5913, "lon": 85.088},
    "PBH": {"name": "Paro Airport", "city": "Paro", "country": "BT", "lat": 27.4032, "lon": 89.4246},
    "PBI": {"name": "Palm Beach International Airport", "city": "West Palm Beach", "country": "US", "lat": 26.6832, "lon": -80.0956},
    "PDG": {"name": "Minangkabau Airport", "city": "Ketaping/Padang, Sumatra Island", "country": "ID", "lat": -0.7869, "lon": 100.281},
    "PDL": {"name": "João Paulo II Airport", "city": "Ponta Delgada", "country": "PT", "lat": 37.7412, "lon": -25.6979},
    "PDX": {"name": "Portland International Airport", "city": "Portland", "country": "US", "lat": 45.5887, "lon": -122.5969},
    "PEK": {"name": "Beijing Capital International Airport", "city": "Beijing", "country": "CN", "lat": 40.0801, "lon": 116.585},
    "PEN": {"name": "Penang International Airport", "city": "Penang", "country": "MY", "lat": 5.2971, "lon": 100.277},
    "PER": {"name": "Perth International Airport", "city": "Perth", "country": "AU", "lat": -31.9403, "lon": 115.967},
    "PEW": {"name": "Peshawar International Airport", "city": "Peshawar", "country": "PK", "lat": 33.9939, "lon": 71.5146},
    "PFO": {"name": "Paphos International Airport", "city": "Paphos", "country": "CY", "lat": 34.718, "lon": 32.4857},
    "PHC": {"name": "Port Harcourt International Airport", "city": "Port Harcourt", "country": "NG", "lat": 5.0155, "lon": 6.9496},
    "PHE": {"name": "Port Hedland International Airport", "city": "Port Hedland", "country": "AU", "lat": -20.3778, "lon": 118.626},
    "PHL": {"name": "Philadelphia International Airport", "city": "Philadelphia", "country": "US", "lat": 39.8721, "lon": -75.2407},
    "PHX": {"name": "Phoenix Sky Harbor International Airport", "city": "Phoenix", "country": "US", "lat": 33.4343, "lon": -112.0116},
    "PIT": {"name": "Pittsburgh International Airport", "city": "Pittsburgh", "country": "US", "lat": 40.4914, "lon": -80.2327},
    "PKX": {"name": "Beijing Daxing International Airport", "city": "Beijing", "country": "CN", "lat": 39.5, "lon": 116.4},
    "PKZ": {"name": "Pakse International Airport", "city": "Pakse", "country": "LA", "lat": 15.1321, "lon": 105.781},
    "PLM": {"name": "Sultan Mahmud Badaruddin Ii Airport", "city": "Palembang, Sumatra Island", "country": "ID", "lat": -2.8982, "lon": 104.7},
    "PLQ": {"name": "Palanga International Airport", "city": "Palanga", "country": "LT", "lat": 55.9732, "lon": 21.0939},
    "PLZ": {"name": "Port Elizabeth Airport", "city": "Port Elizabeth", "country": "ZA", "lat": -33.9849, "lon": 25.6173},
    "PMI": {"name": "Palma De Mallorca Airport", "city": "Palma De Mallorca", "country": "ES", "lat": 39.5517, "lon": 2.7388},
    "PMO": {"name": "Palermo / Punta Raisi Airport", "city": "Palermo", "country": "IT", "lat": 38.176, "lon": 13.091},
    "PNK": {"name": "Supadio Airport", "city": "Pontianak, Borneo Island", "country": "ID", "lat": -0.1507, "lon": 109.404},
    "PNQ": {"name": "Pune Airport", "city": "Pune", "country": "IN", "lat": 18.5821, "lon": 73.9197},
    "POA": {"name": "Salgado Filho Airport", "city": "Porto Alegre", "country": "BR", "lat": -29.9944, "lon": -51.1714},
    "POM": {"name": "Port Moresby Jacksons International Airport", "city": "Port Moresby", "country": "PG", "lat": -9.4434, "lon": 147.22},
    "POS": {"name": "Piarco International Airport", "city": "Port of Spain", "country": "TT", "lat": 10.5954, "lon": -61.3372},
    "POZ": {"name": "Poznań-Ławica Airport", "city": "Poznań", "country": "PL", "lat": 52.421, "lon": 16.8263},
    "PPP": {"name": "Proserpine Whitsunday Coast Airport", "city": "Proserpine", "country": "AU", "lat": -20.495, "lon": 148.552},
    "PPS": {"name": "Puerto Princesa Airport", "city": "Puerto Princesa City", "country": "PH", "lat": 9.7421, "lon": 118.759},
    "PPT": {"name": "Faa'a International Airport", "city": "Papeete", "country": "PF", "lat": -17.5537, "lon": -149.607},
    "PQC": {"name": "Phu Quoc Airport", "city": "Duong Dong", "country": "VN", "lat": 10.227, "lon": 103.967},
    "PRG": {"name": "Václav Havel Airport", "city": "Prague", "country": "CZ", "lat": 50.1008, "lon": 14.26},
    "PSA": {"name": "Pisa / San Giusto - Galileo Galilei International Airport", "city": "Pisa", "country": "IT", "lat": 43.6839, "lon": 10.3927},
    "PTY": {"name": "Tocumen International Airport", "city": "Tocumen", "country": "PA", "lat": 9.0714, "lon": -79.3835},
    "PUJ": {"name": "Punta Cana International Airport", "city": "Punta Cana", "country": "DO", "lat": 18.5674, "lon": -68.3634},
    "PUS": {"name": "Gimhae International Airport", "city": "Busan", "country": "KR", "lat": 35.1795, "lon": 128.938},
    "PVD": {"name": "Rhode Island Tf Green International Airport", "city": "Providence", "country": "US", "lat": 41.7223, "lon": -71.4277},
    "PVG": {"name": "Shanghai Pudong International Airport", "city": "Shanghai", "country": "CN", "lat": 31.1434, "lon": 121.805},
    "PVR": {"name": "Licenciado Gustavo Diaz Ordaz International Airport", "city": "Puerto Vallarta", "country": "MX", "lat": 20.6801, "lon": -105.254},
    "PWM": {"name": "Portland International Jetport Airport", "city": "Portland", "country": "US", "lat": 43.6456, "lon": -70.3086},
    "RAI": {"name": "Praia International Airport", "city": "Praia", "country": "CV", "lat": 14.9245, "lon": -23.4935},
    "RAK": {"name": "Menara Airport", "city": "Marrakech", "country": "MA", "lat": 31.6069, "lon": -8.0363},
    "RAR": {"name": "Rarotonga International Airport", "city": "Avarua", "country": "CK", "lat": -21.2027, "lon": -159.806},
    "RBA": {"name": "Rabat-Sale Airport", "city": "Rabat", "country": "MA", "lat": 34.0515, "lon": -6.7515},
    "RDU": {"name": "Raleigh-Durham International Airport", "city": "Raleigh/Durham", "country": "US", "lat": 35.8776, "lon": -78.7875},
    "REC": {"name": "Guararapes - Gilberto Freyre International Airport", "city": "Recife", "country": "BR", "lat": -8.1265, "lon": -34.9236},
    "RGN": {"name": "Yangon International Airport", "city": "Yangon", "country": "MM", "lat": 16.9073, "lon": 96.1332},
    "RHO": {"name": "Diagoras Airport", "city": "Rodes Island", "country": "GR", "lat": 36.4054, "lon": 28.0862},
    "RIC": {"name": "Richmond International Airport", "city": "Richmond", "country": "US", "lat": 37.5052, "lon": -77.3197},
    "RIX": {"name": "Riga International Airport", "city": "Riga", "country": "LV", "lat": 56.9236, "lon": 23.9711},
    "RMQ": {"name": "Taichung Ching Chuang Kang Airport", "city": "Taichung City", "country": "TW", "lat": 24.2647, "lon": 120.621},
    "RNO": {"name": "Reno/Tahoe International Airport", "city": "Reno", "country": "US", "lat": 39.4991, "lon": -119.7681},
    "ROB": {"name": "Roberts International Airport", "city": "Monrovia", "country": "LR", "lat": 6.2338, "lon": -10.3623},
    "ROC": {"name": "Frederick Douglass/Greater Rochester International Airport", "city": "Rochester", "country": "US", "lat": 43.1191, "lon": -77.6719},
    "ROK": {"name": "Rockhampton Airport", "city": "Rockhampton", "country": "AU", "lat": -23.3819, "lon": 150.475},
    "ROT": {"name": "Rotorua Regional Airport", "city": "Rotorua", "country": "NZ", "lat": -38.1092, "lon": 176.317},
    "ROV": {"name": "Platov International Airport", "city": "Rostov-on-Don", "country": "RU", "lat": 47.5008, "lon": 39.9336},
    "RPR": {"name": "Raipur Airport", "city": "Raipur", "country": "IN", "lat": 21.1804, "lon": 81.7388},
    "RSU": {"name": "Yeosu Airport", "city": "Yeosu", "country": "KR", "lat": 34.8423, "lon": 127.617},
    "RSW": {"name": "Southwest Florida International Airport", "city": "Fort Myers", "country": "US", "lat": 26.5362, "lon": -81.7552},
    "RTM": {"name": "Rotterdam Airport", "city": "Rotterdam", "country": "NL", "lat": 51.9569, "lon": 4.4372},
    "RUH": {"name": "King Khaled International Airport", "city": "Riyadh", "country": "SA", "lat": 24.9576, "lon": 46.6988},
    "RUN": {"name": "Roland Garros Airport", "city": "St Denis", "country": "RE", "lat": -20.8871, "lon": 55.5103},
    "SAH": {"name": "Sana'a International Airport", "city": "Sana'a", "country": "YE", "lat": 15.4763, "lon": 44.2197},
    "SAL": {"name": "El Salvador International Airport", "city": "Santa Clara", "country": "SV", "lat": 13.4409, "lon": -89.0557},
    "SAN": {"name": "San Diego International Airport", "city": "San Diego", "country": "US", "lat": 32.7336, "lon": -117.1897},
    "SAT": {"name": "San Antonio International Airport", "city": "San Antonio", "country": "US", "lat": 29.534, "lon": -98.4691},
    "SAW": {"name": "Sabiha Gokcen International Airport", "city": "Istanbul", "country": "TR", "lat": 40.8986, "lon": 29.3092},
    "SCL": {"name": "Comodoro Arturo Merino Benitez International Airport", "city": "Santiago", "country": "CL", "lat": -33.393, "lon": -70.7858},
    "SCO": {"name": "Aktau International Airport", "city": "Aktau", "country": "KZ", "lat": 43.8601, "lon": 51.092},
    "SCQ": {"name": "Santiago de Compostela Airport", "city": "Santiago de Compostela", "country": "ES", "lat": 42.8963, "lon": -8.4151},
    "SDF": {"name": "Louisville Muhammad Ali International Airport", "city": "Louisville", "country": "US", "lat": 38.1741, "lon": -85.7365},
    "SDJ": {"name": "Sendai Airport", "city": "Sendai", "country": "JP", "lat": 38.1397, "lon": 140.917},
    "SDQ": {"name": "Las Americas International Airport", "city": "Santo Domingo", "country": "DO", "lat": 18.4297, "lon": -69.6689},
    "SEA": {"name": "Seattle-Tacoma International Airport", "city": "Seattle", "country": "US", "lat": 47.4499, "lon": -122.3118},
    "SEZ": {"name": "Seychelles International Airport", "city": "Mahe Island", "country": "SC", "lat": -4.6743, "lon": 55.5218},
    "SFB": {"name": "Orlando Sanford International Airport", "city": "Orlando", "country": "US", "lat": 28.7772, "lon": -81.2349},
    "SFO": {"name": "San Francisco International Airport", "city": "San Francisco", "country": "US", "lat": 37.6188, "lon": -122.3754},
    "SGN": {"name": "Tan Son Nhat International Airport", "city": "Ho Chi Minh City", "country": "VN", "lat": 10.8188, "lon": 106.652},
    "SHA": {"name": "Shanghai Hongqiao International Airport", "city": "Shanghai", "country": "CN", "lat": 31.1979, "lon": 121.336},
    "SHE": {"name": "Taoxian Airport", "city": "Shenyang", "country": "CN", "lat": 41.6398, "lon": 123.483},
    "SHJ": {"name": "Sharjah International Airport", "city": "Sharjah", "country": "AE", "lat": 25.3286, "lon": 55.5172},
    "SIN": {"name": "Singapore Changi International Airport", "city": "Singapore", "country": "SG", "lat": 1.3502, "lon": 103.994},
    "SIP": {"name": "Simferopol International Airport", "city": "Simferopol", "country": "UA", "lat": 45.0522, "lon": 33.9751},
    "SJC": {"name": "Norman Y Mineta San Jose International Airport", "city": "San Jose", "country": "US", "lat": 37.363, "lon": -121.9286},
    "SJD": {"name": "Los Cabos International Airport", "city": "San Jose del Cabo", "country": "MX", "lat": 23.1518, "lon": -109.721},
    "SJO": {"name": "Juan Santamaria International Airport", "city": "San Jose", "country": "CR", "lat": 9.9939, "lon": -84.2088},
    "SJU": {"name": "Luis Munoz Marin International Airport", "city": "San Juan", "country": "US", "lat": 18.4394, "lon": -66.0021},
    "SKD": {"name": "Samarkand Airport", "city": "Samarkand", "country": "UZ", "lat": 39.7005, "lon": 66.9838},
    "SKG": {"name": "Thessaloniki Macedonia International Airport", "city": "Thessaloniki", "country": "GR", "lat": 40.5197, "lon": 22.9709},
    "SKP": {"name": "Skopje International Airport", "city": "Skopje", "country": "MK", "lat": 41.9616, "lon": 21.6214},
    "SKT": {"name": "Sialkot Airport", "city": "Sialkot", "country": "PK", "lat": 32.5356, "lon": 74.3639},
    "SLC": {"name": "Salt Lake City International Airport", "city": "Salt Lake City", "country": "US", "lat": 40.7884, "lon": -111.9778},
    "SLL": {"name": "Salalah Airport", "city": "Salalah", "country": "OM", "lat": 17.0387, "lon": 54.0913},
    "SMF": {"name": "Sacramento International Airport", "city": "Sacramento", "country": "US", "lat": 38.6954, "lon": -121.5908},
    "SNN": {"name": "Shannon Airport", "city": "Shannon", "country": "IE", "lat": 52.702, "lon": -8.9248},
    "SOC": {"name": "Adi Sumarmo Wiryokusumo Airport", "city": "Sukarata(Solo), Java Island", "country": "ID", "lat": -7.5161, "lon": 110.757},
    "SOF": {"name": "Sofia Airport", "city": "Sofia", "country": "BG", "lat": 42.6967, "lon": 23.4114},
    "SOU": {"name": "Southampton Airport", "city": "Southampton", "country": "GB", "lat": 50.9503, "lon": -1.3568},
    "SPN": {"name": "Francisco C Ada/Saipan International Airport", "city": "Saipan Island", "country": "MP", "lat": 15.1202, "lon": 145.73},
    "SPU": {"name": "Split Airport", "city": "Split", "country": "HR", "lat": 43.5389, "lon": 16.298},
    "SRG": {"name": "Achmad Yani Airport", "city": "Semarang, Java Island", "country": "ID", "lat": -6.9727, "lon": 110.375},
    "SSA": {"name": "Deputado Luiz Eduardo Magalhaes International Airport", "city": "Salvador", "country": "BR", "lat": -12.9086, "lon": -38.3229},
    "SSG": {"name": "Malabo Airport", "city": "Malabo", "country": "GQ", "lat": 3.7553, "lon": 8.7087},
    "SSH": {"name": "Sharm El Sheikh International Airport", "city": "Sharm el-Sheikh", "country": "EG", "lat": 27.9773, "lon": 34.395},
    "STN": {"name": "London Stansted Airport", "city": "London", "country": "GB", "lat": 51.885, "lon": 0.235},
    "STR": {"name": "Stuttgart Airport", "city": "Stuttgart", "country": "DE", "lat": 48.6899, "lon": 9.222},
    "STT": {"name": "Cyril E King Airport", "city": "Charlotte Amalie", "country": "US", "lat": 18.3373, "lon": -64.9733},
    "STV": {"name": "Surat Airport", "city": "", "country": "IN", "lat": 21.1141, "lon": 72.7418},
    "SUB": {"name": "Juanda International Airport", "city": "Surabaya", "country": "ID", "lat": -7.3798, "lon": 112.787},
    "SUV": {"name": "Nausori International Airport", "city": "Nausori", "country": "FJ", "lat": -18.0433, "lon": 178.559},
    "SVG": {"name": "Stavanger Airport Sola", "city": "Stavanger", "country": "NO", "lat": 58.8767, "lon": 5.6378},
    "SVO": {"name": "Sheremetyevo International Airport", "city": "Moscow", "country": "RU", "lat": 55.9726, "lon": 37.4146},
    "SVQ": {"name": "Sevilla Airport", "city": "Sevilla", "country": "ES", "lat": 37.418, "lon": -5.8931},
    "SXB": {"name": "Strasbourg Airport", "city": "Strasbourg", "country": "FR", "lat": 48.5383, "lon": 7.6282},
    "SYD": {"name": "Sydney Kingsford Smith International Airport", "city": "Sydney", "country": "AU", "lat": -33.9461, "lon": 151.177},
    "SYR": {"name": "Syracuse Hancock International Airport", "city": "Syracuse", "country": "US", "lat": 43.1112, "lon": -76.1063},
    "SYX": {"name": "Sanya Phoenix International Airport", "city": "Sanya", "country": "CN", "lat": 18.3029, "lon": 109.412},
    "SYZ": {"name": "Shiraz Shahid Dastghaib International Airport", "city": "Shiraz", "country": "IR", "lat": 29.5392, "lon": 52.5898},
    "SZG": {"name": "Salzburg Airport", "city": "Salzburg", "country": "AT", "lat": 47.7933, "lon": 13.0043},
    "SZX": {"name": "Shenzhen Bao'an International Airport", "city": "Shenzhen", "country": "CN", "lat": 22.6393, "lon": 113.811},
    "TAE": {"name": "Daegu Airport", "city": "Daegu", "country": "KR", "lat": 35.8941, "lon": 128.659},
    "TAG": {"name": "Panglao Bohol International Airport", "city": "Panglao", "country": "PH", "lat": 9.5719, "lon": 123.7695},
    "TAK": {"name": "Takamatsu Airport", "city": "Takamatsu", "country": "JP", "lat": 34.2142, "lon": 134.016},
    "TAO": {"name": "Qingdao/Jiaodong Airport", "city": "Qingdao", "country": "CN", "lat": 36.365, "lon": 120.0983},
    "TAS": {"name": "Tashkent International Airport", "city": "Tashkent", "country": "UZ", "lat": 41.2579, "lon": 69.2812},
    "TBS": {"name": "Tbilisi International Airport", "city": "Tbilisi", "country": "GE", "lat": 41.6692, "lon": 44.9547},
    "TBU": {"name": "Fua'amotu International Airport", "city": "Nuku'alofa", "country": "TO", "lat": -21.2412, "lon": -175.15},
    "TBZ": {"name": "Tabriz International Airport", "city": "Tabriz", "country": "IR", "lat": 38.1339, "lon": 46.235},
    "TER": {"name": "Lajes Field", "city": "Lajes", "country": "PT", "lat": 38.7618, "lon": -27.0908},
    "TFN": {"name": "Tenerife Norte Airport", "city": "Tenerife Island", "country": "ES", "lat": 28.4827, "lon": -16.3415},
    "TFS": {"name": "Tenerife South Airport", "city": "Tenerife Island", "country": "ES", "lat": 28.0445, "lon": -16.5725},
    "TFU": {"name": "Chengdu/Tianfu Airport", "city": "Tianfu", "country": "CN", "lat": 30.29, "lon": 104.4433},
    "TGG": {"name": "Sultan Mahmud Airport", "city": "Kuala Terengganu", "country": "MY", "lat": 5.3826, "lon": 103.103},
    "TGU": {"name": "Toncontin International Airport", "city": "Tegucigalpa", "country": "HN", "lat": 14.0609, "lon": -87.2172},
    "THR": {"name": "Mehrabad International Airport", "city": "Tehran", "country": "IR", "lat": 35.6892, "lon": 51.3134},
    "TIA": {"name": "Tirana International Airport Mother Teresa", "city": "Tirana", "country": "AL", "lat": 41.4147, "lon": 19.7206},
    "TIJ": {"name": "General Abelardo L. Rodriguez International Airport", "city": "Tijuana", "country": "MX", "lat": 32.5411, "lon": -116.97},
    "TIP": {"name": "Tripoli International Airport", "city": "Tripoli", "country": "LY", "lat": 32.6635, "lon": 13.159},
    "TKU": {"name": "Turku Airport", "city": "Turku", "country": "FI", "lat": 60.5141, "lon": 22.2628},
    "TLI": {"name": "Toli Toli Airport", "city": "Toli Toli-Celebes Island", "country": "ID", "lat": -1.0298, "lon": 120.817},
    "TLL": {"name": "Tallinn Airport", "city": "Tallinn", "country": "EE", "lat": 59.4133, "lon": 24.8328},
    "TLS": {"name": "Toulouse-Blagnac Airport", "city": "Toulouse/Blagnac", "country": "FR", "lat": 43.6291, "lon": 1.3638},
    "TLV": {"name": "Ben Gurion International Airport", "city": "Tel Aviv", "country": "IL", "lat": 32.0114, "lon": 34.8867},
    "TMP": {"name": "Tampere-Pirkkala Airport", "city": "Tampere / Pirkkala", "country": "FI", "lat": 61.4141, "lon": 23.6044},
    "TNA": {"name": "Yaoqiang Airport", "city": "Jinan", "country": "CN", "lat": 36.8572, "lon": 117.216},
    "TNG": {"name": "Ibn Batouta Airport", "city": "Tangier", "country": "MA", "lat": 35.7269, "lon": -5.9169},
    "TNN": {"name": "Tainan Airport", "city": "Tainan City", "country": "TW", "lat": 22.9504, "lon": 120.206},
    "TNR": {"name": "Ivato Airport", "city": "Antananarivo", "country": "MG", "lat": -18.7969, "lon": 47.4788},
    "TOB": {"name": "Gamal Abdel Nasser Airport", "city": "Tobruk", "country": "LY", "lat": 31.861, "lon": 23.907},
    "TPA": {"name": "Tampa International Airport", "city": "Tampa", "country": "US", "lat": 27.9755, "lon": -82.5332},
    "TPE": {"name": "Taiwan Taoyuan International Airport", "city": "Taipei", "country": "TW", "lat": 25.0777, "lon": 121.233},
    "TRD": {"name": "Trondheim Airport Vaernes", "city": "Trondheim", "country": "NO", "lat": 63.4578, "lon": 10.924},
    "TRG": {"name": "Tauranga Airport", "city": "Tauranga", "country": "NZ", "lat": -37.6719, "lon": 176.196},
    "TRK": {"name": "Juwata Airport", "city": "Tarakan Island", "country": "ID", "lat": 3.3267, "lon": 117.566},
    "TRN": {"name": "Torino / Caselle International Airport", "city": "Torino", "country": "IT", "lat": 45.2008, "lon": 7.6496},
    "TRV": {"name": "Trivandrum International Airport", "city": "Trivandrum", "country": "IN", "lat": 8.4821, "lon": 76.9201},
    "TRW": {"name": "Bonriki International Airport", "city": "Tarawa", "country": "KI", "lat": 1.3816, "lon": 173.147},
    "TRZ": {"name": "Tiruchirapally Civil Airport Airport", "city": "Tiruchirappally", "country": "IN", "lat": 10.7654, "lon": 78.7097},
    "TSA": {"name": "Taipei Songshan Airport", "city": "Taipei City", "country": "TW", "lat": 25.0694, "lon": 121.552},
    "TSF": {"name": "Treviso / Sant'Angelo Airport", "city": "Treviso", "country": "IT", "lat": 45.6484, "lon": 12.1944},
    "TSN": {"name": "Tianjin Binhai International Airport", "city": "Tianjin", "country": "CN", "lat": 39.1244, "lon": 117.346},
    "TSR": {"name": "Timisoara Traian Vuia Airport", "city": "Timisoara", "country": "RO", "lat": 45.8099, "lon": 21.3379},
    "TSV": {"name": "Townsville Airport", "city": "Townsville", "country": "AU", "lat": -19.2525, "lon": 146.765},
    "TUL": {"name": "Tulsa International Airport", "city": "Tulsa", "country": "US", "lat": 36.1984, "lon": -95.8881},
    "TUN": {"name": "Tunis Carthage International Airport", "city": "Tunis", "country": "TN", "lat": 36.851, "lon": 10.2272},
    "TUS": {"name": "Tucson International Airport", "city": "Tucson", "country": "US", "lat": 32.1171, "lon": -110.9415},
    "TYN": {"name": "Taiyuan Wusu Airport", "city": "Taiyuan", "country": "CN", "lat": 37.7469, "lon": 112.628},
    "TYS": {"name": "Mc Ghee Tyson Airport", "city": "Knoxville", "country": "US", "lat": 35.8111, "lon": -83.9941},
    "TZX": {"name": "Trabzon International Airport", "city": "Trabzon", "country": "TR", "lat": 40.9951, "lon": 39.7897},
    "UDR": {"name": "Maharana Pratap Airport", "city": "Udaipur", "country": "IN", "lat": 24.6177, "lon": 73.8961},
    "UET": {"name": "Quetta International Airport", "city": "Quetta", "country": "PK", "lat": 30.2514, "lon": 66.9378},
    "UFA": {"name": "Ufa International Airport", "city": "Ufa", "country": "RU", "lat": 54.5575, "lon": 55.8744},
    "UIO": {"name": "Nuevo Aeropuerto Internacional Mariscal Sucre", "city": "Quito", "country": "EC", "lat": -0.1292, "lon": -78.3575},
    "UKB": {"name": "Kobe Airport", "city": "Kobe", "country": "JP", "lat": 34.6328, "lon": 135.224},
    "ULN": {"name": "Buyant-Ukhaa International Airport", "city": "Ulan Bator", "country": "MN", "lat": 47.8431, "lon": 106.767},
    "UPG": {"name": "Hasanuddin International Airport", "city": "Ujung Pandang-Celebes Island", "country": "ID", "lat": -5.0616, "lon": 119.554},
    "URC": {"name": "Urumqi Diwopu International Airport", "city": "Urumqi", "country": "CN", "lat": 43.9071, "lon": 87.4742},
    "USM": {"name": "Samui Airport", "city": "Na Thon (Ko Samui Island)", "country": "TH", "lat": 9.5478, "lon": 100.062},
    "USN": {"name": "Ulsan Airport", "city": "Ulsan", "country": "KR", "lat": 35.5935, "lon": 129.352},
    "UTP": {"name": "U-Tapao International Airport", "city": "Rayong", "country": "TH", "lat": 12.6799, "lon": 101.005},
    "VAR": {"name": "Varna Airport", "city": "Varna", "country": "BG", "lat": 43.2321, "lon": 27.8251},
    "VCE": {"name": "Venezia / Tessera -  Marco Polo Airport", "city": "Venezia", "country": "IT", "lat": 45.5053, "lon": 12.3519},
    "VCP": {"name": "Viracopos International Airport", "city": "Campinas", "country": "BR", "lat": -23.0074, "lon": -47.1345},
    "VIE": {"name": "Vienna International Airport", "city": "Vienna", "country": "AT", "lat": 48.1103, "lon": 16.5697},
    "VII": {"name": "Vinh Airport", "city": "Vinh", "country": "VN", "lat": 18.7376, "lon": 105.671},
    "VKO": {"name": "Vnukovo International Airport", "city": "Moscow", "country": "RU", "lat": 55.5915, "lon": 37.2615},
    "VLC": {"name": "Valencia Airport", "city": "Valencia", "country": "ES", "lat": 39.4893, "lon": -0.4816},
    "VNO": {"name": "Vilnius International Airport", "city": "Vilnius", "country": "LT", "lat": 54.6341, "lon": 25.2858},
    "VRN": {"name": "Verona / Villafranca Airport", "city": "Verona", "country": "IT", "lat": 45.3957, "lon": 10.8885},
    "VTE": {"name": "Wattay International Airport", "city": "Vientiane", "country": "LA", "lat": 17.9883, "lon": 102.563},
    "VTZ": {"name": "Vishakhapatnam Airport", "city": "Visakhapatnam", "country": "IN", "lat": 17.7212, "lon": 83.2245},
    "VVI": {"name": "Viru Viru International Airport", "city": "Santa Cruz", "country": "BO", "lat": -17.6448, "lon": -63.1354},
    "WAW": {"name": "Warsaw Chopin Airport", "city": "Warsaw", "country": "PL", "lat": 52.1657, "lon": 20.9671},
    "WDH": {"name": "Hosea Kutako International Airport", "city": "Windhoek", "country": "NA", "lat": -22.4799, "lon": 17.4709},
    "WLG": {"name": "Wellington International Airport", "city": "Wellington", "country": "NZ", "lat": -41.3272, "lon": 174.805},
    "WNZ": {"name": "Wenzhou Yongqiang Airport", "city": "Wenzhou", "country": "CN", "lat": 27.9122, "lon": 120.852},
    "WRO": {"name": "Copernicus Wrocław Airport", "city": "Wrocław", "country": "PL", "lat": 51.1027, "lon": 16.8858},
    "WUH": {"name": "Wuhan Tianhe International Airport", "city": "Wuhan", "country": "CN", "lat": 30.7838, "lon": 114.208},
    "XIY": {"name": "Xi'an Xianyang International Airport", "city": "Xianyang", "country": "CN", "lat": 34.4471, "lon": 108.752},
    "XMN": {"name": "Xiamen Gaoqi International Airport", "city": "Xiamen", "country": "CN", "lat": 24.544, "lon": 118.128},
    "XNN": {"name": "Xining Caojiabu Airport", "city": "Xining", "country": "CN", "lat": 36.5275, "lon": 102.043},
    "YEG": {"name": "Edmonton International Airport", "city": "Edmonton", "country": "CA", "lat": 53.3097, "lon": -113.58},
    "YHM": {"name": "John C. Munro Hamilton International Airport", "city": "Hamilton", "country": "CA", "lat": 43.1736, "lon": -79.935},
    "YHZ": {"name": "Halifax Robert L. Stanfield International Airport", "city": "Halifax", "country": "CA", "lat": 44.8808, "lon": -63.5086},
    "YNT": {"name": "Penglai Intl", "city": "Yantai", "country": "CN", "lat": 37.6572, "lon": 120.9872},
    "YOW": {"name": "Ottawa / Macdonald-Cartier International Airport", "city": "Ottawa", "country": "CA", "lat": 45.3225, "lon": -75.6692},
    "YQB": {"name": "Québec City Jean Lesage International Airport", "city": "Quebec City", "country": "CA", "lat": 46.7911, "lon": -71.3933},
    "YQM": {"name": "Moncton / Greater Moncton International Airport", "city": "Moncton", "country": "CA", "lat": 46.1122, "lon": -64.6786},
    "YQR": {"name": "Regina International Airport", "city": "Regina", "country": "CA", "lat": 50.4319, "lon": -104.666},
    "YQT": {"name": "Thunder Bay Airport", "city": "Thunder Bay", "country": "CA", "lat": 48.3719, "lon": -89.3239},
    "YSJ": {"name": "Saint John Airport", "city": "Saint John", "country": "CA", "lat": 45.3161, "lon": -65.8903},
    "YUL": {"name": "Montréal-Pierre Elliott Trudeau International Airport", "city": "Dorval", "country": "CA", "lat": 45.4706, "lon": -73.7408},
    "YVR": {"name": "Vancouver International Airport", "city": "Richmond", "country": "CA", "lat": 49.1939, "lon": -123.184},
    "YWG": {"name": "Winnipeg James Armstrong Richardson International Airport", "city": "Winnipeg", "country": "CA", "lat": 49.91, "lon": -97.2399},
    "YXE": {"name": "Saskatoon John G. Diefenbaker International Airport", "city": "Saskatoon", "country": "CA", "lat": 52.1708, "lon": -106.7},
    "YYC": {"name": "Calgary International Airport", "city": "Calgary", "country": "CA", "lat": 51.1139, "lon": -114.02},
    "YYJ": {"name": "Victoria International Airport", "city": "Victoria", "country": "CA", "lat": 48.6469, "lon": -123.426},
    "YYT": {"name": "St. John's International Airport", "city": "Saint John", "country": "CA", "lat": 47.6186, "lon": -52.7519},
    "YYZ": {"name": "Toronto Pearson International Airport", "city": "Mississauga", "country": "CA", "lat": 43.6772, "lon": -79.6306},
    "ZAG": {"name": "Zagreb Airport", "city": "Zagreb", "country": "HR", "lat": 45.7429, "lon": 16.0688},
    "ZAM": {"name": "Zamboanga International Airport", "city": "Zamboanga City", "country": "PH", "lat": 6.9224, "lon": 122.06},
    "ZNZ": {"name": "Zanzibar Airport", "city": "Kiembi Samaki", "country": "TZ", "lat": -6.222, "lon": 39.2249},
    "ZQN": {"name": "Queenstown International Airport", "city": "Queenstown", "country": "NZ", "lat": -45.0211, "lon": 168.739},
    "ZRH": {"name": "Zurich Airport", "city": "Zurich", "country": "CH", "lat": 47.4647, "lon": 8.5492},
}

# Merge fallback into AIRPORTS (library entries win for shared codes)
for _code, _info in AIRPORTS_FALLBACK.items():
    AIRPORTS.setdefault(_code, _info)

if "{count}" in AIRPORT_SOURCE:
    AIRPORT_SOURCE = AIRPORT_SOURCE.format(count=f"{len(AIRPORTS):,}")


# =====================================================
# HELPERS
# =====================================================

def airport_info(code):
    if not code:
        return None
    return AIRPORTS.get(str(code).upper().strip())


def airport_display(code):
    info = airport_info(code)
    return info["name"] if info else "Airport name not available"


def clean_value(value):
    if isinstance(value, list):
        return ", ".join(str(v) for v in value) if value else "N/A"
    return value if value not in (None, "") else "N/A"


def render_html(html):
    """
    Render raw HTML without markdown processing artifacts.
    Uses st.html() when available (Streamlit >= 1.33), otherwise falls back
    to st.markdown with leading whitespace and blank lines stripped — both
    of which can otherwise trigger markdown's indented-code-block mode.
    """
    if hasattr(st, "html"):
        st.html(html)
    else:
        cleaned = "\n".join(
            line.lstrip() for line in html.splitlines() if line.strip()
        )
        st.markdown(cleaned, unsafe_allow_html=True)


def confidence_badge(level):
    """Return inline HTML for a colored confidence badge."""
    level_str = str(level).strip() if level else "Unknown"
    palette = {
        "High":    ("#10b981", "rgba(16,185,129,0.15)",  "rgba(16,185,129,0.5)"),
        "Medium":  ("#f59e0b", "rgba(245,158,11,0.15)",  "rgba(245,158,11,0.5)"),
        "Low":     ("#ef4444", "rgba(239,68,68,0.15)",   "rgba(239,68,68,0.5)"),
        "Unknown": ("#94a3b8", "rgba(148,163,184,0.15)", "rgba(148,163,184,0.5)"),
    }
    fg, bg, border = palette.get(level_str, palette["Unknown"])
    return (
        f'<span style="display:inline-block; padding:5px 14px; background:{bg}; '
        f'color:{fg}; border:1px solid {border}; border-radius:999px; '
        f'font-size:0.82rem; font-weight:600; letter-spacing:0.4px;">'
        f'{level_str}</span>'
    )


# =====================================================
# STYLES
# =====================================================

st.markdown(
    """
<style>
.stApp { background-color: #0E1117; color: #e2e8f0; }
section[data-testid="stSidebar"] { background-color: #0B1220; }

/* Feature cards */
.feature-card {
    background-color: #161B22;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #30363D;
    height: 100%;
    transition: border-color 0.2s ease, transform 0.2s ease;
}
.feature-card:hover {
    transform: translateY(-3px);
    border-color: #38BDF8;
}
.feature-card h4 { font-size: 1.08rem; margin: 0 0 8px 0; color: #F8FAFC; }
.feature-card p  { color: #CBD5E1; line-height: 1.55; font-size: 0.93rem; margin: 0; }

/* Section labels */
.section-header {
    font-size: 1.45rem;
    font-weight: 700;
    margin: 24px 0 14px 0;
    color: #f1f5f9;
}

/* Compact metric row */
.kpi {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 16px 20px;
}
.kpi-label { color: #94a3b8; font-size: 0.82rem; text-transform: uppercase; letter-spacing: 0.5px; }
.kpi-value { color: #f1f5f9; font-size: 1.6rem; font-weight: 700; margin-top: 4px; }

/* Sidebar prompt cards (non-clickable) */
.prompt-title {
    background: linear-gradient(135deg, #1E3A8A, #075985);
    color: white;
    padding: 12px;
    border-radius: 12px;
    margin-bottom: 12px;
    font-weight: 700;
    text-align: center;
    font-size: 0.95rem;
}
.prompt-card {
    background: linear-gradient(135deg, #102A43, #12395C);
    border: 1px solid #2563EB;
    color: #E0F2FE;
    padding: 12px 14px;
    border-radius: 10px;
    margin-bottom: 10px;
    font-size: 0.85rem;
    line-height: 1.45;
    box-shadow: 0 6px 16px rgba(37,99,235,0.08);
}

/* Sidebar prompt buttons */
section[data-testid="stSidebar"] .stButton button {
    background: linear-gradient(135deg, #102A43, #12395C);
    border: 1px solid #2563EB;
    color: #E0F2FE;
    text-align: left;
    font-size: 0.83rem;
    line-height: 1.35;
    padding: 10px 12px;
    border-radius: 10px;
    white-space: normal;
    height: auto;
}
section[data-testid="stSidebar"] .stButton button:hover {
    border-color: #38BDF8;
    background: linear-gradient(135deg, #143557, #164b78);
}

/* ---------- Problem section ---------- */
.problem-panel {
    background: linear-gradient(135deg, rgba(56,189,248,0.05), rgba(56,189,248,0.01));
    border-left: 3px solid #38BDF8;
    border-radius: 8px;
    padding: 26px 30px;
    margin-bottom: 8px;
}
.problem-statement {
    font-size: 1.04rem;
    line-height: 1.7;
    color: #cbd5e1;
    margin: 0 0 12px 0;
}
.problem-kicker {
    font-size: 1.04rem;
    line-height: 1.7;
    color: #f1f5f9;
    font-weight: 600;
    margin: 14px 0 18px 0;
}

/* Audience pill */
.audience-pill {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    background: rgba(34,197,94,0.08);
    border: 1px solid rgba(34,197,94,0.4);
    color: #d1fae5;
    padding: 10px 18px;
    border-radius: 999px;
    font-size: 0.9rem;
    margin-top: 4px;
}
.audience-dot {
    width: 8px; height: 8px;
    background: #22c55e;
    border-radius: 50%;
    animation: audience-pulse 2.4s infinite;
}
@keyframes audience-pulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(34,197,94, 0.6); }
    50%      { box-shadow: 0 0 0 8px rgba(34,197,94, 0); }
}

/* How-it-works flow */
.flow-container {
    display: flex;
    align-items: stretch;
    gap: 6px;
    margin: 6px 0 14px 0;
    flex-wrap: nowrap;
}
.flow-step {
    flex: 1 1 0;
    background-color: #161B22;
    border: 1px solid #30363D;
    border-radius: 12px;
    padding: 20px 18px;
    min-width: 0;
    transition: border-color 0.2s ease, transform 0.2s ease;
}
.flow-step:hover {
    border-color: #38BDF8;
    transform: translateY(-2px);
}
.flow-number {
    display: inline-flex;
    width: 30px; height: 30px;
    border-radius: 50%;
    background: rgba(56,189,248,0.15);
    color: #38BDF8;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 0.95rem;
    margin-bottom: 12px;
    border: 1px solid rgba(56,189,248,0.45);
}
.flow-title {
    font-size: 1.0rem;
    font-weight: 700;
    color: #f1f5f9;
    margin-bottom: 6px;
}
.flow-desc {
    font-size: 0.86rem;
    color: #94a3b8;
    line-height: 1.5;
}
.flow-arrow {
    display: flex;
    align-items: center;
    color: #38BDF8;
    font-size: 1.3rem;
    opacity: 0.55;
    user-select: none;
    padding: 0 2px;
}
@media (max-width: 900px) {
    .flow-container { flex-wrap: wrap; }
    .flow-arrow { display: none; }
    .flow-step { flex: 1 1 100%; }
}

/* Differentiator card variant */
.feature-card.diff-card:hover { border-color: #22c55e; }

/* CTA caption */
.cta-caption {
    text-align: center;
    color: #94a3b8;
    font-size: 0.92rem;
    margin: 6px 0 18px 0;
}

/* Reduced motion */
@media (prefers-reduced-motion: reduce) {
    .hero-svg animateMotion { display: none; }
    .feature-card { transition: none; }
    .flow-step { transition: none; }
    .audience-dot { animation: none; }
}
</style>
""",
    unsafe_allow_html=True,
)


# =====================================================
# HERO HTML (self-contained — rendered via components.html in an iframe
# so SMIL animations and scoped CSS work reliably)
# =====================================================

HERO_HTML = """
<!DOCTYPE html>
<html>
<head>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
    width: 100%; height: 100%;
    overflow: hidden;
    background: transparent;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", sans-serif;
}

.hero {
    position: relative;
    width: 100%;
    height: 100%;
    border-radius: 22px;
    overflow: hidden;
    border: 1px solid rgba(56,189,248,0.18);
    background:
        linear-gradient(135deg, rgba(7,15,30,0.78) 0%, rgba(11,18,32,0.92) 100%),
        url('https://images.unsplash.com/photo-1529074963764-98f45c47344b?q=80&w=1800&auto=format&fit=crop') center/cover no-repeat;
}

.hero-content {
    position: absolute;
    top: 0; left: 0;
    padding: 48px 56px;
    max-width: 60%;
    z-index: 10;
}
.hero-tag {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(15,23,42,0.65);
    border: 1px solid rgba(56,189,248,0.5);
    color: #E0F2FE;
    padding: 7px 16px;
    border-radius: 999px;
    font-size: 0.88rem;
    margin-bottom: 18px;
    backdrop-filter: blur(8px);
}
.tag-dot {
    width: 8px; height: 8px;
    background: #38BDF8;
    border-radius: 50%;
    animation: dot-pulse 2.2s infinite;
}
@keyframes dot-pulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(56,189,248,0.7); }
    50%      { box-shadow: 0 0 0 9px rgba(56,189,248,0); }
}

.hero-title {
    font-size: 3rem;
    line-height: 1.06;
    font-weight: 800;
    color: white;
    margin: 0 0 18px 0;
    letter-spacing: -1.5px;
}
.hero-subtitle {
    font-size: 1.02rem;
    line-height: 1.65;
    color: #cbd5e1;
    margin: 0;
    max-width: 540px;
}

.routes {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: 2;
    pointer-events: none;
}

@media (prefers-reduced-motion: reduce) {
    .tag-dot { animation: none; }
    animateMotion { display: none; }
}
</style>
</head>
<body>

<div class="hero">
    <svg class="routes" viewBox="0 0 1200 480"
         preserveAspectRatio="xMidYMid slice"
         xmlns="http://www.w3.org/2000/svg">
        <defs>
            <radialGradient id="cityGlow" cx="50%" cy="50%" r="50%">
                <stop offset="0%"   stop-color="#38BDF8" stop-opacity="0.9"/>
                <stop offset="60%"  stop-color="#38BDF8" stop-opacity="0.25"/>
                <stop offset="100%" stop-color="#38BDF8" stop-opacity="0"/>
            </radialGradient>
            <path id="path1" d="M 640 380 Q 850 60  1150 220"/>
            <path id="path2" d="M 700 300 Q 950 380 1170 310"/>
            <path id="path3" d="M 620 400 Q 880 160 1120 360"/>
            <path id="path4" d="M 680 240 Q 880 280 1080 130"/>
            <symbol id="plane" viewBox="-12 -12 24 24" overflow="visible">
                <path d="M 0 -10 L 8 8 L 0 4 L -8 8 Z"
                      fill="white" stroke="rgba(56,189,248,0.85)" stroke-width="1"/>
            </symbol>
        </defs>

        <g opacity="0.45" fill="white">
            <circle cx="780"  cy="40"  r="1"/>
            <circle cx="900"  cy="80"  r="1.2"/>
            <circle cx="1020" cy="50"  r="1"/>
            <circle cx="850"  cy="160" r="1"/>
            <circle cx="950"  cy="450" r="1.3"/>
            <circle cx="1100" cy="430" r="1"/>
        </g>

        <use href="#path1" stroke="rgba(56,189,248,0.6)"  stroke-width="2" stroke-dasharray="7 7" fill="none"/>
        <use href="#path2" stroke="rgba(34,197,94,0.55)"  stroke-width="2" stroke-dasharray="7 7" fill="none"/>
        <use href="#path3" stroke="rgba(168,85,247,0.55)" stroke-width="2" stroke-dasharray="7 7" fill="none"/>
        <use href="#path4" stroke="rgba(245,158,11,0.5)"  stroke-width="2" stroke-dasharray="7 7" fill="none"/>

        <g>
            <circle cx="640"  cy="380" r="26" fill="url(#cityGlow)"/>
            <circle cx="640"  cy="380" r="6"  fill="#38BDF8"/>
            <circle cx="1150" cy="220" r="22" fill="url(#cityGlow)"/>
            <circle cx="1150" cy="220" r="5"  fill="#38BDF8"/>
            <circle cx="1170" cy="310" r="20" fill="url(#cityGlow)"/>
            <circle cx="1170" cy="310" r="5"  fill="#38BDF8"/>
            <circle cx="1120" cy="360" r="18" fill="url(#cityGlow)"/>
            <circle cx="1120" cy="360" r="4"  fill="#38BDF8"/>
            <circle cx="1080" cy="130" r="20" fill="url(#cityGlow)"/>
            <circle cx="1080" cy="130" r="5"  fill="#38BDF8"/>
        </g>

        <use href="#plane" width="24" height="24" x="-12" y="-12">
            <animateMotion dur="9s" repeatCount="indefinite" rotate="auto">
                <mpath href="#path1"/>
            </animateMotion>
        </use>
        <use href="#plane" width="20" height="20" x="-10" y="-10">
            <animateMotion dur="11s" repeatCount="indefinite" rotate="auto" begin="-3s">
                <mpath href="#path2"/>
            </animateMotion>
        </use>
        <use href="#plane" width="20" height="20" x="-10" y="-10">
            <animateMotion dur="10s" repeatCount="indefinite" rotate="auto" begin="-5s">
                <mpath href="#path3"/>
            </animateMotion>
        </use>
        <use href="#plane" width="18" height="18" x="-9" y="-9">
            <animateMotion dur="12s" repeatCount="indefinite" rotate="auto" begin="-1s">
                <mpath href="#path4"/>
            </animateMotion>
        </use>
    </svg>

    <div class="hero-content">
        <div class="hero-tag"><span class="tag-dot"></span>AI-powered airline route planning</div>
        <h1 class="hero-title">Plan smarter routes before takeoff.</h1>
        <p class="hero-subtitle">
            Turn early route ideas into structured business recommendations.
            The Copilot evaluates demand, fleet fit, competition, seasonality,
            confidence, and commercial risk, all in one view.
        </p>
    </div>
</div>

</body>
</html>
"""


# =====================================================
# SESSION STATE
# =====================================================

def init_state():
    defaults = {
        "page": "Home",
        "user_query": "Give me route ideas from IAD to Europe",
        "analysis_history": [],   # list of {query, response, timestamp}
        "selected_history_idx": 0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.title("✈️ Airline Network Copilot")

nav_options = ["Home", "Route Analysis"]
current_idx = nav_options.index(st.session_state.page)
chosen = st.sidebar.radio("Navigation", nav_options, index=current_idx, key="nav_radio")
if chosen != st.session_state.page:
    st.session_state.page = chosen
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown(
    '<div class="prompt-title">✨ Try a Quick Analysis</div>',
    unsafe_allow_html=True,
)
st.sidebar.caption("Sample questions you can paste into Route Analysis.")

EXAMPLE_PROMPTS = [
    "Give me route ideas from IAD to Europe",
    "Evaluate JFK to Rome market potential",
    "Suggest long-haul routes from DFW",
]

for prompt in EXAMPLE_PROMPTS:
    st.sidebar.markdown(
        f'<div class="prompt-card">{prompt}</div>',
        unsafe_allow_html=True,
    )

st.sidebar.markdown("---")

if st.session_state.analysis_history:
    if st.sidebar.button("Clear analysis history", use_container_width=True):
        st.session_state.analysis_history = []
        st.session_state.selected_history_idx = 0
        st.rerun()


# =====================================================
# HOME PAGE
# =====================================================

def render_home():
    # --- Hero (unchanged) ---
    components.html(HERO_HTML, height=460)

    # --- The problem ---
    st.markdown('<div class="section-header">The problem</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="problem-panel">
            <p class="problem-statement">
                Evaluating a new route idea takes <b>hours of analyst time</b>. Network planners
                pull data from MIDT reports, fleet manuals, competitor schedules, and slot
                databases. Assembling a preliminary brief that often gets discarded
                when the idea fails initial review.
            </p>
            <p class="problem-kicker">
                Most route ideas die in triage. Few of them die efficiently.
            </p>
            <div class="audience-pill">
                <span class="audience-dot"></span>
                Built for network planning analysts and route development teams at
                airlines, airports, and tourism authorities.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- How it works (the 4-step agentic workflow) ---
    # Doubles as a pre-emptive answer to the "is this just a chatbot?" question.
    st.markdown('<div class="section-header">How it works</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="flow-container">
            <div class="flow-step">
                <div class="flow-number">1</div>
                <div class="flow-title">Market Brief</div>
                <div class="flow-desc">Demand drivers, target segments, and seasonality for each candidate route.</div>
            </div>
            <div class="flow-arrow">&rarr;</div>
            <div class="flow-step">
                <div class="flow-number">2</div>
                <div class="flow-title">Fleet &amp; Ops Check</div>
                <div class="flow-desc">Aircraft fit, frequency recommendations, and slot or gate risks.</div>
            </div>
            <div class="flow-arrow">&rarr;</div>
            <div class="flow-step">
                <div class="flow-number">3</div>
                <div class="flow-title">Competition Scan</div>
                <div class="flow-desc">Competitive pressure, cannibalization risk, and structural risk flags.</div>
            </div>
            <div class="flow-arrow">&rarr;</div>
            <div class="flow-step">
                <div class="flow-number">4</div>
                <div class="flow-title">Synthesis</div>
                <div class="flow-desc">Final route recommendations with confidence and assumptions.</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- What you get (outcome-framed feature cards) ---
    st.markdown('<div class="section-header">What you get</div>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3, gap="medium")
    cards = [
        ("📊", "Triage faster",
         "Market analysis assembled in minutes, not hours. Demand drivers, segments, "
         "and seasonality summarized from your data, not pieced together by hand."),
        ("🛫", "Fleet feasibility in seconds",
         "Aircraft fit, frequency recommendations, and slot or gate risks evaluated "
         "against your fleet specs and airport profiles."),
        ("⚠️", "See risks before commitment",
         "Competitive pressure, cannibalization, and structural commercial risks "
         "flagged early, before you commit analyst hours to a doomed idea."),
    ]
    for col, (icon, title, body) in zip([col1, col2, col3], cards):
        with col:
            st.markdown(
                f"""
                <div class="feature-card">
                    <h4>{icon} {title}</h4>
                    <p>{body}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # --- What makes it different (the "not a chatbot" pitch) ---
    st.markdown('<div class="section-header">What makes it different</div>', unsafe_allow_html=True)
    col4, col5, col6 = st.columns(3, gap="medium")
    diffs = [
        ("🎯", "Grounded in your data",
         "Retrieval over your airport profiles, fleet specs, and competition snapshots. "
         "Every recommendation cites the data behind it, no generic GPT outputs."),
        ("🔒", "Schema-enforced output",
         "Every response validated against a strict JSON schema. Airport codes verified "
         "against a 7,800-airport database. No invented IATA codes, no hallucinated routes."),
        ("📡", "Real-world signal",
         "Optional integration with the OpenSky Network API surfaces actual recent "
         "departure traffic between any city pair, grounding the AI in real movements."),
    ]
    for col, (icon, title, body) in zip([col4, col5, col6], diffs):
        with col:
            st.markdown(
                f"""
                <div class="feature-card diff-card">
                    <h4>{icon} {title}</h4>
                    <p>{body}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # --- Final CTA ---
    # st.markdown('<div style="height: 32px;"></div>', unsafe_allow_html=True)
    # cta_cols = st.columns([2, 1.5, 2])
    # with cta_cols[1]:
    #     if st.button("Try the dashboard →", type="primary", use_container_width=True):
    #         st.session_state.page = "Route Analysis"
    #         st.rerun()
    # st.markdown(
    #     '<div class="cta-caption">No setup required. Run an analysis in under 30 seconds.</div>',
    #     unsafe_allow_html=True,
    # )


# =====================================================
# ROUTE MAP
# =====================================================

def render_route_map(route_candidates):
    if not PYDECK_AVAILABLE:
        st.info("Install `pydeck` to see route visualization: `pip install pydeck`")
        return

    arcs, points = [], {}
    unknown_codes = set()

    for route in route_candidates:
        origin_code = route.get("origin")
        dest_code = route.get("destination")
        o, d = airport_info(origin_code), airport_info(dest_code)

        if not o:
            unknown_codes.add(origin_code)
        if not d:
            unknown_codes.add(dest_code)
        if not (o and d):
            continue

        arcs.append({
            "from_lon": o["lon"], "from_lat": o["lat"],
            "to_lon": d["lon"],   "to_lat": d["lat"],
            "label": f"{origin_code} → {dest_code}",
        })
        points[origin_code] = {"code": origin_code, "name": o["name"],
                               "lat": o["lat"], "lon": o["lon"]}
        points[dest_code]   = {"code": dest_code,   "name": d["name"],
                               "lat": d["lat"], "lon": d["lon"]}

    if not arcs:
        st.warning("No mappable routes — add coordinates to the AIRPORTS dictionary "
                   "or install `airportsdata` for full coverage.")
        return

    arc_layer = pdk.Layer(
        "ArcLayer",
        data=arcs,
        get_source_position=["from_lon", "from_lat"],
        get_target_position=["to_lon", "to_lat"],
        get_source_color=[56, 189, 248, 220],
        get_target_color=[34, 197, 94, 220],
        get_width=4,
        pickable=True,
        auto_highlight=True,
    )

    point_data = list(points.values())
    point_layer = pdk.Layer(
        "ScatterplotLayer",
        data=point_data,
        get_position=["lon", "lat"],
        get_radius=70000,
        get_fill_color=[56, 189, 248, 230],
        get_line_color=[255, 255, 255, 200],
        line_width_min_pixels=1,
        pickable=True,
    )

    avg_lat = sum(p["lat"] for p in point_data) / len(point_data)
    avg_lon = sum(p["lon"] for p in point_data) / len(point_data)

    try:
        deck = pdk.Deck(
            map_style="dark",
            layers=[arc_layer, point_layer],
            initial_view_state=pdk.ViewState(
                latitude=avg_lat, longitude=avg_lon, zoom=2, pitch=30,
            ),
            tooltip={
                "html": "<b>{code}</b><br/>{name}",
                "style": {"backgroundColor": "#0e1726", "color": "white",
                          "padding": "8px", "borderRadius": "6px"},
            },
        )
        st.pydeck_chart(deck, use_container_width=True)
    except Exception as e:
        st.error(f"Map render failed: {e}")

    if unknown_codes:
        st.caption(f"Skipped on map (no coordinates): {', '.join(sorted(unknown_codes))}")


# =====================================================
# ROUTE ANALYSIS PAGE
# =====================================================

def call_backend(query):
    try:
        response = requests.post(
            f"{BACKEND_URL}/chat",
            json={"message": query},
            timeout=120,
        )
        if response.status_code != 200:
            return None, f"Backend returned status {response.status_code}"
        return response.json(), None
    except requests.exceptions.ConnectionError:
        return None, (
            f"Could not connect to backend at {BACKEND_URL}. "
            "Start it with: `uvicorn app.main:app --reload`"
        )
    except requests.exceptions.Timeout:
        return None, "Backend request timed out after 120s."
    except Exception as e:
        return None, f"Unexpected error: {e}"


def render_route_card(idx, route):
    origin = route.get("origin", "N/A")
    destination = route.get("destination", "N/A")

    with st.container(border=True):
        st.subheader(f"Route {idx}: {origin} → {destination}")
        st.caption(f"{airport_display(origin)} ↔ {airport_display(destination)}")
        st.divider()

        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Stage Length:** {clean_value(route.get('stage_length_category'))}")
            st.write(f"**Target Segment:** {clean_value(route.get('target_segment'))}")
            st.write(f"**Aircraft Fit:** {clean_value(route.get('aircraft_fit'))}")
        with col2:
            st.write(f"**Suggested Frequency:** {clean_value(route.get('suggested_frequency'))}")
            st.write(f"**Seasonality:** {clean_value(route.get('seasonality'))}")
            st.write(f"**Connectivity Role:** {clean_value(route.get('connectivity_role'))}")

        st.markdown("**Why this route makes sense**")
        st.write(clean_value(route.get("rationale")))

        conf_col1, conf_col2 = st.columns(2)
        with conf_col1:
            st.markdown(
                f'<div style="color:#94a3b8; font-size:0.82rem; text-transform:uppercase; '
                f'letter-spacing:0.5px; margin-bottom:6px;">Confidence</div>'
                f'{confidence_badge(route.get("confidence"))}',
                unsafe_allow_html=True,
            )
        with conf_col2:
            st.markdown(
                f'<div style="color:#94a3b8; font-size:0.82rem; text-transform:uppercase; '
                f'letter-spacing:0.5px; margin-bottom:6px;">IATA Code Confidence</div>'
                f'{confidence_badge(route.get("iata_code_confidence"))}',
                unsafe_allow_html=True,
            )

        st.markdown('<div style="height: 18px;"></div>', unsafe_allow_html=True)

        risks = route.get("risks", [])
        if risks:
            with st.expander(f"Key risks ({len(risks)})"):
                for risk in risks:
                    st.write(f"• {risk}")


def render_results(data, query):
    route_candidates = data.get("route_candidates", []) or []

    # Filters
    st.markdown('<div class="section-header">Executive summary</div>', unsafe_allow_html=True)
    st.info(data.get("answer", "No summary available."))

    total = len(route_candidates)
    high_conf = sum(1 for r in route_candidates if r.get("confidence") == "High")
    total_risks = sum(len(r.get("risks", []) or []) for r in route_candidates)

    st.markdown('<div class="section-header">Snapshot</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    for col, label, value in [
        (c1, "Route candidates", total),
        (c2, "High-confidence routes", high_conf),
        (c3, "Risk flags", total_risks),
    ]:
        with col:
            st.markdown(
                f'<div class="kpi"><div class="kpi-label">{label}</div>'
                f'<div class="kpi-value">{value}</div></div>',
                unsafe_allow_html=True,
            )

    if route_candidates:
        st.markdown('<div class="section-header">Route map</div>', unsafe_allow_html=True)
        render_route_map(route_candidates)

    st.markdown('<div class="section-header">Route recommendations</div>', unsafe_allow_html=True)

    if not route_candidates:
        st.warning("No route candidates returned.")
        return

    # Optional filter
    confidences = sorted({r.get("confidence", "Unknown") for r in route_candidates})
    selected_conf = st.multiselect(
        "Filter by confidence",
        options=confidences,
        default=confidences,
    )
    filtered = [r for r in route_candidates if r.get("confidence", "Unknown") in selected_conf]

    for idx, route in enumerate(filtered, start=1):
        render_route_card(idx, route)

    st.markdown("---")
    st.download_button(
        label="Download JSON report",
        data=json.dumps({"query": query, "response": data}, indent=2),
        file_name=f"route_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json",
    )


def render_route_analysis():
    st.title("🛫 Route Analysis Dashboard")
    st.write("Enter a route planning question to generate recommendations.")

    user_query = st.text_area(
        "Route planning question",
        value=st.session_state.user_query,
        height=110,
        key="query_input",
    )
    st.session_state.user_query = user_query

    col_a, col_b = st.columns([1, 5])
    with col_a:
        analyze = st.button("Analyze route", type="primary", use_container_width=True)

    if analyze:
        with st.spinner("Running airline network analysis..."):
            data, err = call_backend(user_query)
        if err:
            st.error(err)
        elif data:
            st.session_state.analysis_history.insert(0, {
                "query": user_query,
                "response": data,
                "timestamp": datetime.now(),
            })
            st.session_state.selected_history_idx = 0
            st.success("Analysis complete.")

    history = st.session_state.analysis_history
    if not history:
        return

    st.markdown("---")

    # History selector
    if len(history) > 1:
        labels = [
            f"{h['timestamp'].strftime('%H:%M:%S')} — {h['query'][:60]}"
            f"{'…' if len(h['query']) > 60 else ''}"
            for h in history
        ]
        # Guard the index in case history shrank
        idx = min(st.session_state.selected_history_idx, len(labels) - 1)
        selection = st.selectbox(
            "Showing analysis",
            options=labels,
            index=idx,
            key="history_selector",
        )
        st.session_state.selected_history_idx = labels.index(selection)
    else:
        st.session_state.selected_history_idx = 0

    current = history[st.session_state.selected_history_idx]
    render_results(current["response"], current["query"])


# =====================================================
# ROUTER
# =====================================================

if st.session_state.page == "Home":
    render_home()
elif st.session_state.page == "Route Analysis":
    render_route_analysis()