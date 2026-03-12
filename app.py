import streamlit as st
from datetime import datetime
import pytz
import requests
from dotenv import load_dotenv
import os

# .envファイルを読み込む
load_dotenv()
UNSPLASH_ACCESS_KEY = os.getenv("UNSPLASH_ACCESS_KEY")

# =====================
# 設定（都市の情報）
# =====================
CITIES = {
    "🗼 東京": {
        "timezone": "Asia/Tokyo",
        "latitude": 35.68,
        "longitude": 139.69,
    },
    "🏔 グルノーブル": {
        "timezone": "Europe/Paris",
        "latitude": 45.19,
        "longitude": 5.72,
    },
}

# 指定された写真ID
PHOTO_IDS = {
    "morning":   "P3SWMc6wLOQ",
    "afternoon": "XGKaRnWjv1c",
    "evening":   "YLWEDIeQCYs",
    "night":     "XE2RmuV6ed0",
}

# =====================
# 時間帯を判定
# =====================
def get_time_of_day(hour):
    if 5 <= hour < 8:
        return "morning"
    elif 8 <= hour < 17:
        return "afternoon"
    elif 17 <= hour < 20:
        return "evening"
    else:
        return "night"

# =====================
# 天気コードを絵文字に変換
# =====================
def get_weather_emoji(code):
    if code == 0:
        return "☀️ 快晴"
    elif code in [1, 2, 3]:
        return "⛅ 曇り"
    elif code in [51, 53, 55, 61, 63, 65]:
        return "🌧 雨"
    elif code in [71, 73, 75]:
        return "🌨 雪"
    elif code in [95, 96, 99]:
        return "⛈ 雷雨"
    else:
        return "🌤 その他"

# =====================
# 天気データを取得
# =====================
def get_weather(lat, lon):
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&current=temperature_2m,weather_code"
        f"&daily=temperature_2m_max,temperature_2m_min"
        f"&timezone=auto"
    )
    response = requests.get(url)
    data = response.json()
    return {
        "temp": data["current"]["temperature_2m"],
        "weather_code": data["current"]["weather_code"],
        "temp_max": data["daily"]["temperature_2m_max"][0],
        "temp_min": data["daily"]["temperature_2m_min"][0],
    }

# =====================
# 画像URLを取得（起動時に1回だけ実行）
# =====================
@st.cache_data
def get_all_image_urls():
    urls = {}
    headers = {"Authorization": f"Client-ID {UNSPLASH_ACCESS_KEY}"}
    for time_of_day, photo_id in PHOTO_IDS.items():
        url = f"https://api.unsplash.com/photos/{photo_id}"
        response = requests.get(url, headers=headers)
        data = response.json()
        urls[time_of_day] = data["urls"]["regular"]
    return urls

# =====================
# CSS
# =====================
st.markdown("""
<style>
.iphone-card {
    border-radius: 40px;
    padding: 50px 35px;
    margin: 10px;
    box-shadow: 0 20px 60px rgba(0,0,0,0.4);
    border: 1px solid rgba(255,255,255,0.15);
    color: white;
    text-align: center;
    min-height: 700px;
    background-size: cover;
    background-position: center;
    position: relative;
    overflow: hidden;
}
.iphone-overlay {
    position: absolute;
    top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(0,0,0,0.45);
    border-radius: 40px;
}
.iphone-content {
    position: relative;
    z-index: 1;
}
.iphone-city {
    font-size: 1.8rem;
    font-weight: 600;
    letter-spacing: 2px;
    opacity: 0.95;
    margin-bottom: 8px;
}
.iphone-time {
    font-size: 6rem;
    font-weight: 700;
    letter-spacing: -2px;
    line-height: 1;
    margin: 15px 0;
}
.iphone-date {
    font-size: 1.1rem;
    opacity: 0.75;
    margin-bottom: 25px;
}
.iphone-weather {
    font-size: 2rem;
    margin: 20px 0;
}
.iphone-temp {
    font-size: 3.8rem;
    font-weight: 700;
    margin: 8px 0;
}
.iphone-minmax {
    font-size: 1.2rem;
    opacity: 0.85;
    margin-top: 15px;
    line-height: 2;
}
.iphone-divider {
    border: none;
    border-top: 1px solid rgba(255,255,255,0.3);
    margin: 20px 0;
}
</style>
""", unsafe_allow_html=True)

# =====================
# 画像URLを起動時に取得
# =====================
image_urls = get_all_image_urls()

# =====================
# 画面表示
# =====================
st.title("🌍 東京 vs グルノーブル")
st.caption("アクセスした時点のリアルタイム情報です")

col1, col2 = st.columns(2)
columns = [col1, col2]

for i, (city_name, info) in enumerate(CITIES.items()):
    tz = pytz.timezone(info["timezone"])
    now = datetime.now(tz)
    time_str = now.strftime("%H:%M")
    date_str = now.strftime("%Y年%m月%d日 %A")
    hour = now.hour

    weather = get_weather(info["latitude"], info["longitude"])
    emoji = get_weather_emoji(weather["weather_code"])

    # 東京の時間帯で背景画像を決定
    tokyo_tz = pytz.timezone("Asia/Tokyo")
    tokyo_hour = datetime.now(tokyo_tz).hour
    time_of_day = get_time_of_day(tokyo_hour)
    image_url = image_urls[time_of_day]

    card_html = f"""
    <div class="iphone-card" style="background-image: url('{image_url}');">
        <div class="iphone-overlay"></div>
        <div class="iphone-content">
            <div class="iphone-city">{city_name}</div>
            <div class="iphone-time">{time_str}</div>
            <div class="iphone-date">{date_str}</div>
            <hr class="iphone-divider">
            <div class="iphone-weather">{emoji}</div>
            <div class="iphone-temp">{weather["temp"]}℃</div>
            <div class="iphone-minmax">最高 {weather["temp_max"]}℃<br>最低 {weather["temp_min"]}℃</div>
        </div>
    </div>
    """
    with columns[i]:
        st.markdown(card_html, unsafe_allow_html=True)