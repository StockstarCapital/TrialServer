# Multi-Laptop Frontend Development Setup

## Overview
This guide explains how to connect the backend (`https://trialapp.stockstarcapital.com`) to frontend running on **multiple laptops** for development.

---

## ✅ Current Configuration (DONE)

The backend now accepts requests from:
1. **Production URL:** `https://trialapp.stockstarcapital.com`
2. **Any localhost port:** `http://localhost:*` (e.g., 3000, 5173, 5174, 8080)
3. **Any 127.0.0.1 port:** `http://127.0.0.1:*`

This means **any laptop** running the frontend on localhost can connect to the backend!

---

## How to Connect from Another Laptop

### Option 1: Same Port (Recommended) ✅

**On the other laptop:**

```bash
# Clone the frontend repository
git clone <frontend-repo-url>
cd frontend

# Install dependencies
npm install

# Run the development server (usually starts on port 5173)
npm run dev
```

**That's it!** The frontend will automatically connect to `https://trialapp.stockstarcapital.com`

---

### Option 2: Different Port

If the frontend runs on a different port on the other laptop:

**Example: Port 3000**

```bash
# Run on specific port
npm run dev -- --port 3000

# Or for Vite
npm run dev -- --port 3000

# Or for Create React App
PORT=3000 npm start
```

**No backend changes needed!** The regex pattern allows any localhost port.

---

### Option 3: Access from Different Network/IP

If you want to access the frontend from another device on the network:

#### On the laptop running the frontend:

```bash
# Run Vite with network access
npm run dev -- --host

# This will show:
# Local:   http://localhost:5173
# Network: http://192.168.1.100:5173  ← Other devices can access this
```

#### Update Backend CORS (if using network IP):

```bash
# On the backend server
doppler secrets set CORS_ORIGINS="https://trialapp.stockstarcapital.com,http://localhost:5173,http://192.168.1.100:5173" --project stockstarcapital --config dev

# Restart Gunicorn
pkill -f "gunicorn.*stockstar_backend"
cd "/home/stockstar/Desktop/StockstarCapital  TrialVersion/Backend"
nohup /usr/bin/doppler run --project stockstarcapital --config dev -- /home/stockstar/miniconda3/envs/rapids25.10/bin/gunicorn -c gunicorn_config.py stockstar_backend.wsgi:application > /tmp/gunicorn.log 2>&1 &
```

---

## Frontend Configuration

### Configure API Base URL

In your frontend code, set the API base URL to the backend:

**React/Vite Example:**

Create a `.env` file in the frontend:

```env
VITE_API_BASE_URL=https://trialapp.stockstarcapital.com
```

**In your API service:**

```javascript
// src/services/api.js
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'https://trialapp.stockstarcapital.com';

export const registerUser = async (userData) => {
  const response = await fetch(`${API_BASE_URL}/api/authentication/stockstarcapital-usercreation-versionone/register/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(userData),
  });
  return response.json();
};
```

---

## Important: Cloudflare Access Configuration

**You MUST configure Cloudflare Access to bypass API endpoints** (as explained in `CLOUDFLARE_ACCESS_SETUP.md`):

1. Go to Cloudflare Zero Trust Dashboard
2. Create a Bypass policy for `/api/*` paths
3. Move the policy to the TOP

Without this, Cloudflare will block all API requests from your local frontend!

---

## Testing the Connection

### Test 1: From the other laptop's browser

Open browser console and run:

```javascript
fetch('https://trialapp.stockstarcapital.com/health/')
  .then(res => res.json())
  .then(data => console.log(data))
  .catch(err => console.error(err));
```

**Expected result:**
```json
{
  "status": "healthy",
  "service": "StockstarCapital Backend API",
  "version": "1.0.0"
}
```

### Test 2: Test CORS from localhost

```javascript
fetch('https://trialapp.stockstarcapital.com/api/authentication/stockstarcapital-usercreation-versionone/register/', {
  method: 'OPTIONS',
  headers: {
    'Origin': 'http://localhost:5173',
    'Access-Control-Request-Method': 'POST',
  }
})
.then(res => {
  console.log('CORS headers:', res.headers);
})
.catch(err => console.error(err));
```

### Test 3: From terminal on the other laptop

```bash
# Test health endpoint
curl https://trialapp.stockstarcapital.com/health/

# Test CORS
curl -X OPTIONS https://trialapp.stockstarcapital.com/api/authentication/stockstarcapital-usercreation-versionone/register/ \
  -H "Origin: http://localhost:5173" \
  -v 2>&1 | grep -i "access-control"
```

---

## Multiple Developers Setup

### Scenario: 3 developers, 3 laptops

**Developer 1:**
```bash
npm run dev  # Runs on port 5173
```

**Developer 2:**
```bash
npm run dev -- --port 3000  # Runs on port 3000
```

**Developer 3:**
```bash
npm run dev -- --port 5174  # Runs on port 5174
```

**All will work!** Because backend accepts any localhost port.

---

## Troubleshooting

### Issue: CORS error on the other laptop

**Check:**
1. Is Cloudflare Access configured to bypass `/api/*`? (Most common issue)
2. Is the frontend using the correct API URL?
3. Is Gunicorn running on the backend server?

**Debug:**
```bash
# Check browser console for exact error
# Check Network tab in DevTools
# Look for the Origin header in the request
```

### Issue: Cannot reach backend

**Check:**
1. Can you ping `trialapp.stockstarcapital.com`?
2. Is the other laptop connected to the internet?
3. Is Cloudflare Tunnel running?

**Test:**
```bash
# From the other laptop
ping trialapp.stockstarcapital.com
curl https://trialapp.stockstarcapital.com/health/
```

### Issue: Getting authentication redirect

**Problem:** Cloudflare Access is not configured correctly

**Solution:**
- Go to Cloudflare Zero Trust Dashboard
- Add Bypass policy for `/api/*` paths
- See `CLOUDFLARE_ACCESS_SETUP.md` for details

---

## Security Notes

### Development vs Production

**Current setup (Development):**
- Allows any localhost port
- Good for development with multiple laptops/developers
- Not secure for production

**For Production:**
- Remove localhost from CORS
- Only allow specific production domains
- Use environment-based configuration

### Recommended CORS for Production:

```bash
# Production CORS (only production frontend)
doppler secrets set CORS_ORIGINS="https://trialapp.stockstarcapital.com,https://app.stockstarcapital.com" --project stockstarcapital --config prod
```

---

## Quick Reference

### Check Current CORS Settings
```bash
doppler secrets get CORS_ORIGINS --project stockstarcapital --config dev --plain
```

### Add New Origin
```bash
doppler secrets set CORS_ORIGINS="https://trialapp.stockstarcapital.com,http://localhost:5173,http://192.168.1.100:5173" --project stockstarcapital --config dev
```

### Restart Backend
```bash
pkill -f "gunicorn.*stockstar_backend"
cd "/home/stockstar/Desktop/StockstarCapital  TrialVersion/Backend"
nohup /usr/bin/doppler run --project stockstarcapital --config dev -- /home/stockstar/miniconda3/envs/rapids25.10/bin/gunicorn -c gunicorn_config.py stockstar_backend.wsgi:application > /tmp/gunicorn.log 2>&1 &
```

### Test Connection
```bash
curl https://trialapp.stockstarcapital.com/health/
```

---

## Summary

✅ **Backend configured to accept requests from ANY laptop running frontend on localhost**
✅ **No additional configuration needed for new laptops**
✅ **Just run `npm run dev` on any laptop and it will work**
⚠️ **Make sure Cloudflare Access is configured to bypass `/api/*` paths**

For more details, see:
- `CLOUDFLARE_ACCESS_SETUP.md` - Cloudflare configuration
- `GUNICORN_SETUP.md` - Backend setup and management
