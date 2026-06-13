#!/usr/bin/env python3
"""
RTL-SDR Advanced - Aircraft & Satellite Tracking Backend
พัฒนาโดย แพรวา (Praewa) - AI Assistant

เพิ่มระบบฐานข้อมูล SQLite สำหรับบันทึกข้อมูลทุกระบบ
"""

import os
import sys
import json
import subprocess
import threading
import time
import socket
import random
import math
from datetime import datetime, timedelta
from flask import Flask, render_template, jsonify, request, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit

# Import database module
try:
    from database import (
        init_database, save_aircraft, get_aircraft_history, get_aircraft_stats,
        save_noaa_capture, get_noaa_captures, delete_noaa_capture,
        save_iss_pass, get_iss_passes,
        save_spectrum_snapshot, get_spectrum_history,
        add_log, get_logs, get_db_stats, cleanup_old_data
    )
    DB_ENABLED = True
except ImportError as e:
    print(f"⚠️  Database module not available: {e}")
    DB_ENABLED = False

# Import Telegram notification module
try:
    from telegram_notify import (
        send_telegram_message,
        send_iss_alert,
        send_iss_reminder,
        send_noaa_alert,
        send_startup_notification
    )
    TELEGRAM_ENABLED = True
except ImportError as e:
    print(f"⚠️  Telegram module not available: {e}")
    TELEGRAM_ENABLED = False

# Import AIS tracking module
try:
    from ais_tracker import generate_mock_ais, get_port_info
    AIS_ENABLED = True
except ImportError as e:
    print(f"⚠️  AIS module not available: {e}")
    AIS_ENABLED = False

# Import ACARS decoding module
try:
    from acars_decoder import generate_mock_acars, get_acars_stats
    ACARS_ENABLED = True
except ImportError as e:
    print(f"⚠️  ACARS module not available: {e}")
    ACARS_ENABLED = False

app = Flask(__name__,
            static_folder='../frontend',
            template_folder='../frontend')
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 3600  # Cache static files for 1 hour
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Project root directory
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# NOAA config file
NOAA_CONFIG_PATH = os.path.join(PROJECT_ROOT, 'config', 'noaa_settings.json')

def load_noaa_config():
    """Load NOAA settings from config file"""
    default_config = {
        'ppm': 0,
        'gain': 42,
        'auto_gain': False,
        'boost': False
    }
    try:
        if os.path.exists(NOAA_CONFIG_PATH):
            with open(NOAA_CONFIG_PATH, 'r') as f:
                config = json.load(f)
                for k, v in default_config.items():
                    config.setdefault(k, v)
                return config
    except Exception as e:
        print(f"\u26a0\ufe0f [NOAA Config] Load error: {e}")
    return default_config

def save_noaa_config(config):
    """Save NOAA settings to config file"""
    try:
        os.makedirs(os.path.dirname(NOAA_CONFIG_PATH), exist_ok=True)
        with open(NOAA_CONFIG_PATH, 'w') as f:
            json.dump(config, f, indent=2)
        print(f"\u2705 [NOAA Config] Saved: {config}")
        return True
    except Exception as e:
        print(f"\u274c [NOAA Config] Save error: {e}")
        return False

def calibrate_ppm_rtl(duration=20):
    """Run rtl_test -p to measure PPM offset"""
    try:
        result = subprocess.run(
            ['rtl_test', '-p', str(duration)],
            capture_output=True, text=True,
            timeout=duration + 10
        )
        ppm_values = []
        for line in (result.stderr + result.stdout).split('\n'):
            if 'PPM error:' in line:
                try:
                    ppm_val = float(line.split(':')[1].strip())
                    ppm_values.append(ppm_val)
                except:
                    pass
        if ppm_values:
            avg_ppm = round(sum(ppm_values) / len(ppm_values), 1)
            return avg_ppm
        return None
    except FileNotFoundError:
        return None
    except Exception as e:
        print(f"\u274c [PPM] Calibration error: {e}")
        return None

# Global state
system_state = {
    'ads_b': {
        'running': False,
        'aircraft_count': 0,
        'last_update': None
    },
    'noaa': {
        'running': False,
        'capturing': False,
        'next_pass': None
    },
    'iss': {
        'visible': False,
        'next_pass': None,
        'aos': None,
        'los': None
    },
    'spectrum': {
        'running': False,
        'center_freq': 1090000000,
        'sample_rate': 2048000
    }
}

# Airport database for Thailand and Southeast Asia
AIRPORTS = {
    'VTBD': {'name': 'Don Mueang (DMK)', 'city': 'Bangkok', 'country': 'Thailand', 'lat': 13.9126, 'lon': 100.6067},
    'VTBS': {'name': 'Suvarnabhumi (BKK)', 'city': 'Bangkok', 'country': 'Thailand', 'lat': 13.6900, 'lon': 100.7501},
    'VTCC': {'name': 'Chiang Mai (CNX)', 'city': 'Chiang Mai', 'country': 'Thailand', 'lat': 18.7669, 'lon': 98.9628},
    'VTSP': {'name': 'Phuket (HKT)', 'city': 'Phuket', 'country': 'Thailand', 'lat': 8.1132, 'lon': 98.3169},
    'VTSM': {'name': 'Samui (USM)', 'city': 'Samui', 'country': 'Thailand', 'lat': 9.5478, 'lon': 100.0623},
    'VTUD': {'name': 'Udon Thani (UTH)', 'city': 'Udon Thani', 'country': 'Thailand', 'lat': 17.3864, 'lon': 102.7883},
    'VTUK': {'name': 'Khon Kaen (KKC)', 'city': 'Khon Kaen', 'country': 'Thailand', 'lat': 16.4666, 'lon': 102.7836},
    'VTSG': {'name': 'Hat Yai (HDY)', 'city': 'Songkhla', 'country': 'Thailand', 'lat': 6.9331, 'lon': 100.3930},
    'VVNB': {'name': 'Tan Son Nhat (SGN)', 'city': 'Ho Chi Minh', 'country': 'Vietnam', 'lat': 10.8188, 'lon': 106.6519},
    'VVNT': {'name': 'Noi Bai (HAN)', 'city': 'Hanoi', 'country': 'Vietnam', 'lat': 21.2212, 'lon': 105.8072},
    'VTCL': {'name': 'Clark (CRK)', 'city': 'Manila', 'country': 'Philippines', 'lat': 15.1859, 'lon': 120.5603},
    'WSSS': {'name': 'Changi (SIN)', 'city': 'Singapore', 'country': 'Singapore', 'lat': 1.3644, 'lon': 103.9915},
    'WMKK': {'name': 'KLIA (KUL)', 'city': 'Kuala Lumpur', 'country': 'Malaysia', 'lat': 2.7456, 'lon': 101.7099},
    'WADD': {'name': 'Ngurah Rai (DPS)', 'city': 'Bali', 'country': 'Indonesia', 'lat': -8.7467, 'lon': 115.1667},
    'WIII': {'name': 'Soekarno-Hatta (CGK)', 'city': 'Jakarta', 'country': 'Indonesia', 'lat': -6.1256, 'lon': 106.6559},
    'VYYG': {'name': 'Yangon (RGN)', 'city': 'Yangon', 'country': 'Myanmar', 'lat': 16.9073, 'lon': 96.1332},
    'VLVT': {'name': 'Wattay (VTE)', 'city': 'Vientiane', 'country': 'Laos', 'lat': 17.9883, 'lon': 102.5633},
    'VDPP': {'name': 'Phnom Penh (PNH)', 'city': 'Phnom Penh', 'country': 'Cambodia', 'lat': 11.5466, 'lon': 104.8441},
    'VRBG': {'name': 'Hong Kong (HKG)', 'city': 'Hong Kong', 'country': 'China', 'lat': 22.3080, 'lon': 113.9185},
    'ZSPD': {'name': 'Pudong (PVG)', 'city': 'Shanghai', 'country': 'China', 'lat': 31.1434, 'lon': 121.8052},
    'RJTT': {'name': 'Haneda (HND)', 'city': 'Tokyo', 'country': 'Japan', 'lat': 35.5494, 'lon': 139.7798},
    'RKSI': {'name': 'Incheon (ICN)', 'city': 'Seoul', 'country': 'South Korea', 'lat': 37.4602, 'lon': 126.4407},
}

# Mock aircraft data for demo (Bangkok area) with origin/destination
MOCK_AIRCRAFT = [
    {'icao': 'A1B2C3', 'flight': 'TGW123', 'lat': 13.7563, 'lon': 100.5018, 'altitude': 35000, 'speed': 450, 'heading': 90, 'vertical_rate': 0, 'origin': 'VTBS', 'destination': 'WSSS'},
    {'icao': 'D4E5F6', 'flight': 'NOK888', 'lat': 13.8563, 'lon': 100.6018, 'altitude': 28000, 'speed': 420, 'heading': 180, 'vertical_rate': -500, 'origin': 'VTBD', 'destination': 'VTSP'},
    {'icao': 'G7H8I9', 'flight': 'THA456', 'lat': 13.6563, 'lon': 100.4018, 'altitude': 38000, 'speed': 480, 'heading': 270, 'vertical_rate': 0, 'origin': 'VTBS', 'destination': 'RJTT'},
    {'icao': 'J1K2L3', 'flight': 'AXQ789', 'lat': 13.9563, 'lon': 100.7018, 'altitude': 32000, 'speed': 440, 'heading': 45, 'vertical_rate': 1000, 'origin': 'VTCC', 'destination': 'VTBS'},
    {'icao': 'M4N5O6', 'flight': 'VJC321', 'lat': 13.5563, 'lon': 100.3018, 'altitude': 25000, 'speed': 400, 'heading': 135, 'vertical_rate': -800, 'origin': 'VVNB', 'destination': 'VTBD'},
]

# NOAA Satellite pass predictions (Bangkok)
MOCK_NOAA_PASSES = [
    {'satellite': 'NOAA 15', 'aos': datetime.now() + timedelta(hours=2), 'los': datetime.now() + timedelta(hours=2, minutes=12), 'max_elevation': 78},
    {'satellite': 'NOAA 18', 'aos': datetime.now() + timedelta(hours=5), 'los': datetime.now() + timedelta(hours=5, minutes=10), 'max_elevation': 45},
    {'satellite': 'NOAA 19', 'aos': datetime.now() + timedelta(hours=8), 'los': datetime.now() + timedelta(hours=8, minutes=14), 'max_elevation': 82},
]

# ISS pass predictions (Bangkok)
MOCK_ISS_PASSES = [
    {'aos': datetime.now() + timedelta(hours=1, minutes=30), 'los': datetime.now() + timedelta(hours=1, minutes=36), 'max_elevation': 65, 'visible': True},
    {'aos': datetime.now() + timedelta(hours=24, minutes=15), 'los': datetime.now() + timedelta(hours=24, minutes=21), 'max_elevation': 42, 'visible': True},
    {'aos': datetime.now() + timedelta(hours=48, minutes=45), 'los': datetime.now() + timedelta(hours=48, minutes=51), 'max_elevation': 28, 'visible': False},
]

def get_local_ip():
    """Get local IP address for LAN access"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def get_device_info():
    """Get RTL-SDR device information"""
    try:
        result = subprocess.run(['rtl_test', '-t'], capture_output=True, text=True, timeout=5)
        output = result.stdout + result.stderr
        info = {
            'raw_output': output,
            'device_found': 'Found' in output,
            'tuner': 'Unknown',
            'manufacturer': 'Realtek',
            'product': 'RTL2838UHIDIR'
        }
        if 'Found Fitipower' in output:
            info['tuner'] = 'Fitipower FC0013'
        elif 'Found Elonics' in output:
            info['tuner'] = 'Elonics E4000'
        elif 'Found Rafael' in output:
            info['tuner'] = 'Rafael Micro R820T'
        return info
    except:
        return {'error': 'rtl_test not found', 'device_found': False}

def get_airport_info(airport_code):
    """Get airport information by ICAO code"""
    return AIRPORTS.get(airport_code, {'name': airport_code, 'city': 'Unknown', 'country': 'Unknown'})

def generate_mock_aircraft():
    """Generate mock aircraft data with movement and route info"""
    aircraft_list = []
    for ac in MOCK_AIRCRAFT:
        lat_offset = random.uniform(-0.01, 0.01)
        lon_offset = random.uniform(-0.01, 0.01)
        origin_info = get_airport_info(ac.get('origin', ''))
        dest_info = get_airport_info(ac.get('destination', ''))
        aircraft_list.append({
            'icao': ac['icao'],
            'flight': ac['flight'],
            'lat': ac['lat'] + lat_offset,
            'lon': ac['lon'] + lon_offset,
            'altitude': ac['altitude'] + random.randint(-100, 100),
            'speed': ac['speed'] + random.randint(-10, 10),
            'heading': (ac['heading'] + random.randint(-2, 2)) % 360,
            'vertical_rate': ac['vertical_rate'],
            'timestamp': datetime.now().isoformat(),
            'origin': ac.get('origin'),
            'origin_name': origin_info['name'],
            'origin_city': origin_info['city'],
            'destination': ac.get('destination'),
            'destination_name': dest_info['name'],
            'destination_city': dest_info['city'],
        })
    return aircraft_list

def generate_fake_spectrum(center_freq, sample_rate):
    """Generate fake FFT spectrum data"""
    fft_size = 512
    data = []
    noise_floor = 15
    for i in range(fft_size):
        value = noise_floor + random.uniform(-3, 3)
        normalized_freq = i / fft_size
        for offset in [0.3, 0.5, 0.7]:
            peak_center = int(offset * fft_size)
            distance = abs(i - peak_center)
            if distance < 15:
                peak_value = 70 - distance * 4
                value = max(value, peak_value + random.uniform(-5, 5))
        data.append(min(100, max(0, value)))
    return data

# =====================
# Socket.IO Handlers
# =====================

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('system_state', system_state)
    emit('device_info', get_device_info())

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('start_ads_b')
def handle_start_ads_b():
    """Start ADS-B reception"""
    system_state['ads_b']['running'] = True
    system_state['ads_b']['last_update'] = datetime.now().isoformat()
    emit('system_state', system_state)

    if DB_ENABLED:
        add_log('info', 'ads_b', 'Started ADS-B scanning', {'frequency': '1090 MHz'})

    def ads_b_loop():
        while system_state['ads_b']['running']:
            aircraft = generate_mock_aircraft()

            # Save to database
            if DB_ENABLED:
                for ac in aircraft:
                    try:
                        save_aircraft(ac)
                    except Exception as e:
                        print(f"DB save error: {e}")

            socketio.emit('aircraft_update', {
                'count': len(aircraft),
                'aircraft': aircraft
            })
            system_state['ads_b']['aircraft_count'] = len(aircraft)
            system_state['ads_b']['last_update'] = datetime.now().isoformat()
            time.sleep(2)

    thread = threading.Thread(target=ads_b_loop, daemon=True)
    thread.start()

@socketio.on('stop_ads_b')
def handle_stop_ads_b():
    """Stop ADS-B reception"""
    system_state['ads_b']['running'] = False
    if DB_ENABLED:
        add_log('info', 'ads_b', 'Stopped ADS-B scanning')
    emit('system_state', system_state)

@socketio.on('start_spectrum')
def handle_start_spectrum(data):
    """Start spectrum analyzer"""
    system_state['spectrum']['running'] = True
    system_state['spectrum']['center_freq'] = data.get('freq', 1090000000)
    emit('system_state', system_state)

    def spectrum_loop():
        while system_state['spectrum']['running']:
            fft_data = generate_fake_spectrum(
                system_state['spectrum']['center_freq'],
                system_state['spectrum']['sample_rate']
            )

            # Save snapshot every 10 seconds (200 frames)
            if DB_ENABLED and random.random() < 0.005:  # ~1 in 200
                try:
                    peak_val = max(fft_data)
                    peak_idx = fft_data.index(peak_val)
                    center_freq_mhz = system_state['spectrum']['center_freq'] / 1e6
                    sample_rate_mhz = system_state['spectrum']['sample_rate'] / 1e6
                    peak_freq = center_freq_mhz + (peak_idx - 256) * (sample_rate_mhz / 512)

                    save_spectrum_snapshot({
                        'center_freq': system_state['spectrum']['center_freq'],
                        'sample_rate': system_state['spectrum']['sample_rate'],
                        'gain': 'auto',
                        'fft_data': fft_data,
                        'peak_freq': peak_freq,
                        'peak_power': peak_val,
                        'noise_floor': min(fft_data),
                        'snr': peak_val - min(fft_data)
                    })
                except Exception as e:
                    print(f"Spectrum save error: {e}")

            socketio.emit('spectrum_data', {'fft': fft_data})
            time.sleep(0.05)

    thread = threading.Thread(target=spectrum_loop, daemon=True)
    thread.start()

@socketio.on('stop_spectrum')
def handle_stop_spectrum():
    """Stop spectrum analyzer"""
    system_state['spectrum']['running'] = False
    emit('system_state', system_state)

@socketio.on('start_noaa_capture')
def handle_start_noaa_capture(data=None):
    """Start NOAA satellite capture - รับสัญญาณจริงจากดาวเทียม"""
    print("🌤️ [NOAA] Capture started!")
    system_state['noaa']['capturing'] = True
    system_state['noaa']['running'] = True
    emit('system_state', system_state)

    # ตั้งค่าเริ่มต้น
    frequency = 137912500  # NOAA 15 default
    duration = 60  # วินาที (ปกติดาวเทียมผ่าน ~10-15 นาที)
    satellite = 'NOAA 15'

    # ถ้ามี data ส่งมา
    if isinstance(data, dict):
        frequency = data.get('freq', frequency)
        duration = data.get('duration', duration)
        satellite = data.get('satellite', satellite)

    if DB_ENABLED:
        add_log('info', 'noaa', f'Real capture started: {satellite}', {
            'frequency': f'{frequency/1e6:.3f} MHz',
            'duration': f'{duration}s'
        })

    def noaa_loop():
        progress = 0
        start_time = datetime.now()
        timestamp_str = start_time.strftime('%Y%m%d_%H%M%S')
        image_filename = f'noaa_{satellite.lower().replace(" ", "_")}_{timestamp_str}.png'
        image_path = f'/data/images/{image_filename}'
        images_dir = os.path.join(PROJECT_ROOT, 'data', 'images')
        os.makedirs(images_dir, exist_ok=True)
        full_image_path = os.path.join(PROJECT_ROOT, 'data', 'images', image_filename)

        # ตรวจสอบว่ามี rtl_fm หรือไม่
        rtl_fm_available = False
        try:
            subprocess.run(['rtl_fm', '-h'], capture_output=True, timeout=2)
            rtl_fm_available = True
        except:
            pass

        # ตรวจสอบว่ามี noaa_receiver.py หรือไม่
        noaa_script = os.path.join(PROJECT_ROOT, 'scripts', 'noaa_receiver.py')
        receiver_available = os.path.exists(noaa_script)

        if rtl_fm_available and receiver_available:
            # ✅ โหมดรับสัญญาณจริง
            print(f"🛰️  [NOAA] REAL MODE: {satellite} @ {frequency/1e6:.3f} MHz")
            print(f"⏱️  Duration: {duration}s")

            # รับสัญญาณ + ถอดรหัสในคำสั่งเดียว
            venv_python = os.path.join(PROJECT_ROOT, 'backend', 'venv', 'bin', 'python3')

            # โหลด config เพื่อส่งค่า PPM, gain, boost
            noaa_config = load_noaa_config()
            cmd = [
                venv_python, noaa_script,
                '--freq', str(frequency),
                '--duration', str(duration),
                '--output', full_image_path,
                '--ppm', str(noaa_config.get('ppm', 0))
            ]

            # Gain: auto_gain=true → ไม่ส่ง gain (ใช้ auto ใน receiver)
            if not noaa_config.get('auto_gain', False):
                cmd += ['--gain', str(noaa_config.get('gain', 42))]

            # Signal boost (bandpass filter)
            if noaa_config.get('boost', False):
                cmd += ['--boost']

            print(f"🔧 Command: {' '.join(cmd)}")

            try:
                # รัน receiver แบบ non-blocking ด้วย Popen
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )

                # อัพเดท progress ระหว่างรอ
                elapsed = 0
                while process.poll() is None and system_state['noaa']['capturing'] and elapsed < duration + 30:
                    progress = min(int((elapsed / duration) * 100), 99)
                    socketio.emit('noaa_progress', {'progress': progress})
                    time.sleep(1)
                    elapsed += 1

                # ถ้าผู้ใช้กด Stop ให้ kill process
                if not system_state['noaa']['capturing'] and process.poll() is None:
                    print("🛑 [NOAA] User stopped capture, killing rtl_fm...")
                    process.terminate()
                    try:
                        process.wait(timeout=5)
                    except:
                        process.kill()

                # รอให้เสร็จ
                if process.poll() is None:
                    try:
                        process.wait(timeout=10)
                    except:
                        process.kill()

                # ตรวจสอบผลลัพธ์
                stdout, stderr = process.stdout.read(), process.stderr.read()
                if stdout:
                    print(f"[NOAA stdout]: {stdout[-500:]}")  # แสดง 500 ตัวสุดท้าย
                if stderr:
                    print(f"[NOAA stderr]: {stderr[-500:]}")

            except Exception as e:
                print(f"❌ [NOAA] Receiver error: {e}")
                import traceback
                traceback.print_exc()

        else:
            # ⚠️ โหมดจำลอง (ไม่มีอุปกรณ์ หรือไม่มี script)
            print(f"⚠️  [NOAA] DEMO MODE: rtl_fm={rtl_fm_available}, script={receiver_available}")
            print("💡 ใช้ระบบจำลอง (ไม่มีสัญญาณจริง)")

            # จำลอง progress
            while progress < 100 and system_state['noaa']['capturing']:
                socketio.emit('noaa_progress', {'progress': progress})
                progress += 5
                time.sleep(1)

            # สร้างภาพ placeholder ที่สวยงาม
            try:
                from PIL import Image, ImageDraw, ImageFont
                img = Image.new('RGB', (1040, 800), color='#0f172a')
                draw = ImageDraw.Draw(img)

                # วาดเส้นตาราง
                for y in range(0, 800, 50):
                    draw.line([(0, y), (1040, y)], fill='#1e293b', width=1)
                for x in range(0, 1040, 50):
                    draw.line([(x, 0), (x, 800)], fill='#1e293b', width=1)

                # ข้อความ
                draw.text((520, 250), f"🛰️ {satellite}", fill='#38bdf8', anchor='mm', font_size=36)
                draw.text((520, 310), f"{frequency/1e6:.3f} MHz", fill='#94a3b8', anchor='mm', font_size=24)
                draw.text((520, 360), "DEMO MODE - ระบบจำลอง", fill='#fbbf24', anchor='mm', font_size=20)
                draw.text((520, 420), f"เวลา: {timestamp_str}", fill='#64748b', anchor='mm', font_size=16)
                draw.text((520, 480), "⚠️ ไม่พบสัญญาณดาวเทียม หรือไม่มีเสาอากาศ", fill='#f87171', anchor='mm', font_size=14)

                # ขอบสี
                draw.rectangle([(10, 10), (1030, 790)], outline='#334155', width=2)

                img.save(full_image_path)
                print(f"✅ [NOAA] Demo image saved: {image_filename}")
            except Exception as e:
                print(f"[NOAA] Demo image error: {e}")
                # Fallback: สร้างไฟล์ว่างเปล่า
                with open(full_image_path + '.txt', 'w') as f:
                    f.write(f'NOAA {satellite} - {timestamp_str}\n')
                    f.write(f'Frequency: {frequency/1e6:.3f} MHz\n')
                    f.write(f'Duration: {duration}s\n')

        # คำนวณ duration จริง
        duration_actual = int((datetime.now() - start_time).total_seconds())
        system_state['noaa']['capturing'] = False
        system_state['noaa']['running'] = False

        # ตรวจสอบไฟล์ที่สร้าง
        file_exists = os.path.exists(full_image_path)
        file_size = os.path.getsize(full_image_path) if file_exists else 0

        # บันทึกลงฐานข้อมูล
        if DB_ENABLED:
            try:
                save_noaa_capture({
                    'satellite': satellite,
                    'frequency': frequency,
                    'file_path': image_path,
                    'duration': duration_actual,
                    'max_elevation': 78,
                    'aos_time': start_time.isoformat(),
                    'los_time': datetime.now().isoformat()
                })
                add_log('success' if file_exists else 'warning', 'noaa',
                       f'Capture completed: {image_filename}',
                       {'duration': duration_actual, 'file_size': file_size, 'real_mode': rtl_fm_available and receiver_available})
            except Exception as e:
                print(f"[NOAA] DB save error: {e}")

        # แจ้ง client
        message = f'บันทึกสำเร็จ! ไฟล์: {image_filename}'
        if not (rtl_fm_available and receiver_available):
            message += ' (ระบบจำลอง - ไม่มีสัญญาณจริง)'
        elif not file_exists or file_size < 1000:
            message += ' (สัญญาณอ่อน/ไม่พบสัญญาณ)'

        socketio.emit('noaa_complete', {
            'image_path': image_path,
            'image_filename': image_filename,
            'message': message,
            'real_mode': rtl_fm_available and receiver_available,
            'file_exists': file_exists,
            'file_size': file_size
        })
        socketio.emit('system_state', system_state)
        print(f"🌤️ [NOAA] Capture complete! File: {image_filename} ({file_size} bytes)")

    thread = threading.Thread(target=noaa_loop, daemon=True)
    thread.start()

@socketio.on('stop_noaa_capture')
def handle_stop_noaa_capture():
    """Stop NOAA satellite capture"""
    system_state['noaa']['capturing'] = False
    emit('system_state', system_state)

# =====================
# REST API Endpoints
# =====================

@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/ads-b')
def ads_b_page():
    return send_from_directory('../frontend', 'ads-b.html')

@app.route('/noaa')
def noaa_page():
    return send_from_directory('../frontend', 'noaa.html')

@app.route('/iss')
def iss_page():
    return send_from_directory('../frontend', 'iss.html')

@app.route('/ais')
def ais_page():
    """AIS Ship Tracking page"""
    return send_from_directory('../frontend', 'ais.html')

@app.route('/acars')
def acars_page():
    """ACARS Decoding page"""
    return send_from_directory('../frontend', 'acars.html')

@app.route('/spectrum')
def spectrum_page():
    return send_from_directory('../frontend', 'spectrum.html')

@app.route('/history')
def history_page():
    return send_from_directory('../frontend', 'history.html')

# ---- Device & State ----

@app.route('/api/device')
def api_device():
    return jsonify(get_device_info())

@app.route('/api/state')
def api_state():
    return jsonify(system_state)

# ---- Aircraft (ADS-B) ----

@app.route('/api/aircraft')
def api_aircraft():
    """Get all aircraft (current)"""
    return jsonify(generate_mock_aircraft())

@app.route('/api/aircraft/<icao>')
def api_aircraft_by_icao(icao):
    """Get single aircraft by ICAO"""
    aircraft = generate_mock_aircraft()
    for ac in aircraft:
        if ac['icao'] == icao:
            return jsonify(ac)
    return jsonify({'error': 'Aircraft not found'}), 404

@app.route('/api/aircraft/history')
def api_aircraft_history():
    """Get aircraft history from database"""
    if not DB_ENABLED:
        return jsonify({'error': 'Database not available'}), 503

    icao = request.args.get('icao')
    hours = request.args.get('hours', 24, type=int)
    limit = request.args.get('limit', 100, type=int)

    return jsonify(get_aircraft_history(icao=icao, hours=hours, limit=limit))

@app.route('/api/aircraft/stats')
def api_aircraft_stats():
    """Get aircraft statistics from database"""
    if not DB_ENABLED:
        return jsonify({'error': 'Database not available'}), 503

    hours = request.args.get('hours', 24, type=int)
    return jsonify(get_aircraft_stats(hours=hours))

# ---- NOAA ----

@app.route('/api/noaa/passes')
def api_noaa_passes():
    """Get NOAA satellite pass predictions"""
    passes = []
    for p in MOCK_NOAA_PASSES:
        passes.append({
            'satellite': p['satellite'],
            'aos': p['aos'].isoformat(),
            'los': p['los'].isoformat(),
            'max_elevation': p['max_elevation'],
            'aos_formatted': p['aos'].strftime('%Y-%m-%d %H:%M'),
            'duration_minutes': int((p['los'] - p['aos']).total_seconds() / 60)
        })
    return jsonify(passes)

@app.route('/api/noaa/images')
def api_noaa_images():
    """Get captured NOAA images"""
    images_dir = os.path.join(PROJECT_ROOT, 'data', 'images')
    images = []
    if os.path.exists(images_dir):
        for f in os.listdir(images_dir):
            if f.endswith('.png'):
                images.append({
                    'filename': f,
                    'path': f'/data/images/{f}',
                    'created': datetime.fromtimestamp(os.path.getctime(os.path.join(images_dir, f))).isoformat()
                })

    # Also get from database
    if DB_ENABLED:
        try:
            db_images = get_noaa_captures(limit=50)
            return jsonify(db_images)
        except:
            pass

    return jsonify(sorted(images, key=lambda x: x['created'], reverse=True)[:20])

@app.route('/api/noaa/captures')
def api_noaa_captures():
    """Get NOAA capture history from database"""
    if not DB_ENABLED:
        return jsonify({'error': 'Database not available'}), 503

    limit = request.args.get('limit', 50, type=int)
    return jsonify(get_noaa_captures(limit=limit))

@app.route('/api/noaa/images/<int:image_id>', methods=['DELETE'])
def api_noaa_delete_image(image_id):
    """Delete a NOAA capture image"""
    try:
        # Delete from database
        file_path = delete_noaa_capture(image_id)
        if file_path:
            # Delete physical file
            full_path = os.path.join(PROJECT_ROOT, 'data', file_path.lstrip('/data/'))
            if os.path.exists(full_path):
                os.remove(full_path)
                print(f"🗑️ [NOAA] Deleted file: {full_path}")
            if DB_ENABLED:
                add_log('info', 'noaa', f'Deleted image #{image_id}: {file_path}')
            return jsonify({'status': 'deleted', 'id': image_id})
        else:
            return jsonify({'error': 'Image not found'}), 404
    except Exception as e:
        print(f"❌ [NOAA] Delete error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/noaa/settings', methods=['GET', 'POST'])
def api_noaa_settings():
    """Get or update NOAA settings"""
    if request.method == 'POST':
        try:
            new_config = request.get_json()
            config = load_noaa_config()
            config.update(new_config)
            save_noaa_config(config)
            return jsonify({'status': 'ok', 'config': config})
        except Exception as e:
            return jsonify({'error': str(e)}), 400
    config = load_noaa_config()
    return jsonify(config)

@app.route('/api/noaa/calibrate', methods=['POST'])
def api_noaa_calibrate():
    """Run PPM calibration"""
    try:
        ppm = calibrate_ppm_rtl()
        if ppm is not None:
            config = load_noaa_config()
            config['ppm'] = ppm
            save_noaa_config(config)
            if DB_ENABLED:
                add_log('info', 'noaa', f'PPM calibration: {ppm}')
            return jsonify({'status': 'ok', 'ppm': ppm})
        return jsonify({'error': 'Calibration failed. Ensure RTL-SDR is connected.'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ---- ISS ----

# Track notified ISS passes to avoid duplicates
_notified_iss_passes = set()

def start_iss_reminder_scheduler():
    """Start background scheduler for ISS reminders"""
    def iss_scheduler():
        """Check every minute for ISS passes"""
        import time
        while True:
            try:
                now = datetime.now()
                passes = MOCK_ISS_PASSES
                
                for p in passes:
                    aos = p['aos']
                    pass_id = f"{aos.strftime('%Y%m%d_%H%M')}"
                    
                    # Check if pass is in the future and not yet notified
                    if aos > now and pass_id not in _notified_iss_passes:
                        time_until_aos = (aos - now).total_seconds() / 60
                        
                        # Send alert 10 minutes before
                        if time_until_aos <= 10:
                            if TELEGRAM_ENABLED:
                                send_iss_reminder(p, minutes_before=10)
                            _notified_iss_passes.add(pass_id)
                            print(f"✅ ISS reminder sent for {pass_id}")
                        
                        # Send alert when ISS is rising
                        if time_until_aos <= 2 and time_until_aos > 0:
                            if TELEGRAM_ENABLED:
                                send_iss_alert(p)
                            print(f"✅ ISS alert sent for {pass_id}")
                
                # Cleanup old notifications
                if len(_notified_iss_passes) > 100:
                    _notified_iss_passes.clear()
                    
            except Exception as e:
                print(f"ISS scheduler error: {e}")
            
            time.sleep(60)  # Check every minute
    
    scheduler_thread = threading.Thread(target=iss_scheduler, daemon=True)
    scheduler_thread.start()
    print("✅ ISS reminder scheduler started")

# ---- AIS Ship Tracking ----

_notified_ships = set()

def start_ais_scheduler():
    """Start background scheduler for AIS ship alerts"""
    def ais_scheduler():
        """Check every 2 minutes for ship alerts"""
        import time
        while True:
            try:
                if AIS_ENABLED and TELEGRAM_ENABLED:
                    ships = generate_mock_ais()
                    
                    for ship in ships:
                        mmsi = ship['mmsi']
                        distance = ship.get('distance_to_port', 999)
                        
                        # Alert when ship is within 10km of port
                        if distance <= 10 and mmsi not in _notified_ships:
                            send_ais_alert(ship)
                            _notified_ships.add(mmsi)
                            print(f"✅ AIS alert sent for {ship['name']}")
                    
                    # Cleanup old notifications
                    if len(_notified_ships) > 50:
                        _notified_ships.clear()
                        
            except Exception as e:
                print(f"AIS scheduler error: {e}")
            
            time.sleep(120)  # Check every 2 minutes
    
    scheduler_thread = threading.Thread(target=ais_scheduler, daemon=True)
    scheduler_thread.start()
    print("✅ AIS scheduler started")


def send_ais_alert(ship):
    """Send Telegram alert for ship approaching port"""
    port_info = get_port_info(ship['destination'])
    
    message = f"""
🚢 <b>เรือกําลังเข้ าท่ า!</b>

🚢 <b>ชื่ อเรื อ:</b> {ship['name']}
📋 <b>ประเภท:</b> {ship['type_th']}
🚩 <b>ธงชาติ:</b> {ship['flag']}
📍 <b>ท่ าหมายปล า ย:</b> {port_info.get('name', ship['destination'])}
📏 <b>ระยะทาง:</b> {ship['distance_to_port']} กม.
⚡ <b>ความเร็ ว:</b> {ship['speed']} นอต
🧭 <b>ทิ ศทาง:</b> {ship['course']}°

📊 <b>ข้อมู ลเรื อ:</b>
• ความยาว: {ship['length']} ม.
• ความกว้ าง: {ship['width']} ม.
• กินนํ้ าลึ ก: {ship['draft']} ม.

📍 พิกั ดปั จจุ บั น: {ship['lat']:.4f}, {ship['lon']:.4f}
    """.strip()
    
    return send_telegram_message(message)


@app.route('/api/ais/ships')
def api_ais_ships():
    """Get current AIS ship positions"""
    if not AIS_ENABLED:
        return jsonify({'error': 'AIS module not available'}), 503
    
    ships = generate_mock_ais()
    return jsonify(ships)


@app.route('/api/ais/stats')
def api_ais_stats():
    """Get AIS statistics"""
    if not AIS_ENABLED:
        return jsonify({'error': 'AIS module not available'}), 503
    
    ships = generate_mock_ais()
    
    stats = {
        'total_ships': len(ships),
        'by_type': {},
        'by_flag': {},
        'avg_speed': 0
    }
    
    total_speed = 0
    for ship in ships:
        ship_type = ship['type']
        stats['by_type'][ship_type] = stats['by_type'].get(ship_type, 0) + 1
        flag = ship['flag']
        stats['by_flag'][flag] = stats['by_flag'].get(flag, 0) + 1
        total_speed += ship['speed']
    
    if ships:
        stats['avg_speed'] = round(total_speed / len(ships), 1)
    
    return jsonify(stats)


# ---- ACARS Decoding ----

@app.route('/api/acars/messages')
def api_acars_messages():
    """Get ACARS messages"""
    if not ACARS_ENABLED:
        return jsonify({'error': 'ACARS module not available'}), 503
    
    messages = generate_mock_acars()
    return jsonify(messages)


@app.route('/api/acars/stats')
def api_acars_stats():
    """Get ACARS statistics"""
    if not ACARS_ENABLED:
        return jsonify({'error': 'ACARS module not available'}), 503
    
    return jsonify(get_acars_stats())


@app.route('/api/iss/passes')
def api_iss_passes():
    """Get ISS pass predictions"""
    passes = []
    for p in MOCK_ISS_PASSES:
        passes.append({
            'aos': p['aos'].isoformat(),
            'los': p['los'].isoformat(),
            'max_elevation': p['max_elevation'],
            'visible': p['visible'],
            'aos_formatted': p['aos'].strftime('%Y-%m-%d %H:%M:%S'),
            'duration_seconds': int((p['los'] - p['aos']).total_seconds())
        })
    return jsonify(passes)

@app.route('/api/iss/status')
def api_iss_status():
    """Get current ISS status"""
    now = datetime.now()
    visible = False
    for p in MOCK_ISS_PASSES:
        if p['aos'] <= now <= p['los']:
            visible = True
            break
    return jsonify({
        'visible': visible,
        'next_pass': MOCK_ISS_PASSES[0]['aos'].isoformat() if MOCK_ISS_PASSES else None
    })

@app.route('/api/iss/history')
def api_iss_history():
    """Get ISS pass history from database"""
    if not DB_ENABLED:
        return jsonify({'error': 'Database not available'}), 503

    limit = request.args.get('limit', 50, type=int)
    visible_only = request.args.get('visible_only', 'false').lower() == 'true'
    return jsonify(get_iss_passes(limit=limit, visible_only=visible_only))

# ---- Spectrum ----

@app.route('/api/spectrum/history')
def api_spectrum_history():
    """Get spectrum history from database"""
    if not DB_ENABLED:
        return jsonify({'error': 'Database not available'}), 503

    hours = request.args.get('hours', 1, type=int)
    limit = request.args.get('limit', 100, type=int)
    return jsonify(get_spectrum_history(hours=hours, limit=limit))

# ---- System Control ----

@app.route('/api/telegram/test', methods=['POST'])
def api_telegram_test():
    """Test Telegram notification"""
    if not TELEGRAM_ENABLED:
        return jsonify({'error': 'Telegram not configured'}), 503
    
    data = request.json or {}
    message = data.get('message', '🔔 ทดสอบระบบแจ้งเตือน RTL-SDR Advanced')
    
    success = send_telegram_message(message)
    
    if success:
        return jsonify({'status': 'sent', 'message': message})
    else:
        return jsonify({'status': 'failed'}), 500

@app.route('/api/ads-b/start', methods=['POST'])
def api_ads_b_start():
    system_state['ads_b']['running'] = True
    if DB_ENABLED:
        add_log('info', 'api', 'ADS-B started via API')
    return jsonify({'status': 'started'})

@app.route('/api/ads-b/stop', methods=['POST'])
def api_ads_b_stop():
    system_state['ads_b']['running'] = False
    if DB_ENABLED:
        add_log('info', 'api', 'ADS-B stopped via API')
    return jsonify({'status': 'stopped'})

@app.route('/api/noaa/capture', methods=['POST'])
def api_noaa_capture():
    system_state['noaa']['capturing'] = True
    if DB_ENABLED:
        add_log('info', 'api', 'NOAA capture started via API')
    return jsonify({'status': 'started'})

@app.route('/api/spectrum/start', methods=['POST'])
def api_spectrum_start():
    data = request.json
    system_state['spectrum']['running'] = True
    if data:
        system_state['spectrum']['center_freq'] = data.get('freq', 1090000000)
    if DB_ENABLED:
        add_log('info', 'api', 'Spectrum started via API', {'freq': system_state['spectrum']['center_freq']})
    return jsonify({'status': 'started'})

@app.route('/api/spectrum/stop', methods=['POST'])
def api_spectrum_stop():
    system_state['spectrum']['running'] = False
    if DB_ENABLED:
        add_log('info', 'api', 'Spectrum stopped via API')
    return jsonify({'status': 'stopped'})

# ---- Database Management ----

@app.route('/api/db/stats')
def api_db_stats():
    """Get database statistics"""
    if not DB_ENABLED:
        return jsonify({'error': 'Database not available'}), 503
    return jsonify(get_db_stats())

@app.route('/api/db/logs')
def api_db_logs():
    """Get system logs from database"""
    if not DB_ENABLED:
        return jsonify({'error': 'Database not available'}), 503

    level = request.args.get('level')
    hours = request.args.get('hours', 24, type=int)
    limit = request.args.get('limit', 100, type=int)
    return jsonify(get_logs(level=level, hours=hours, limit=limit))

@app.route('/api/db/cleanup', methods=['POST'])
def api_db_cleanup():
    """Clean up old data"""
    if not DB_ENABLED:
        return jsonify({'error': 'Database not available'}), 503

    data = request.json or {}
    days = data.get('days', 30)
    result = cleanup_old_data(days=days)
    if DB_ENABLED:
        add_log('warning', 'db', 'Database cleanup performed', {'days': days, 'deleted': result})
    return jsonify({'deleted': result})

# Serve static files
@app.route('/data/<path:filename>')
def serve_data(filename):
    return send_from_directory(os.path.join(PROJECT_ROOT, 'data'), filename)

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='RTL-SDR Advanced')
    parser.add_argument('--port', '-p', type=int, default=8080, help='Port (default: 8080)')
    parser.add_argument('--host', '-H', type=str, default='0.0.0.0', help='Host (default: 0.0.0.0)')
    parser.add_argument('--debug', action='store_true', help='Debug mode')
    args = parser.parse_args()

    # Initialize database
    if DB_ENABLED:
        try:
            init_database()
            add_log('info', 'system', 'System started', {'port': args.port})
            print("✅ SQLite Database initialized")
        except Exception as e:
            print(f"⚠️  Database initialization failed: {e}")
            DB_ENABLED = False

    print("🛰️  " + "="*50)
    print("🛰️   RTL-SDR Advanced - Aircraft & Satellite Tracking")
    print("🛰️   พัฒนาโดย แพรวา (Praewa) - AI Assistant")
    print("🛰️  " + "="*50)
    print()
    print("🔍 Detecting RTL-SDR device...")

    device_info = get_device_info()
    if device_info.get('device_found'):
        print(f"✅ Device: {device_info['manufacturer']} {device_info['product']}")
        print(f"📻 Tuner: {device_info['tuner']}")
    else:
        print("⚠️  Device not found - Running in DEMO mode")

    local_ip = get_local_ip()

    print()
    print("🌐 Starting web server...")
    print("=" * 50)
    print(f"📍 Local:   http://localhost:{args.port}")
    print(f"📡 LAN:     http://{local_ip}:{args.port}")
    print("=" * 50)
    print()
    print("📊 Pages:")
    print(f"   Dashboard:  http://localhost:{args.port}/")
    print(f"   ADS-B:      http://localhost:{args.port}/ads-b")
    print(f"   NOAA:       http://localhost:{args.port}/noaa")
    print(f"   ISS:        http://localhost:{args.port}/iss")
    print(f"   AIS:        http://localhost:{args.port}/ais")
    print(f"   ACARS:      http://localhost:{args.port}/acars")
    print(f"   Spectrum:   http://localhost:{args.port}/spectrum")
    print()
    if DB_ENABLED:
        print("🗄️  Database APIs:")
        print(f"   Stats:      http://localhost:{args.port}/api/db/stats")
        print(f"   Logs:       http://localhost:{args.port}/api/db/logs")
        print(f"   Aircraft:   http://localhost:{args.port}/api/aircraft/history")
        print(f"   NOAA:       http://localhost:{args.port}/api/noaa/captures")
        print(f"   ISS:        http://localhost:{args.port}/api/iss/history")
        print(f"   AIS Ships:  http://localhost:{args.port}/api/ais/ships")
        print(f"   ACARS:      http://localhost:{args.port}/api/acars/messages")
        print(f"   Spectrum:   http://localhost:{args.port}/api/spectrum/history")
        print()
    print(f"🌐 เข้าถึงจากวง LAN ไดที้ี่: http://{local_ip}:{args.port}")
    print()

    # Send startup notification to Telegram
    if TELEGRAM_ENABLED:
        print("📱 Sending Telegram startup notification...")
        try:
            send_startup_notification()
        except Exception as e:
            print(f"⚠️  Telegram notification failed: {e}")

    # Start ISS reminder scheduler
    if TELEGRAM_ENABLED:
        print("⏰ Starting ISS reminder scheduler...")
        start_iss_reminder_scheduler()

    # Start AIS scheduler
    if AIS_ENABLED and TELEGRAM_ENABLED:
        print("🚢 Starting AIS ship tracking scheduler...")
        start_ais_scheduler()

    socketio.run(app, host=args.host, port=args.port, debug=args.debug, allow_unsafe_werkzeug=True)
