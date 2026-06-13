#!/usr/bin/env python3
"""
Telegram Notification Module
ส่งการแจ้งเตือนผ่าน Telegram Bot
"""

import requests
from datetime import datetime

# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN = "8292235735:AAEwhwwnrhqCzNLFm1zQc8yLp4mDXe5hDqk"
TELEGRAM_CHAT_ID = "1316131695"

def send_telegram_message(message, parse_mode="HTML"):
    """ส่งข้อความไป Telegram"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": parse_mode
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        result = response.json()
        
        if result.get("ok"):
            print(f"✅ [Telegram] ส่งสำเร็จ")
            return True
        else:
            print(f"❌ [Telegram] ส่งล้มเหลว: {result}")
            return False
            
    except Exception as e:
        print(f"❌ [Telegram] Error: {e}")
        return False


def send_iss_alert(iss_pass):
    """ส่งการแจ้งเตือน ISS จะผ่าน"""
    aos_time = iss_pass.get("aos", "")
    los_time = iss_pass.get("los", "")
    max_elevation = iss_pass.get("max_elevation", 0)
    visible = iss_pass.get("visible", False)
    
    try:
        if isinstance(aos_time, str):
            aos_dt = datetime.fromisoformat(aos_time.replace("Z", "+00:00"))
            los_dt = datetime.fromisoformat(los_time.replace("Z", "+00:00"))
        else:
            aos_dt = aos_time
            los_dt = los_time
        
        aos_str = aos_dt.strftime("%d/%m/%Y %H:%M น.")
        los_str = los_dt.strftime("%H:%M น.")
        duration = int((los_dt - aos_dt).total_seconds() / 60)
    except:
        aos_str = str(aos_time)
        los_str = str(los_time)
        duration = 10
    
    visibility_text = "มองเห็นได้ (กลางคืน)" if visible else "มองเห็นยาก (กลางวัน)"
    visibility_emoji = "👁️" if visible else "🌞"
    
    message = f"""
🛰️ <b>ISS จะผ่านท้องฟ้า!</b>

📅 <b>วันที่:</b> {aos_str} - {los_str}
⏱️ <b>ระยะเวลา:</b> {duration} นาที
📐 <b>มุมเงยสูงสุด:</b> {max_elevation}°
{visibility_emoji} <b>สถานะ:</b> {visibility_text}

💡 <b>คำแนะนำ:</b>
- มองไปทางทิศที่ ISS จะขึ้น
- ISS จะเคลื่อนที่เร็วและสว่าง
- ถ่ายรูปได้โดยไม่ต้องใช้กล้องพิเศษ

📍 พิกัด: กรุงเทพฯ (13.7563°N, 100.5018°E)
    """.strip()
    
    return send_telegram_message(message)


def send_iss_reminder(iss_pass, minutes_before=10):
    """แจ้งเตือนล่วงหน้าก่อน ISS จะผ่าน"""
    aos_time = iss_pass.get("aos", "")
    max_elevation = iss_pass.get("max_elevation", 0)
    visible = iss_pass.get("visible", False)
    
    try:
        if isinstance(aos_time, str):
            aos_dt = datetime.fromisoformat(aos_time.replace("Z", "+00:00"))
        else:
            aos_dt = aos_time
        
        time_until = aos_dt - datetime.now()
        minutes_until = int(time_until.total_seconds() / 60)
        
        if minutes_until <= 0:
            return False
            
        aos_str = aos_dt.strftime("%H:%M น.")
    except:
        return False
    
    visibility_text = "ใช่ (กลางคืน)" if visible else "ยาก (กลางวัน)"
    visibility_emoji = "👁️" if visible else "🌞"
    
    message = f"""
⏰ <b>เตือน! ISS จะขึ้นใน {minutes_until} นาที</b>

🕐 <b>เวลาขึ้น:</b> {aos_str}
📐 <b>มุมเงยสูงสุด:</b> {max_elevation}°
{visibility_emoji} <b>มองเห็นได้:</b> {visibility_text}

🚀 รีบเตรียมกล้องให้พร้อม!
    """.strip()
    
    return send_telegram_message(message)


def send_noaa_alert(satellite_name, aos_time, max_elevation):
    """ส่งการแจ้งเตือนดาวเทียม NOAA"""
    try:
        if isinstance(aos_time, str):
            aos_dt = datetime.fromisoformat(aos_time.replace("Z", "+00:00"))
        else:
            aos_dt = aos_time
        
        aos_str = aos_dt.strftime("%d/%m/%Y %H:%M น.")
    except:
        aos_str = str(aos_time)
    
    message = f"""
📡 <b>NOAA Satellite Pass</b>

🛰️ <b>ดาวเทียม:</b> {satellite_name}
📅 <b>เวลา:</b> {aos_str}
📐 <b>มุมเงยสูงสุด:</b> {max_elevation}°

🎯 <b>คำแนะนำ:</b>
- ตั้งสายอากาศไปทางทิศที่ดาวเทียมจะขึ้น
- เปิดโปรแกรม SDR รับสัญญาณ APT
- จะได้ภาพสภาพอากาศจากดาวเทียม

📍 พิกัด: กรุงเทพฯ
    """.strip()
    
    return send_telegram_message(message)


def send_ais_alert(ship):
    """ส่งการแจ้งเตือนเรือกำลังเข้าท่า"""
    from ais_tracker import get_port_info
    
    port_info = get_port_info(ship['destination'])
    
    message = f"""
🚢 <b>เรือกำลังเข้าท่า!</b>

🚢 <b>ชื่อเรือ:</b> {ship['name']}
📋 <b>ประเภท:</b> {ship['type_th']}
🚩 <b>ธงชาติ:</b> {ship['flag']}
📍 <b>ท่าหมายปลาย:</b> {port_info.get('name', ship['destination'])}
📏 <b>ระยะทาง:</b> {ship['distance_to_port']} กม.
⚡ <b>ความเร็ว:</b> {ship['speed']} นอต
🧭 <b>ทิศทาง:</b> {ship['course']}°

📊 <b>ข้อมูลเรือ:</b>
• ความยาว: {ship['length']} ม.
• ความกว้าง: {ship['width']} ม.
• กินน้ำลึก: {ship['draft']} ม.

📍 พิกัดปัจจุบัน: {ship['lat']:.4f}, {ship['lon']:.4f}
    """.strip()
    
    return send_telegram_message(message)


def send_startup_notification():
    """ส่งข้อความแจ้งเตือนเมื่อระบบเริ่มต้น"""
    message = f"""
🚀 <b>RTL-SDR Advanced เริ่มทำงานแล้ว!</b>

📅 <b>เวลา:</b> {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}
📍 <b>เซิร์ฟเวอร์:</b> 192.168.161.160:8080

🛰️ <b>บริการที่เปิด:</b>
• ✈️ ADS-B Aircraft Tracking
• 📡 NOAA Satellite Reception
• 🛰️ ISS Tracker
• 🚢 AIS Ship Tracking
• 📊 Spectrum Analyzer

🔔 <b>Telegram Notifications:</b> เปิดใช้งานแล้ว
    """.strip()
    
    return send_telegram_message(message)


def send_ads_b_alert(aircraft):
    """ส่งการแจ้งเตือนเมื่อพบเครื่องบินที่น่าสนใจ"""
    flight = aircraft.get("flight", "Unknown")
    altitude = aircraft.get("altitude", 0)
    speed = aircraft.get("speed", 0)
    origin = aircraft.get("origin_name", "")
    dest = aircraft.get("destination_name", "")
    lat = aircraft.get("lat", 0)
    lon = aircraft.get("lon", 0)
    
    message = f"""
✈️ <b>พบเครื่องบิน!</b>

🛫 <b>เที่ยวบิน:</b> {flight}
📍 <b>เส้นทาง:</b> {origin} → {dest}
📏 <b>ความสูง:</b> {altitude:,} ฟุต
⚡ <b>ความเร็ว:</b> {speed} knots

📍 <b>พิกัดปัจจุบัน:</b> {lat:.4f}°, {lon:.4f}°

📡 <b>ความถี่:</b> 1090 MHz (ADS-B)
    """.strip()
    
    return send_telegram_message(message)


def send_acars_alert(message_data):
    """ส่งการแจ้งเตือนเมื่อได้รับข้อความ ACARS"""
    label = message_data.get("label", "")
    aircraft = message_data.get("aircraft", "")
    msg_type = message_data.get("type", "")
    timestamp = message_data.get("timestamp_str", "")
    signal = message_data.get("signal_strength", 0)
    
    message = f"""
📻 <b>ได้รับข้อความ ACARS!</b>

✈️ <b>เครื่องบิน:</b> {aircraft}
🏷️ <b>Label:</b> {label}
📋 <b>ประเภท:</b> {msg_type}
🕐 <b>เวลา:</b> {timestamp}
📡 <b>ความแรงสัญญาณ:</b> {signal} dB
📍 <b>ความถี่:</b> 131.550 MHz
    """.strip()
    
    return send_telegram_message(message)
