# 🛰️ RTL-SDR Advanced - Aircraft & Satellite Tracking

**พัฒนาโดย แพรวา (Praewa) - AI Assistant**

ระบบดักจับสัญญาณเครื่องบิน (ADS-B) และดาวเทียมพยากรณ์อากาศ (NOAA) แบบครบวงจร พร้อม Web UI ทันสมัย รองรับมือถือ

![ADS-B](https://img.shields.io/badge/ADS--B-1090MHz-3498db?style=flat-square)
![NOAA](https://img.shields.io/badge/NOAA-137MHz-27ae60?style=flat-square)
![ISS](https://img.shields.io/badge/ISS-145.8MHz-e74c3c?style=flat-square)
![Responsive](https://img.shields.io/badge/Responsive-Mobile%20First-blueviolet?style=flat-square)

---

## 🎯 ฟีเจอร์หลัก

| ฟีเจอร์ | คำอธิบาย | สถานะ |
|---------|----------|-------|
| ✈️ **ADS-B Aircraft Tracking** | ดักจับสัญญาณเครื่องบินแสดงบนแผนที่แบบ Real-time | ✅ พร้อมใช้ |
| 🌤️ **NOAA Satellite Images** | รับภาพดาวเทียมพยากรณ์อากาศ พร้อมตารางเวลาผ่าน | ✅ พร้อมใช้ |
| 🛰️ **ISS Tracker** | ติดตามสถานีอวกาศนานาชาติ รู้เวลาผ่านเหนือหัว | ✅ พร้อมใช้ |
| 📊 **Live Spectrum** | วิเคราะห์สเปกตรัมแบบ Real-time 20 FPS | ✅ พร้อมใช้ |
| 📱 **Mobile-First UI** | รองรับทุกขนาดหน้าจอ ตั้งแต่มือถือจนถึง Desktop | ✅ พร้อมใช้ |
| 🗄️ **SQLite Database** | บันทึกข้อมูลทุกระบบลงฐานข้อมูล พร้อมดูประวัติย้อนหลัง | ✅ พร้อมใช้ |

---

## 📁 โครงสร้างโปรเจค

```
rtl-sdr-advanced/
├── backend/                  # Python Flask + Socket.IO API
│   ├── app.py               # เซิร์ฟเวอร์หลัก
│   ├── requirements.txt     # Python dependencies
│   └── venv/                # Virtual environment (auto-created)
│
├── frontend/                 # Modern Web UI (Tailwind CSS v4)
│   ├── index.html           # 🏠 Dashboard หลัก - แสดงสถานะทุกระบบ
│   ├── ads-b.html           # ✈️ ติดตามเครื่องบิน - แผนที่ + รายการ
│   ├── noaa.html            # 🌤️ ภาพดาวเทียม - วงโคจร + ตารางผ่าน
│   ├── iss.html             # 🛰️ ติดตาม ISS - ตำแหน่ง + เวลาผ่าน
│   └── spectrum.html        # 📊 Spectrum Analyzer - กราฟ FFT + ปรับความถี่
│
├── scripts/                  # Helper Scripts
│   ├── start-all.sh         # 🚀 เริ่มระบบทั้งหมด
│   └── stop.sh              # 🛑 หยุดระบบ
│
└── data/                     # ข้อมูลที่บันทึก (auto-created)
    ├── flights/             # ข้อมูลเครื่องบิน
    ├── images/              # ภาพดาวเทียม
    └── logs/                # Log ไฟล์
```

---

## 🚀 วิธีการใช้งาน (Start / Stop)

### ▶️ เริ่มระบบ (Start)

```bash
cd /Users/yim/rtl-sdr-advanced

# วิธีที่ 1: ใช้ Script (แนะนำ)
./scripts/start-all.sh

# วิธีที่ 2: รันด้วยตนเอง
cd backend
source venv/bin/activate
python3 app.py --port 8080
```

**ผลลัพธ์ที่ควรเห็น:**
```
🛰️  ==================================================
🛰️   RTL-SDR Advanced - Aircraft & Satellite Tracking
🛰️   พัฒนาโดย แพรวา (Praewa) - AI Assistant
🛰️  ==================================================

🔍 Detecting RTL-SDR device...
✅ Device: Realtek RTL2838UHIDIR
📻 Tuner: Fitipower FC0013

🌐 Starting web server...
==================================================
📍 Local:   http://localhost:8080
📡 LAN:     http://192.168.76.166:8080
==================================================

📊 Pages:
   Dashboard:  http://localhost:8080/
   ADS-B:      http://localhost:8080/ads-b
   NOAA:       http://localhost:8080/noaa
   ISS:        http://localhost:8080/iss
   Spectrum:   http://localhost:8080/spectrum
```

### ⏹️ หยุดระบบ (Stop)

```bash
cd /Users/yim/rtl-sdr-advanced

# วิธีที่ 1: ใช้ Script (แนะนำ)
./scripts/stop.sh

# วิธีที่ 2: หยุดด้วยตนเอง
pkill -f "python3.*app.py"
```

### 🔄 รีสตาร์ทระบบ (Restart)

```bash
cd /Users/yim/rtl-sdr-advanced
./scripts/stop.sh
sleep 2
./scripts/start-all.sh
```

### 📋 ตรวจสอบสถานะ

```bash
# เช็คว่าระบบรันอยู่หรือไม่
curl -s http://localhost:8080/api/state | python3 -m json.tool

# ดู log แบบ Real-time
tail -f /Users/yim/rtl-sdr-advanced/server.log

# เช็ค process ที่รันอยู่
ps aux | grep "python3.*app.py"
```

---

## 🌐 การเข้าถึง Web UI

### จากเครื่องเดียวกัน

| หน้า | URL | คำอธิบาย |
|------|-----|----------|
| 🏠 **Dashboard** | http://localhost:8080/ | หน้าหลัก แสดงสถานะทุกระบบ |
| ✈️ **ADS-B** | http://localhost:8080/ads-b | แผนที่เครื่องบิน + รายการ |
| 🌤️ **NOAA** | http://localhost:8080/noaa | วงโคจรดาวเทียม + ตารางผ่าน |
| 🛰️ **ISS** | http://localhost:8080/iss | ตำแหน่ง ISS + เวลาผ่าน |
| 📊 **Spectrum** | http://localhost:8080/spectrum | กราฟ FFT + ปรับความถี่ |

### จากวง LAN (อุปกรณ์อื่น)

```
http://192.168.76.166:8080/
```

> 💡 **หมายเหตุ:** IP อาจเปลี่ยนแปลงตามเครือข่าย ตรวจสอบ IP จริงจาก output ตอน start server

---

## 📱 รองรับมือถือ (Mobile-First)

### การออกแบบ Responsive

| ขนาดหน้าจอ | การแสดงผล |
|-----------|----------|
| **Desktop** (> 1024px) | แสดง Sidebar + แผนที่เต็มจอ |
| **Tablet** (768-1024px) | แสดง Grid 2 คอลัมน์ |
| **Mobile** (< 768px) | แสดงแบบ Single Column + คำอธิบายสั้น |

### คำอธิบายแต่ละหน้า (ภาษาไทย)

#### 🏠 Dashboard
```
📌 หน้า Dashboard นี้ทำอะไรได้บ้าง?
✈️ ติดตามเครื่องบิน: เห็นจำนวนเครื่องบินที่ตรวจพบแบบ Real-time
🌤️ รับภาพดาวเทียม: ตรวจสอบเวลาดาวเทียม NOAA ผ่าน
🛰️ ติดตาม ISS: รู้เวลาที่ ISS จะผ่านเหนือหัว
📊 วิเคราะห์สเปกตรัม: ดูสัญญาณความถี่ต่างๆ
💡 คลิกที่การ์ดด้านล่างเพื่อเข้าสู่หน้าแต่ละระบบ
```

#### ✈️ ADS-B
```
📌 หน้านี้ทำอะไรได้บ้าง?
🗺️ แผนที่ Live: แสดงตำแหน่งเครื่องบินแบบ Real-time
📋 รายการเครื่องบิน: ดูรายชื่อ เที่ยวบิน ความสูง ความเร็ว
🔍 คลิกเพื่อซูม: คลิกรายชื่อเพื่อซูมไปตำแหน่งนั้น
▶️ Start/Stop: เริ่ม/หยุด การรับสัญญาณ ADS-B
```

#### 🌤️ NOAA
```
📌 หน้านี้ทำอะไรได้บ้าง?
🛰️ ตำแหน่งดาวเทียม: ดูวงโคจรของดาวเทียม NOAA แบบอนิเมชัน
📸 รับภาพ: กด Capture เพื่อบันทึกภาพจากดาวเทียม
📅 เวลาดาวเทียมผ่าน: เช็คว่าดาวเทียมจะผ่านกี่โมง กี่นาที
🖼️ ภาพที่บันทึก: ดูภาพสภาพอากาศที่ถ่ายจากอวกาศ
```

#### 🛰️ ISS
```
📌 หน้านี้ทำอะไรได้บ้าง?
🌍 แผนที่โลก: ดูตำแหน่งปัจจุบันของ ISS บนแผนที่
👁️ มองเห็นไหม: เช็คว่า ISS มองเห็นได้จากพื้นดินหรือไม่
⏰ เวลาดาวเทียมผ่าน: รู้ล่วงหน้าว่า ISS จะผ่านกี่โมง
📻 ความถี่วิทยุ: ข้อมูลความถี่สื่อสารกับ ISS (145.800 MHz)
```

#### 📊 Spectrum
```
📌 หน้านี้ทำอะไรได้บ้าง?
📈 กราฟ Real-time: ดูสเปกตรัมความถี่แบบ 20 FPS
🎛️ ปรับความถี่: เลื่อน Slider หรือกด Preset เพื่อเปลี่ยนความถี่
📊 วิเคราะห์สัญญาณ: ดู Peak Freq, Power, Noise Floor, SNR
⚡ Quick Modes: โหมดสำเร็จรูป ADS-B, NOAA, ISS, ISM
```

---

## 🛠️ การติดตั้ง (Installation)

### สำหรับ macOS (Homebrew)

```bash
# 1. ติดตั้ง RTL-SDR tools
brew install rtl-sdr

# 2. ติดตั้ง ADS-B decoder (optional)
brew install dump1090

# 3. ติดตั้ง Python dependencies
cd /Users/yim/rtl-sdr-advanced/backend
python3 -m venv venv
source venv/bin/activate
pip install flask flask-cors flask-socketio numpy scipy requests
```

### สำหรับ Linux (Ubuntu/Debian)

```bash
# 1. ติดตั้ง RTL-SDR tools
sudo apt-get update
sudo apt-get install rtl-sdr

# 2. ติดตั้ง ADS-B decoder (optional)
sudo apt-get install dump1090-fa

# 3. ติดตั้ง Python dependencies
cd /Users/yim/rtl-sdr-advanced/backend
python3 -m venv venv
source venv/bin/activate
pip install flask flask-cors flask-socketio numpy scipy requests
```

### สำหรับ Windows

1. ติดตั้ง [Zadig](https://zadig.akeo.ie/) เพื่อติดตั้ง WinUSB driver
2. ดาวน์โหลด [rtl-sdr จาก GitHub](https://github.com/osmocom/rtl-sdr)
3. ติดตั้ง Python 3.8+ และรัน `pip install -r backend/requirements.txt`

---

## 📊 API Endpoints

| Method | Endpoint | คำอธิบาย |
|--------|----------|----------|
| `GET` | `/` | หน้า Dashboard (HTML) |
| `GET` | `/ads-b` | หน้า ADS-B (HTML) |
| `GET` | `/noaa` | หน้า NOAA (HTML) |
| `GET` | `/iss` | หน้า ISS (HTML) |
| `GET` | `/spectrum` | หน้า Spectrum (HTML) |
| `GET` | `/api/device` | ข้อมูลอุปกรณ์ RTL-SDR |
| `GET` | `/api/state` | สถานะระบบทั้งหมด |
| `GET` | `/api/aircraft` | รายการเครื่องบิน |
| `GET` | `/api/aircraft/<icao>` | ข้อมูลเครื่องบินเดี่ยว |
| `GET` | `/api/noaa/passes` | เวลาดาวเทียม NOAA ผ่าน |
| `GET` | `/api/noaa/images` | ภาพที่บันทึกได้ |
| `GET` | `/api/iss/passes` | เวลาดาวเทียม ISS ผ่าน |
| `GET` | `/api/iss/status` | สถานะ ISS ปัจจุบัน |
| `POST` | `/api/ads-b/start` | เริ่มรับสัญญาณ ADS-B |
| `POST` | `/api/ads-b/stop` | หยุดรับสัญญาณ |
| `POST` | `/api/noaa/capture` | เริ่มรับสัญญาณดาวเทียม |
| `POST` | `/api/spectrum/start` | เริ่ม Spectrum Analyzer |
| `POST` | `/api/spectrum/stop` | หยุด Spectrum Analyzer |

---

## 🎨 เทคโนโลยีที่ใช้

| Component | Technology |
|-----------|------------|
| **Frontend** | HTML5 + Tailwind CSS v4 |
| **Real-time** | Socket.IO 4.x |
| **Maps** | Leaflet.js + OpenStreetMap |
| **Charts** | Chart.js |
| **Backend** | Python Flask 3.x |
| **API** | REST + WebSocket |
| **Icons** | SVG + Emoji |

---

## 📡 อุปกรณ์แนะนำ

### ชุดเริ่มต้น (~2,000 บาท)
```
├── RTL-SDR Blog V3          1,200 บาท
├── เสา Dipole 1090 MHz        500 บาท
└── สาย RG6 + Connector        300 บาท
```

### ชุดกลาง (~5,000 บาท)
```
├── RTL-SDR Blog V3          1,200 บาท
├── เสา QFH 137 MHz           1,500 บาท
├── เสา Yagi 1090 MHz         1,000 บาท
├── LNA (Low Noise Amp)       1,000 บาท
└── สาย Low Loss + Connector   300 บาท
```

### ชุดโปร (~15,000+ บาท)
```
├── Airspy Mini / SDRplay    5,000-8,000 บาท
├── เสา Outdoor 1090 MHz     3,000 บาท
├── เสา QFH 137 MHz           2,500 บาท
├── LNA + Filter             2,000 บาท
└── สาย Heliax + Connector   2,000 บาท
```

---

## 🔧 แก้ไขปัญหา (Troubleshooting)

### ❌ Device not found
```bash
# macOS: ใช้งานได้เลย
# Linux: Blacklist kernel driver
sudo modprobe -r dvb_usb_rtl28xxu
```

### ❌ Port already in use
```bash
# หา process ที่ใช้ port 8080
lsof -i :8080

# หยุด process
kill -9 <PID>

# หรือใช้ port อื่น
python3 app.py --port 3000
```

### ❌ No aircraft detected
- ตรวจสอบเสาอากาศ
- ปรับ Gain (40-50 dB)
- ติดเสาบนที่สูง

### ❌ CORS Error
```bash
# ตรวจสอบว่าเข้าเว็บถูก URL
# ถ้ารันที่ port 8080 ต้องเข้า http://localhost:8080
# ไม่ใช่ http://localhost:5000
```

---

## 🗺️ เว็บดูตำแหน่งดาวเทียม/เครื่องบิน

| เว็บ | ใช้ดู |
|------|------|
| https://www.flightradar24.com | เครื่องบินจริง |
| https://www.n2yo.com | ดาวเทียมทั้งหมด |
| https://satellitemap.space | NOAA/Meteor pass |
| https://www.heavens-above.com | ISS, ดาวเทียม |

---

## 📄 License

MIT License - พัฒนาโดย แพรวา (Praewa) - AI Assistant

---

**Happy Tracking! ✈️🛰️🌤️**
