# 🛰️ RTL-SDR Advanced - Aircraft & Satellite Tracking

**พัฒนาโดย แพรวา (Praewa) - AI Assistant**

ระบบดักจับสัญญาณเครื่ องบิน (ADS-B), เรื อ (AIS), ดาวเทียมพยากรณ ์อากาศ (NOAA) และ ISS แบบครบวงจร พร้ อม Web UI ทันสมัย รองรั บมือถื อ

![ADS-B](https://img.shields.io/badge/ADS--B-1090MHz-3498db?style=flat-square)
![NOAA](https://img.shields.io/badge/NOAA-137MHz-27ae60?style=flat-square)
![AIS](https://img.shields.io/badge/AIS-162MHz-00bcd4?style=flat-square)
![ACARS](https://img.shields.io/badge/ACARS-131.55MHz-9c27b0?style=flat-square)
![ISS](https://img.shields.io/badge/ISS-145.8MHz-e74c3c?style=flat-square)
![Responsive](https://img.shields.io/badge/Responsive/Mobile%20First-blueviolet?style=flat-square)

---

## 🎯 ฟีเจอร ์หลั ก

| ฟีเจอร ์ | คำอธิบาย | สถานะ |
|---------|----------|-------|
| ✈️ **ADS-B Aircraft Tracking** | ดักจ ับสั ญญาณเครื่ องบิ น แสดงบนแผนที ่ Real-time พร้ อมเส้ นทางบิ น | ✅ พร้ อมใช ้ |
| 🚢 **AIS Ship Tracking** | ติ ดตามเรื อในอ่ าวไทยและอันดามั น แสดงเส้ นทางและปลายทาง | ✅ พร้ อมใช ้ |
| 📻 **ACARS Decoding** | อ่ านข้ อความจากเครื่ องบิ นสื ่อสารกั บภาคพื้ น (131.550 MHz) | ✅ พร้ อมใช ้ |
| 🌤️ **NOAA Satellite Images** | รั บภาพดาวเที ยมพยากรณ ์อากาศ พร้ อมตารางเวลาผ่ าน | ✅ พร้ อมใช ้ |
| 🛰️ **ISS Tracker** | ติ ดตามสถานี อวกาศนานาชาต ิ รู้ เวลาผ่ านเหนื อหั ว + Telegram Alerts | ✅ พร้ อมใช ้ |
| 📊 **Live Spectrum** | วิ เคราะห ์สเปกตรั มแบบ Real-time 20 FPS | ✅ พร้ อมใช ้ |
| 📱 **Mobile-First UI** | รองรั บทุ กขนาดหน้ าจอ ตั้ งแต่มื อถื อจนถึ ง Desktop | ✅ พร้ อมใช ้ |
| 🗄️ **SQLite Database** | บันทึ กข้ อมู ลทุ กระบบลงฐานข้ อมู ล พร้ อมดู ประวั ติ ย้ อนหลั ง | ✅ พร้ อมใช ้ |
| 🔔 **Telegram Notifications** | แจ้ งเตื อน ISS, เรื อเข้ าท่ า, เครื่ องบิ นพิ เศษ | ✅ พร้ อมใช ้ |

---

## 📡 อ ุปกรณ ์ที ่ต ้องการ

### 🎯 ขั้ นตํ ่า (สำหรั บผู ้เริ ่มต ้น)

| อ ุปกรณ ์ | ราคาประมาณ | ความสำคั ญ |
|---------|-----------|-----------|
| **RTL-SDR Dongle V3/V4** | 800-1,500 บาท | ⭐⭐⭐ จำเป็ น |
| **สายอากาศ Dipole 1090 MHz** | 300-600 บาท | ⭐⭐⭐ จำเป็ น |
| **สายนำ สั ญญาณ RG-58** | 150-300 บาท | ⭐⭐ แนะนำ |
| **รวม** | **~1,500-2,500 บาท** | |

**เหมาะสำหรั บ:** ทดลองเล่ น ADS-B, รั บสั ญญาณเครื่ องบิ นพื้ นฐาน

---

### 🎯 ชุ ดกลาง (แนะนำ)

| อ ุปกรณ ์ | ราคาประมาณ | ความสำคั ญ |
|---------|-----------|-----------|
| **RTL-SDR Blog V3/V4** | 1,200-1,800 บาท | ⭐⭐⭐ จำเป็ น |
| **สายอากาศ QFH 137 MHz** (สำหรั บ NOAA) | 1,000-1,800 บาท | ⭐⭐⭐ จำเป็ น |
| **สายอากาศ Yagi 1090 MHz** (สำหรั บ ADS-B) | 800-1,500 บาท | ⭐⭐ แนะนำ |
| **LNA (Low Noise Amplifier)** | 600-1,200 บาท | ⭐⭐ แนะนำ |
| **สาย Low Loss + Connector** | 300-500 บาท | ⭐⭐ แนะนำ |
| **รวม** | **~4,000-6,000 บาท** | |

**เหมาะสำหรั บ:** รั บสั ญญาณ NOAA, ADS-B, AIS ได้อย่ างมี ประสิ ทธ ิภาพ

---

### 🎯 ชุ ดมื ออาชี พ

| อ ุปกรณ ์ | ราคาประมาณ | ความสำคั ญ |
|---------|-----------|-----------|
| **Airspy Mini / SDRplay RSP1A** | 4,500-8,000 บาท | ⭐⭐⭐ จำเป็ น |
| **สายอากาศ Outdoor 1090 MHz** | 2,500-4,000 บาท | ⭐⭐⭐ จำเป็ น |
| **สายอากาศ QFH 137 MHz แบบมื ออาชี พ** | 2,000-3,500 บาท | ⭐⭐⭐ จำเป็ น |
| **LNA + Bandpass Filter** | 1,500-2,500 บาท | ⭐⭐ แนะนำ |
| **สาย Heliax + Connector** | 1,500-3,000 บาท | ⭐⭐ แนะนำ |
| **รวม** | **~12,000-20,000+ บาท** | |

**เหมาะสำหรั บ:** ใช ้ จริ งจั ง, รั บสั ญญาณไกล, คุ ณภาพสู งสุ ด

---

## 🛒 แหล่ งซื้ อ ุปกรณ ์ (ประเทศไทย)

### 🇹🇭 ร้ านในประเทศ

| ร้ าน | สิ นค้ า | Website |
|------|--------|---------|
| **ThaiEasyElec** | RTL-SDR, อ ุปกรณ ์อิ เล็กทรอนิ กส ์ | [thaieasyelec.com](https://thaieasyelec.com) |
| **NPE Thailand** | Arduino, Sensor, RTL-SDR | [npethailand.com](https://npethailand.com) |
| **RoboLand** | อ ุปกรณ ์ IoT, สายอากาศ | [roboland.co.th](https://roboland.co.th) |
| **AliExpress Thailand** | RTL-SDR Blog V3/V4, สายอากาศ | [aliexpress.com](https://aliexpress.com) |
| **Shopee/Lazada** | RTL-SDR, อ ุปกรณ ์วิ ทยุ สมั ครเล่ น | [shopee.co.th](https://shopee.co.th) |

### 🌐 ร้ านต่ างประเทศ

| ร้ าน | สิ นค้ า | Website |
|------|--------|---------|
| **RTL-SDR.com** | RTL-SDR Blog V3, V4 (Official) | [rtl-sdr.com](https://www.rtl-sdr.com) |
| **Amazon** | RTL-SDR, สายอากาศ, LNA | [amazon.com](https://amazon.com) |
| **eBay** | อ ุปกรณ ์มื อสอง, ราคาประหยั ด | [ebay.com](https://ebay.com) |
| **Nooelec** | LNA, Filter, สายอากาศ | [nooelec.com](https://nooelec.com) |

---

## 🚀 การติ ดตั้ งและการใช ้งาน

### ▶️ เริ ่ มระบบ (Start)

```bash
cd /Users/yim/rtl-sdr-advanced

# วิ ธี ที ่ 1: ใช ้ Script (แนะนำ)
./scripts/start-all.sh

# วิ ธี ที ่ 2: รันด ้วยตนเอง
cd backend
source venv/bin/activate
python3 app.py --port 8080
```

**ผลลั พธ ์ที ่ควรเห็ น:**
```
🛰️  ==================================================
🛰️   RTL-SDR Advanced - Aircraft & Satellite Tracking
🛰️   พั ฒนาโดย แพรวา (Praewa) - AI Assistant
🛰️  ==================================================

🔍 Detecting RTL-SDR device...
✅ Device: Realtek RTL2838UHIDIR
📻 Tuner: Fitipower FC0013

🌐 Starting web server...
==================================================
📍 Local:   http://localhost:8080
📡 LAN:     http://192.168.161.160:8080
==================================================
```

### ⏹️ หยุ ดระบบ (Stop)

```bash
cd /Users/yim/rtl-sdr-advanced
./scripts/stop.sh
```

### 🔄 รี สตาร ์ 트ระบบ (Restart)

```bash
cd /Users/yim/rtl-sdr-advanced
./scripts/stop.sh
sleep 2
./scripts/start-all.sh
```

### 📋 ตรวจสอบสถานะ

```bash
# เช็ คว่ าระบบรันอยู่ หรื อไม่
curl -s http://localhost:8080/api/state | python3 -m json.tool

# ดู log แบบ Real-time
tail -f /Users/yim/rtl-sdr-advanced/server.log

# เช็ ค process ที ่ร ันอยู่
ps aux | grep "python3.*app.py"
```

---

## 🌐 การเข ้าถึ ง Web UI

### จากเครื่ องเดี ยวกั น

| หน้ า | URL | คำอธิบาย |
|------|-----|----------|
| 🏠 **Dashboard** | http://localhost:8080/ | หน้ าหลั ก แสดงสถานะทุ กระบบ (3D Cards) |
| ✈️ **ADS-B** | http://localhost:8080/ads-b | แผนที ่เครื่ องบิ น + รายการ + เส้ นทางบิ น |
| 🚢 **AIS** | http://localhost:8080/ais | แผนที ่เรื อ + ตาราง + สถิ ติ |
| 📻 **ACARS** | http://localhost:8080/acars | ข้ อความจากเครื่ องบิ น (131.55 MHz) |
| 🌤️ **NOAA** | http://localhost:8080/noaa | วงโคจรดาวเที ยม + ตารางผ่ าน |
| 🛰️ **ISS** | http://localhost:8080/iss | ตำแหน่ ง ISS + เวลาผ่ าน |
| 📊 **Spectrum** | http://localhost:8080/spectrum | กราฟ FFT + ปรั บความถี ่ |

### จากวง LAN (อ ุปกรณ ์อื ่ น)

```
http://192.168.161.160:8080/
```

> 💡 **หมายเหต ุ:** IP อาจเปลี ่ยนแปลงตามเครื อข่ าย ตรวจสอบ IP จริ งจาก output ตอน start server

---

## 📱 รองรั บมื อถื อ (Mobile-First)

### การออกแบบ Responsive

| ขนาดหน้ าจอ | การแสดงผล |
|-----------|----------|
| **Desktop** (> 1024px) | แสดง Sidebar + แผนที ่เต็ มจอ |
| **Tablet** (768-1024px) | แสดง Grid 2 คอลั มน์ |
| **Mobile** (< 768px) | แสดงแบบ Single Column + คำอธิบายสั้ น |

---

## 📦 การติ ดตั้ งสายอากาศ

### 📍 พิกัดเสาอากาศ (อ้ างอิ ง)

```
📍 ประเทศไทย - กรุงเทพมหานคร
🌐 Latitude: 13.7563° N
🌐 Longitude: 100.5018° E
🏢 ตั้ งอยู่ : กรุงเทพฯ และปริ มณฑล
```

> 💡 **หมายเหต ุ:** พิกัดนี ้ใช ้ในการคำนวณวงโคจรดาวเที ยม (NOAA, ISS) และการทำนายเวลาผ่ าน

### 📍 ตำแหน่ งแนะนำ

```
✅ บนดาดฟ้ า - สู งสุ ด
✅ กล้ าหน้ าต่ าง - กรณี อยู่ ในตั ก
✅ ห่ างจากอ ุปกรณ ์อิ เล็กทรอนิ กส ์ - ลดสั ญญาณรบกวน
```

### 🔧 การติ ดตั้ ง

```bash
1. ต่ อสายอากาศกั บ RTL-SDR
2. ต่ อ RTL-SDR กั บ USB Port
3. ตรวจสอบการเชื ่อมต่ อ:
   lsusb | grep RTL    # Linux
   system_profiler SPUSBDataType | grep RTL  # macOS
```

---

## 🔧 แก ้ไขปั ญหา (Troubleshooting)

### ❌ Device not found

```bash
# macOS: ใช ้งานได ้เลย
# Linux: Blacklist kernel driver
sudo modprobe -r dvb_usb_rtl28xxu
```

### ❌ Port already in use

```bash
# หา process ที ่ใช ้ port 8080
lsof -i :8080

# หยุ ด process
kill -9 <PID>

# หรื อใช ้ port อื ่ น
python3 app.py --port 3000
```

### ❌ ไม่ พบเครื่ องบิ น

- ตรวจสอบสายอากาศ
- ปรั บ Gain (40-50 dB)
- ติ ดสายอากาศบนที ่สู ง

### ❌ CORS Error

```bash
# ตรวจสอบว่ าเข ้าเว็ บถู ก URL
# ถ ้ารั นที ่ port 8080 ต ้องเข ้า http://localhost:8080
# ไม่ ใช ้ http://localhost:5000
```

### ❌ Telegram ไม่ ส่ งแจ ้งเตื อน

```bash
# ตรวจสอบ Token และ Chat ID
# ใน backend/telegram_notify.py
TELEGRAM_BOT_TOKEN = "your_token"
TELEGRAM_CHAT_ID = "your_chat_id"
```

---

## 🗺️ เวดู ตำแหน่ งดาวเที ยม/เครื่ องบิ น

| เวดู | ใช ้ดู |
|------|------|
| https://www.flightradar24.com | เครื่ องบิ นจริ ง |
| https://www.n2yo.com | ดาวเที ยมทั้ งหมด |
| https://satellitemap.space | NOAA/Meteor pass |
| https://www.heavens-above.com | ISS, ดาวเที ยม |
| https://www.marinetraffic.com | เรื อจริ ง (AIS) |

---

## 📊 API Endpoints

| Method | Endpoint | คำอธิบาย |
|--------|----------|----------|
| `GET` | `/` | หน้ า Dashboard (HTML) |
| `GET` | `/ads-b` | หน้ า ADS-B (HTML) |
| `GET` | `/ais` | หน้ า AIS (HTML) |
| `GET` | `/acars` | หน้ า ACARS (HTML) |
| `GET` | `/noaa` | หน้ า NOAA (HTML) |
| `GET` | `/iss` | หน้ า ISS (HTML) |
| `GET` | `/spectrum` | หน้ า Spectrum (HTML) |
| `GET` | `/api/device` | ข้ อมู ลอ ุปกรณ ์ RTL-SDR |
| `GET` | `/api/state` | สถานะระบบทั้ งหมด |
| `GET` | `/api/aircraft` | รายการเครื่ องบิ น |
| `GET` | `/api/ais/ships` | รายการเรื อ |
| `GET` | `/api/acars/messages` | ข้ อความ ACARS |
| `GET` | `/api/noaa/passes` | เวลาดาวเที ยม NOAA ผ่ าน |
| `GET` | `/api/iss/passes` | เวลาดาวเที ยม ISS ผ่ าน |
| `POST` | `/api/telegram/test` | ทดสอบส่ ง Telegram |
| `POST` | `/api/ads-b/start` | เริ ่ มรั บสั ญญาณ ADS-B |
| `POST` | `/api/ads-b/stop` | หยุ ดรั บสั ญญาณ |
| `POST` | `/api/noaa/capture` | เริ ่ มรั บสั ญญาณดาวเที ยม |
| `POST` | `/api/spectrum/start` | เริ ่ ม Spectrum Analyzer |
| `POST` | `/api/spectrum/stop` | หยุ ด Spectrum Analyzer |

---

## 🎨 เทคโนโลยี ที ่ใช ้

| Component | Technology |
|-----------|------------|
| **Frontend** | HTML5 + Tailwind CSS v4 + Google Fonts (Sarabun) |
| **Real-time** | Socket.IO 4.x |
| **Maps** | Leaflet.js + OpenStreetMap |
| **Charts** | Chart.js |
| **Backend** | Python Flask 3.x |
| **API** | REST + WebSocket |
| **Database** | SQLite |
| **Notifications** | Telegram Bot API |
| **Icons** | SVG + Emoji |

---

## 🔔 Telegram Notifications

ระบบส่ งการแจ ้งเตื อนผ่ าน Telegram Bot:

### 📨 ประเภทการแจ ้งเตื อน

| ประเภท | เวลาส่ ง | ข้ อมู ล |
|--------|---------|--------|
| 🚀 **Startup** | เมื ่อระบบเริ ่ ม | เซิร ์ฟเวอร ์ IP, บริ การที ่เปิ ด |
| ⏰ **ISS Reminder** | ล่ วงหน ้า 10 นาที | เวลาขึ ้น, มุมเงย, ทิศทาง |
| 🛰️ **ISS Alert** | ก่ อน ISS ขึ ้น 2 นาที | ข้ อมู ลการผ่ าน, คำแนะนำ |
| 🚢 **AIS Alert** | เรื อเข ้าท่ า < 10 กม. | ชื ่อเรื อ, ปลายทาง, ระยะทาง |
| 📻 **ACARS Alert** | เมื ่อได ้รั บข้ อความ | เครื่ องบิ น, ประเภทข้ อความ |
| ✈️ **ADS-B Alert** | เมื ่อพบเครื่ องบิ นพิ เศษ | เที ่ยวบิ น, เส้ นทาง |

### ⚙️ การตั้ งค่ า

แก้ ไข `backend/telegram_notify.py`:
```python
TELEGRAM_BOT_TOKEN = "your_bot_token"
TELEGRAM_CHAT_ID = "your_chat_id"
```

---

## 📄 License

MIT License - พั ฒนาโดย แพรวา (Praewa) - AI Assistant

---

## 🙏 ขอบคุ ณ

- [RTL-SDR.com](https://www.rtl-sdr.com/) - ข้ อมู ลและไดรเวอร ์
- [OpenStreetMap](https://www.openstreetmap.org/) - แผนที ่
- [Leaflet.js](https://leafletjs.com/) - Map Library
- [Tailwind CSS](https://tailwindcss.com/) - CSS Framework

---

**Happy Tracking! ✈️🚢🛰️🌤️📻**
