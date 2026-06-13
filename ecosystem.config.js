module.exports = {
  apps: [{
    name: 'rtl-sdr-advanced',
    script: '/opt/rtl-sdr-advanced/backend/app.py',
    interpreter: '/opt/rtl-sdr-advanced/venv/bin/python',
    cwd: '/opt/rtl-sdr-advanced',
    env: {
      PYTHONUNBUFFERED: '1',
      FLASK_ENV: 'production'
    },
    error_file: '/opt/rtl-sdr-advanced/pm2-error.log',
    out_file: '/opt/rtl-sdr-advanced/pm2-out.log',
    log_file: '/opt/rtl-sdr-advanced/pm2-combined.log',
    time: true,
    instances: 1,
    autorestart: true,
    max_memory_restart: '1G',
    watch: false
  }]
};
