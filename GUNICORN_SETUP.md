# Gunicorn Setup Guide for StockStar Backend

## Overview
This guide explains how to run the StockStar backend application using Gunicorn with Doppler for environment variable management and Cloudflare Tunnel for secure external access.

## Architecture
- **Application Server**: Gunicorn (WSGI server)
- **Environment Management**: Doppler (secrets management)
- **Reverse Proxy/Tunnel**: Cloudflare Tunnel (Zero Trust)
- **Binding**: 127.0.0.1:8000 (localhost only, exposed via Cloudflare)

## Prerequisites
1. Doppler CLI installed and authenticated
2. Cloudflare Tunnel configured
3. Python virtual environment activated
4. All dependencies installed (`pip install -r requirements.txt`)

## Running Gunicorn

### Method 1: Using Gunicorn Config File (Recommended)
```bash
cd /home/stockstar/Desktop/StockstarCapital\ \ TrialVersion/Backend
doppler run --project stockstarcapital --config dev -- gunicorn -c gunicorn_config.py stockstar_backend.wsgi:application
```

### Method 2: Command Line Arguments
```bash
cd /home/stockstar/Desktop/StockstarCapital\ \ TrialVersion/Backend
doppler run --project stockstarcapital --config dev -- gunicorn --bind 127.0.0.1:8000 --workers 4 stockstar_backend.wsgi:application
```

### Method 3: Using systemd Service (Production)
See the "Systemd Service Setup" section below.

## Configuration Details

### Gunicorn Settings
- **Bind Address**: 127.0.0.1:8000 (localhost only)
- **Workers**: 4 (adjust based on CPU cores)
- **Timeout**: 30 seconds
- **Worker Class**: sync

### Doppler Configuration
- **Project**: stockstarcapital
- **Config**: dev (for development)

### Key Environment Variables (in Doppler)
- `CORS_ORIGINS`: https://trialapp.stockstarcapital.com
- `SECRET_KEY`: Django secret key
- `DB_PASSWORD`: Database password
- `DB_FYERS_PASSWORD`: FYERS database password
- `DB_FYERS_HISTORICAL_PASSWORD`: Historical data database password
- `BREVO_API_KEY`: Email service API key

## Cloudflare Tunnel Setup
The backend is accessible at: `https://trialapp.stockstarcapital.com`

Cloudflare Tunnel forwards requests from the public URL to `127.0.0.1:8000`.

## Systemd Service Setup (Optional - for production)

Create a systemd service file:

```bash
sudo nano /etc/systemd/system/stockstar-backend.service
```

Add the following content:

```ini
[Unit]
Description=StockStar Backend Gunicorn Server
After=network.target postgresql.service

[Service]
Type=notify
User=stockstar
Group=stockstar
WorkingDirectory=/home/stockstar/Desktop/StockstarCapital  TrialVersion/Backend
Environment="PATH=/home/stockstar/miniconda3/envs/rapids25.10/bin"
ExecStart=/home/stockstar/miniconda3/envs/rapids25.10/bin/doppler run --project stockstarcapital --config dev -- /home/stockstar/miniconda3/envs/rapids25.10/bin/gunicorn -c gunicorn_config.py stockstar_backend.wsgi:application
ExecReload=/bin/kill -s HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Enable and start the service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable stockstar-backend
sudo systemctl start stockstar-backend
sudo systemctl status stockstar-backend
```

### Service Management Commands
```bash
# Start the service
sudo systemctl start stockstar-backend

# Stop the service
sudo systemctl stop stockstar-backend

# Restart the service (after Doppler config changes)
sudo systemctl restart stockstar-backend

# View logs
sudo journalctl -u stockstar-backend -f

# Check status
sudo systemctl status stockstar-backend
```

## Starting the Backend Manually

### Quick Start
```bash
cd "/home/stockstar/Desktop/StockstarCapital  TrialVersion/Backend"
doppler run --project stockstarcapital --config dev -- gunicorn -c gunicorn_config.py stockstar_backend.wsgi:application
```

### With Verbose Logging
```bash
cd "/home/stockstar/Desktop/StockstarCapital  TrialVersion/Backend"
doppler run --project stockstarcapital --config dev -- gunicorn -c gunicorn_config.py --log-level debug stockstar_backend.wsgi:application
```

## Stopping the Backend

### If running in terminal
Press `Ctrl + C`

### If running in background
```bash
# Find the process
ps aux | grep gunicorn | grep stockstar_backend

# Kill the master process
kill <PID>

# Or kill all gunicorn processes (use with caution)
pkill -f "gunicorn.*stockstar_backend"
```

## Updating Environment Variables

After updating any environment variable in Doppler:

1. **If running manually**: Stop (Ctrl+C) and restart Gunicorn
2. **If using systemd**:
   ```bash
   sudo systemctl restart stockstar-backend
   ```

## Verifying the Setup

### Check if Gunicorn is running
```bash
ps aux | grep gunicorn | grep stockstar_backend
```

### Test the backend locally
```bash
curl http://127.0.0.1:8000/
```

### Test the backend via Cloudflare
```bash
curl https://trialapp.stockstarcapital.com/
```

## Troubleshooting

### Gunicorn won't start
1. Check if port 8000 is already in use:
   ```bash
   lsof -i :8000
   ```
2. Check Django configuration:
   ```bash
   python manage.py check
   ```
3. Verify Doppler secrets:
   ```bash
   doppler secrets --project stockstarcapital --config dev
   ```

### CORS errors
1. Verify CORS_ORIGINS is set correctly in Doppler:
   ```bash
   doppler secrets get CORS_ORIGINS --project stockstarcapital --config dev
   ```
2. Should be: `https://trialapp.stockstarcapital.com`
3. Restart Gunicorn after changes

### Database connection errors
1. Check if PostgreSQL is running:
   ```bash
   sudo systemctl status postgresql
   ```
2. Verify database credentials in Doppler
3. Test database connection:
   ```bash
   python manage.py migrate --database=default --check
   ```

### Cloudflare Tunnel not working
1. Check if cloudflared is running:
   ```bash
   ps aux | grep cloudflared
   ```
2. Check Cloudflare Tunnel logs:
   ```bash
   journalctl -u cloudflared -f
   ```

## Production Best Practices

1. **Use systemd service** for automatic restarts and better management
2. **Set DEBUG=False** in Doppler for production config
3. **Use production-grade database** credentials
4. **Enable SSL/HTTPS** (handled by Cloudflare)
5. **Monitor logs** regularly
6. **Set up log rotation** for application logs
7. **Use multiple workers** based on CPU cores
8. **Set appropriate timeouts** for your use case

## File Structure
```
Backend/
├── gunicorn_config.py          # Gunicorn configuration
├── stockstar_backend/
│   ├── wsgi.py                 # WSGI application entry point
│   └── settings.py             # Django settings
├── manage.py                   # Django management script
├── requirements.txt            # Python dependencies
└── GUNICORN_SETUP.md          # This file
```

## Quick Reference Commands

```bash
# Start backend
cd "/home/stockstar/Desktop/StockstarCapital  TrialVersion/Backend"
doppler run --project stockstarcapital --config dev -- gunicorn -c gunicorn_config.py stockstar_backend.wsgi:application

# Check if running
ps aux | grep gunicorn

# Stop backend
pkill -f "gunicorn.*stockstar_backend"

# View Doppler secrets
doppler secrets --project stockstarcapital --config dev

# Update CORS setting
doppler secrets set CORS_ORIGINS="https://trialapp.stockstarcapital.com" --project stockstarcapital --config dev

# Test backend
curl http://127.0.0.1:8000/
curl https://trialapp.stockstarcapital.com/
```

## Support
For issues or questions, check:
- Django logs
- Gunicorn logs (stdout/stderr)
- Cloudflare Tunnel logs
- PostgreSQL logs
