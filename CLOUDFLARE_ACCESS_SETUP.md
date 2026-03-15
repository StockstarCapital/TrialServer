# Cloudflare Access Configuration for Local Frontend Development

## Problem
- Backend is hosted at `https://trialapp.stockstarcapital.com` with Cloudflare Zero Trust
- Frontend runs locally (e.g., `http://localhost:5173`)
- Cloudflare Zero Trust blocks API requests from the local frontend

## Solution: Bypass Authentication for API Endpoints

You need to configure Cloudflare Access to **bypass authentication for API paths** while keeping it for other paths.

---

## Step-by-Step Configuration

### Option 1: Bypass API Endpoints (Recommended for Development)

1. **Log into Cloudflare Zero Trust Dashboard**
   - Go to https://one.dash.cloudflare.com/
   - Select your account

2. **Navigate to Access > Applications**
   - Find your `trialapp.stockstarcapital.com` application

3. **Edit the Application**
   - Click on the application to edit it

4. **Add a Bypass Policy for API Endpoints**

   **Method A: Create a separate policy for API paths**

   Add a new policy with these settings:
   - **Policy Name**: `Bypass API Endpoints`
   - **Action**: `Bypass`
   - **Include rules**:
     - Selector: `Hostname`
     - Value: `trialapp.stockstarcapital.com`
   - **And rule**:
     - Selector: `Path`
     - Value: `/api/*`

   This will bypass authentication for all `/api/*` endpoints.

   **Method B: Create bypass for specific API paths**

   If you want more granular control:
   - Path: `/api/authentication/*`
   - Path: `/api/fyers/*`
   - Path: `/api/fyers-data/*`

5. **Reorder Policies**
   - Make sure the Bypass policy is **BEFORE** any authentication policies
   - Cloudflare processes policies in order, top to bottom

6. **Save and Deploy**
   - Click "Save application"

---

### Option 2: Use Service Tokens (More Secure)

If you want to keep authentication but allow your local frontend to authenticate:

1. **Create a Service Token**
   - Go to Access > Service Auth > Service Tokens
   - Click "Create Service Token"
   - Name: `Frontend Dev Token`
   - Copy the Client ID and Client Secret (you won't see the secret again!)

2. **Add Service Token to API Policy**
   - Edit your application
   - Create a new policy:
     - **Policy Name**: `Allow Service Token for API`
     - **Action**: `Allow`
     - **Include**:
       - Hostname: `trialapp.stockstarcapital.com`
       - Path: `/api/*`
     - **Include**:
       - Service Token: Select your created token

3. **Configure Frontend to Use Service Token**

   Add these headers to all API requests from your frontend:
   ```javascript
   {
     'CF-Access-Client-Id': 'YOUR_CLIENT_ID',
     'CF-Access-Client-Secret': 'YOUR_CLIENT_SECRET'
   }
   ```

---

### Option 3: Disable Cloudflare Access Temporarily

If you're just developing and want to remove the authentication entirely:

1. **Go to Access > Applications**
2. **Find your application**
3. **Delete or disable the application**
4. **OR change the policy action from "Allow" to "Bypass"**

---

## Testing After Configuration

### Test 1: Verify API is accessible without authentication
```bash
curl https://trialapp.stockstarcapital.com/health/
```

Should return: `{"status": "healthy", ...}`

### Test 2: Verify API accepts requests with CORS
```bash
curl -X OPTIONS https://trialapp.stockstarcapital.com/api/authentication/stockstarcapital-usercreation-versionone/register/ \
  -H "Origin: http://localhost:5173" \
  -H "Access-Control-Request-Method: POST" \
  -v
```

Should see: `access-control-allow-origin: http://localhost:5173`

### Test 3: Test from your local frontend
From your React/Vite app:
```javascript
fetch('https://trialapp.stockstarcapital.com/health/')
  .then(res => res.json())
  .then(data => console.log(data))
  .catch(err => console.error(err));
```

---

## Important Notes

### CORS Configuration
Your backend already has CORS configured for:
- `https://trialapp.stockstarcapital.com`

**You also need to add your local frontend URL** to CORS:

Update Doppler:
```bash
doppler secrets set CORS_ORIGINS="https://trialapp.stockstarcapital.com,http://localhost:5173" --project stockstarcapital --config dev
```

Then restart Gunicorn:
```bash
pkill -f "gunicorn.*stockstar_backend"
cd "/home/stockstar/Desktop/StockstarCapital  TrialVersion/Backend"
nohup /usr/bin/doppler run --project stockstarcapital --config dev -- /home/stockstar/miniconda3/envs/rapids25.10/bin/gunicorn -c gunicorn_config.py stockstar_backend.wsgi:application > /tmp/gunicorn.log 2>&1 &
```

### Security Considerations

**For Development:**
- Bypassing API endpoints is acceptable
- Make sure to restrict by path (only `/api/*`)

**For Production:**
- Use Service Tokens or proper authentication
- Don't bypass authentication for sensitive endpoints
- Implement rate limiting
- Use application-level authentication (JWT, session tokens)

---

## Recommended Setup for Your Use Case

Based on your requirement (local frontend, hosted backend):

1. **Bypass authentication for `/api/*` paths** (Option 1)
2. **Add `http://localhost:5173` to CORS_ORIGINS**
3. **Keep Cloudflare Access for admin panel** (`/admin/*`)

### Cloudflare Access Policy Structure
```
Policy 1: Bypass API (Order: 1)
  - Action: Bypass
  - Hostname: trialapp.stockstarcapital.com
  - Path: /api/*

Policy 2: Bypass Health Check (Order: 2)
  - Action: Bypass
  - Hostname: trialapp.stockstarcapital.com
  - Path: /health/*

Policy 3: Allow Email (Order: 3) [Optional - for admin access]
  - Action: Allow
  - Hostname: trialapp.stockstarcapital.com
  - Email: admin@stockstarcapital.com
```

---

## Troubleshooting

### Issue: Still getting authentication redirect
- Check policy order in Cloudflare Access
- Bypass policies must be FIRST
- Clear browser cache and cookies

### Issue: CORS errors persist
- Verify CORS_ORIGINS includes your local URL
- Restart Gunicorn after changing Doppler
- Check browser console for exact CORS error

### Issue: Backend not responding
- Check if Gunicorn is running: `ps aux | grep gunicorn`
- Check Cloudflare Tunnel is running: `ps aux | grep cloudflared`
- Check logs: `tail -f /tmp/gunicorn.log`

---

## Quick Commands Reference

```bash
# Update CORS to include local frontend
doppler secrets set CORS_ORIGINS="https://trialapp.stockstarcapital.com,http://localhost:5173" --project stockstarcapital --config dev

# Restart Gunicorn
pkill -f "gunicorn.*stockstar_backend"
cd "/home/stockstar/Desktop/StockstarCapital  TrialVersion/Backend"
nohup /usr/bin/doppler run --project stockstarcapital --config dev -- /home/stockstar/miniconda3/envs/rapids25.10/bin/gunicorn -c gunicorn_config.py stockstar_backend.wsgi:application > /tmp/gunicorn.log 2>&1 &

# Test health endpoint
curl https://trialapp.stockstarcapital.com/health/

# Test register endpoint with CORS
curl -X OPTIONS https://trialapp.stockstarcapital.com/api/authentication/stockstarcapital-usercreation-versionone/register/ \
  -H "Origin: http://localhost:5173" \
  -v 2>&1 | grep -i "access-control"
```
