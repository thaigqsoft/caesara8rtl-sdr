#!/usr/bin/env python3
"""
RTL-SDR Advanced - SQLite Database Module
พัฒนาโดย แพรวา (Praewa) - AI Assistant

ฐานข้อมูล SQLite สำหรับบันทึก:
- ข้อมูลเครื่องบิน (ADS-B)
- ภาพดาวเทียม (NOAA)
- ตำแหน่ง ISS
- ข้อมูล Spectrum
- Logs / Activities
"""

import os
import sqlite3
import json
from datetime import datetime
from threading import Lock

# Database path
DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
DB_PATH = os.path.join(DB_DIR, 'rtlsdr.db')

# Thread-safe lock
db_lock = Lock()

def init_database():
    """Initialize SQLite database with all tables"""
    os.makedirs(DB_DIR, exist_ok=True)

    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Aircraft tracking table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS aircraft (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                icao TEXT NOT NULL,
                flight TEXT,
                latitude REAL,
                longitude REAL,
                altitude INTEGER,
                speed INTEGER,
                heading INTEGER,
                vertical_rate INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # NOAA satellite captures
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS noaa_captures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                satellite TEXT NOT NULL,
                frequency REAL,
                file_path TEXT,
                duration INTEGER,
                max_elevation INTEGER,
                aos_time DATETIME,
                los_time DATETIME,
                status TEXT DEFAULT 'completed',
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # ISS passes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS iss_passes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                aos_time DATETIME,
                los_time DATETIME,
                max_elevation INTEGER,
                duration INTEGER,
                visible BOOLEAN,
                latitude REAL,
                longitude REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Spectrum snapshots
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS spectrum_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                center_freq INTEGER,
                sample_rate INTEGER,
                gain TEXT,
                fft_data TEXT,
                peak_freq REAL,
                peak_power REAL,
                noise_floor REAL,
                snr REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # System logs / activities
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level TEXT,
                source TEXT,
                message TEXT,
                details TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # FM Stations presets
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fm_stations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                frequency INTEGER,
                last_detected DATETIME,
                signal_strength REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create indexes for faster queries
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_aircraft_icao ON aircraft(icao)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_aircraft_time ON aircraft(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_noaa_time ON noaa_captures(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_iss_time ON iss_passes(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_spectrum_time ON spectrum_snapshots(timestamp)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_logs_time ON system_logs(timestamp)')

        conn.commit()
        conn.close()

    print(f"✅ Database initialized: {DB_PATH}")
    return True

# =====================
# Aircraft Functions
# =====================

def save_aircraft(data):
    """Save aircraft data to database"""
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO aircraft (icao, flight, latitude, longitude, altitude, speed, heading, vertical_rate)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('icao'),
            data.get('flight'),
            data.get('lat'),
            data.get('lon'),
            data.get('altitude'),
            data.get('speed'),
            data.get('heading'),
            data.get('vertical_rate')
        ))
        conn.commit()
        conn.close()

def get_aircraft_history(icao=None, limit=100, hours=24):
    """Get aircraft history"""
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        if icao:
            cursor.execute('''
                SELECT * FROM aircraft
                WHERE icao = ? AND timestamp > datetime('now', '-{} hours')
                ORDER BY timestamp DESC LIMIT ?
            '''.format(hours), (icao, limit))
        else:
            cursor.execute('''
                SELECT * FROM aircraft
                WHERE timestamp > datetime('now', '-{} hours')
                ORDER BY timestamp DESC LIMIT ?
            '''.format(hours), (limit,))

        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows

def get_aircraft_stats(hours=24):
    """Get aircraft statistics"""
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT
                COUNT(DISTINCT icao) as unique_aircraft,
                COUNT(*) as total_records,
                AVG(altitude) as avg_altitude,
                MAX(altitude) as max_altitude,
                AVG(speed) as avg_speed,
                MAX(speed) as max_speed
            FROM aircraft
            WHERE timestamp > datetime('now', '-{} hours')
        '''.format(hours))

        row = cursor.fetchone()
        conn.close()
        return {
            'unique_aircraft': row[0] or 0,
            'total_records': row[1] or 0,
            'avg_altitude': round(row[2], 2) if row[2] else 0,
            'max_altitude': row[3] or 0,
            'avg_speed': round(row[4], 2) if row[4] else 0,
            'max_speed': row[5] or 0
        }

# =====================
# NOAA Functions
# =====================

def save_noaa_capture(data):
    """Save NOAA satellite capture"""
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO noaa_captures (satellite, frequency, file_path, duration, max_elevation, aos_time, los_time)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('satellite'),
            data.get('frequency'),
            data.get('file_path'),
            data.get('duration'),
            data.get('max_elevation'),
            data.get('aos_time'),
            data.get('los_time')
        ))
        conn.commit()
        conn.close()

def get_noaa_captures(limit=50):
    """Get NOAA capture history"""
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM noaa_captures
            ORDER BY timestamp DESC LIMIT ?
        ''', (limit,))
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows

def delete_noaa_capture(capture_id):
    """Delete a NOAA capture by ID"""
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT file_path FROM noaa_captures WHERE id = ?', (capture_id,))
        row = cursor.fetchone()
        file_path = row[0] if row else None
        cursor.execute('DELETE FROM noaa_captures WHERE id = ?', (capture_id,))
        conn.commit()
        conn.close()
        return file_path

# =====================
# ISS Functions
# =====================

def save_iss_pass(data):
    """Save ISS pass data"""
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO iss_passes (aos_time, los_time, max_elevation, duration, visible, latitude, longitude)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('aos_time'),
            data.get('los_time'),
            data.get('max_elevation'),
            data.get('duration'),
            data.get('visible', False),
            data.get('latitude'),
            data.get('longitude')
        ))
        conn.commit()
        conn.close()

def get_iss_passes(limit=50, visible_only=False):
    """Get ISS pass history"""
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        if visible_only:
            cursor.execute('''
                SELECT * FROM iss_passes
                WHERE visible = 1
                ORDER BY timestamp DESC LIMIT ?
            ''', (limit,))
        else:
            cursor.execute('''
                SELECT * FROM iss_passes
                ORDER BY timestamp DESC LIMIT ?
            ''', (limit,))

        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows

# =====================
# Spectrum Functions
# =====================

def save_spectrum_snapshot(data):
    """Save spectrum snapshot"""
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO spectrum_snapshots
            (center_freq, sample_rate, gain, fft_data, peak_freq, peak_power, noise_floor, snr)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('center_freq'),
            data.get('sample_rate'),
            data.get('gain'),
            json.dumps(data.get('fft_data', [])),
            data.get('peak_freq'),
            data.get('peak_power'),
            data.get('noise_floor'),
            data.get('snr')
        ))
        conn.commit()
        conn.close()

def get_spectrum_history(hours=1, limit=100):
    """Get spectrum history"""
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM spectrum_snapshots
            WHERE timestamp > datetime('now', '-{} hours')
            ORDER BY timestamp DESC LIMIT ?
        '''.format(hours), (limit,))
        rows = [dict(row) for row in cursor.fetchall()]
        for row in rows:
            row['fft_data'] = json.loads(row['fft_data']) if row['fft_data'] else []
        conn.close()
        return rows

# =====================
# System Logs
# =====================

def add_log(level, source, message, details=None):
    """Add system log"""
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO system_logs (level, source, message, details)
            VALUES (?, ?, ?, ?)
        ''', (level, source, message, json.dumps(details) if details else None))
        conn.commit()
        conn.close()

def get_logs(level=None, limit=100, hours=24):
    """Get system logs"""
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        if level:
            cursor.execute('''
                SELECT * FROM system_logs
                WHERE level = ? AND timestamp > datetime('now', '-{} hours')
                ORDER BY timestamp DESC LIMIT ?
            '''.format(hours), (level, limit))
        else:
            cursor.execute('''
                SELECT * FROM system_logs
                WHERE timestamp > datetime('now', '-{} hours')
                ORDER BY timestamp DESC LIMIT ?
            '''.format(hours), (limit,))

        rows = [dict(row) for row in cursor.fetchall()]
        for row in rows:
            if row['details']:
                try:
                    row['details'] = json.loads(row['details'])
                except:
                    pass
        conn.close()
        return rows

# =====================
# Database Stats
# =====================

def get_db_stats():
    """Get database statistics"""
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        stats = {}
        tables = ['aircraft', 'noaa_captures', 'iss_passes', 'spectrum_snapshots', 'system_logs']

        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            stats[table] = cursor.fetchone()[0]

        # Database size
        cursor.execute("SELECT page_count * page_size FROM pragma_page_count(), pragma_page_size()")
        size_row = cursor.fetchone()
        stats['db_size_bytes'] = size_row[0] if size_row else 0
        stats['db_size_mb'] = round(stats['db_size_bytes'] / (1024 * 1024), 2)

        conn.close()
        return stats

def cleanup_old_data(days=30):
    """Clean up data older than specified days"""
    with db_lock:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        deleted = {}
        tables = ['aircraft', 'noaa_captures', 'iss_passes', 'spectrum_snapshots', 'system_logs']

        for table in tables:
            cursor.execute(f"""
                DELETE FROM {table}
                WHERE timestamp < datetime('now', '-{days} days')
            """)
            deleted[table] = cursor.rowcount

        conn.commit()
        conn.close()
        return deleted

# Initialize on import
if __name__ == '__main__':
    init_database()
    print("Database initialized successfully!")
