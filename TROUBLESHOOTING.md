# Backend Troubleshooting Guide - StockstarCapital

**Date:** December 21, 2025
**Django Version:** 4.2.7
**Purpose:** Common issues and solutions for backend API

---

## Table of Contents

1. [OTP Issues](#otp-issues)
2. [Database Connection Issues](#database-connection-issues)
3. [Authentication Issues](#authentication-issues)
4. [Email Service Issues](#email-service-issues)
5. [API Field Name Mappings](#api-field-name-mappings)

---

## OTP Issues

### Expected Request Formats

#### Verify OTP
```http
POST /api/authentication/stockstarcapital-usercreation-versionone/verify-otp/
Content-Type: application/json

{
  "email": "user@example.com",
  "otp_code": "123456"
}
```

**Required Fields:**
- `email` (string): User's email address
- `otp_code` (string): 6-digit OTP code

**Success Response (200):**
```json
{
  "status": "success",
  "message": "Email verified successfully",
  "data": {
    "user_id": 1,
    "email": "user@example.com",
    "is_verified": true
  }
}
```

**Error Responses:**

**400 - Field Name Mismatch:**
```json
{
  "status": "error",
  "message": "Validation failed",
  "errors": {
    "otp_code": ["This field is required."]
  }
}
```
**Solution:** Frontend must send `otp_code`, not `combinedOtp` or `otp`

**400 - Invalid OTP:**
```json
{
  "status": "error",
  "message": "Invalid or expired OTP"
}
```
**Causes:**
- OTP expired (10 minutes timeout)
- OTP already used
- Incorrect OTP entered
- OTP doesn't match database

**404 - User Not Found:**
```json
{
  "status": "error",
  "message": "User not found"
}
```
**Solution:** Verify email address is correct

---

#### Resend OTP
```http
POST /api/authentication/stockstarcapital-usercreation-versionone/resend-otp/
Content-Type: application/json

{
  "email": "user@example.com"
}
```

**Required Fields:**
- `email` (string): User's email address

**Success Response (200):**
```json
{
  "status": "success",
  "message": "New OTP sent to your email",
  "data": {
    "email": "user@example.com",
    "otp_expires_in": "10 minutes"
  }
}
```

**Error Responses:**

**400 - User Already Verified:**
```json
{
  "status": "error",
  "message": "User is already verified"
}
```
**Solution:** User should login directly, no need for OTP

**404 - User Not Found:**
```json
{
  "status": "error",
  "message": "User not found"
}
```
**Solution:** User needs to register first

---

### Common OTP Problems

#### Problem 1: "OTP Verification Always Fails with 400"
**Symptom:** Frontend sends OTP but backend returns 400 error

**Root Cause:** Field name mismatch
- Frontend sends: `combinedOtp`
- Backend expects: `otp_code`

**Solution:**
```javascript
// ❌ WRONG
await verifyOtpApi({ email, combinedOtp });

// ✅ CORRECT
await verifyOtpApi({ email, otp_code: combinedOtp });
```

---

#### Problem 2: "OTP Expired Too Quickly"
**Symptom:** OTP expires before user can enter it

**Configuration:**
```python
# settings.py
OTP_EXPIRY_MINUTES = 10  # Default: 10 minutes
```

**Check OTP Expiry:**
```python
from stockstarauthversionone.models import OTPVerification
from django.utils import timezone

# Check if OTP is expired
otp = OTPVerification.objects.get(user=user, otp_code='123456')
is_expired = otp.expires_at < timezone.now()
```

---

#### Problem 3: "Email Not Received"
**Symptom:** OTP email never arrives

**Checklist:**
1. Check Brevo API key is configured in Doppler
2. Check backend logs for email sending errors
3. Verify email is not in spam folder
4. Check Brevo account has sufficient credits

**Verify Brevo Configuration:**
```bash
doppler run -- python manage.py shell
```
```python
from django.conf import settings
print(settings.BREVO_API_KEY)  # Should not be empty
```

**Test Email Sending:**
```bash
doppler run -- python manage.py shell
```
```python
from stockstarauthversionone.utils import BrevoEmailService

email_service = BrevoEmailService()
response = email_service.send_otp_email(
    to_email='test@example.com',
    recipient_name='Test User',
    otp_code='123456'
)
print(response)
```

---

## Database Connection Issues

### Multi-Database Architecture

StockstarCapital uses **3 separate PostgreSQL databases**:

```python
# Database 1: Authentication (Port 24001)
DATABASES = {
    'auth': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'StockStar Authentication',
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': 'localhost',
        'PORT': '24001',
    }
}

# Database 2: FYERS Auth (Port 24002)
DATABASES['fyers_auth'] = {
    'ENGINE': 'django.db.backends.postgresql',
    'NAME': 'StockStar FYERS Auth',
    'USER': config('DB_FYERS_USER'),
    'PASSWORD': config('DB_FYERS_PASSWORD'),
    'HOST': 'localhost',
    'PORT': '24002',
}

# Database 3: Historical Data (Port 24003)
DATABASES['fyers_historical'] = {
    'ENGINE': 'django.db.backends.postgresql',
    'NAME': 'StockStar FYERS Historical',
    'USER': config('DB_HISTORICAL_USER'),
    'PASSWORD': config('DB_HISTORICAL_PASSWORD'),
    'HOST': 'localhost',
    'PORT': '24003',
}
```

### Check Database Connections

```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Check specific cluster
sudo -u postgres psql -p 24001 -l
sudo -u postgres psql -p 24002 -l
sudo -u postgres psql -p 24003 -l

# Test Django database connections
doppler run -- python manage.py check --database auth
doppler run -- python manage.py check --database fyers_auth
doppler run -- python manage.py check --database fyers_historical
```

### Common Database Errors

**Error:** `connection to server at "localhost" (127.0.0.1), port 24001 failed`

**Solutions:**
1. Check PostgreSQL cluster is running on that port
2. Verify port in settings.py matches cluster port
3. Check firewall isn't blocking the port

**Error:** `FATAL: password authentication failed for user`

**Solution:**
- Verify Doppler has correct database passwords
- Check `doppler secrets` to see configured values
- Ensure `.env` or Doppler has `DB_PASSWORD`, `DB_FYERS_PASSWORD`, `DB_HISTORICAL_PASSWORD`

---

## Authentication Issues

### Registration

**Endpoint:**
```http
POST /api/authentication/stockstarcapital-usercreation-versionone/register/
```

**Required Fields:**
```json
{
  "user_name": "John",
  "user_middle_name": "M",           // Optional
  "user_surname": "Doe",             // NOT user_last_name!
  "user_country_origin": "USA",
  "email": "john@example.com",
  "user_contact_number": "1234567890",
  "password": "SecurePass123",
  "password_confirmation": "SecurePass123"
}
```

**Common Mistakes:**
- Using `user_last_name` instead of `user_surname` ❌
- Password too short (minimum 8 characters) ❌
- Passwords don't match ❌
- Email already exists ❌

---

### Login

**Endpoint:**
```http
POST /api/authentication/stockstarcapital-usercreation-versionone/login/
```

**Required Fields:**
```json
{
  "email": "john@example.com",
  "password": "SecurePass123"
}
```

**Success Response:**
```json
{
  "status": "success",
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "email": "john@example.com",
    "name": "John M Doe"
  }
}
```

---

## Email Service Issues

### Brevo Configuration

**Required Environment Variables (in Doppler):**
```
BREVO_API_KEY=xkeysib-xxxxxxxxxxxxx
```

### Check Email Service

```bash
doppler run -- python manage.py shell
```
```python
from stockstarauthversionone.tasks import send_otp_email_async
import ray

# Initialize Ray
ray.init(ignore_reinit_error=True)

# Test sending OTP email
result = send_otp_email_async.remote(
    to_email='test@example.com',
    recipient_name='Test User',
    otp_code='123456'
)
print(ray.get(result))
```

### Email Not Sending

**Checklist:**
1. ✅ Brevo API key configured in Doppler
2. ✅ Ray initialized in tasks.py
3. ✅ Correct email template exists
4. ✅ Brevo account has credits
5. ✅ Email address is valid

**Check Brevo Dashboard:**
- Login to Brevo (sendinblue.com)
- Check "Transactional Emails" logs
- Verify API key is active

---

## API Field Name Mappings

### Frontend ↔ Backend Field Names

#### Registration
| Frontend Field | Backend Field | Required |
|----------------|---------------|----------|
| `firstname` | `user_name` | ✅ Yes |
| `middlename` | `user_middle_name` | No |
| `lastname` | `user_surname` | ✅ Yes (NOT user_last_name!) |
| `country` | `user_country_origin` | ✅ Yes |
| `email` | `email` | ✅ Yes |
| `phone` | `user_contact_number` | ✅ Yes |
| `pass` | `password` | ✅ Yes |
| `confirmPassword` | `password_confirmation` | ✅ Yes |

#### OTP Verification
| Frontend Field | Backend Field | Required |
|----------------|---------------|----------|
| `email` | `email` | ✅ Yes |
| `combinedOtp` | `otp_code` | ✅ Yes (use otp_code!) |

#### Login
| Frontend Field | Backend Field | Required |
|----------------|---------------|----------|
| `email` | `email` | ✅ Yes |
| `password` | `password` | ✅ Yes |

---

## Running the Backend

### With Doppler (Recommended)
```bash
cd Backend
doppler run -- python manage.py runserver
```

### Without Doppler (Not Recommended)
Requires `.env` file with all secrets:
```bash
cd Backend
python manage.py runserver
```

---

## Useful Commands

### Check Migrations
```bash
doppler run -- python manage.py showmigrations
```

### Create Superuser
```bash
doppler run -- python manage.py createsuperuser
```

### Check Models
```bash
doppler run -- python manage.py shell
```
```python
from stockstarauthversionone.models import User, OTPVerification
User.objects.all()
OTPVerification.objects.filter(is_used=False)
```

### View All Users
```bash
doppler run -- python manage.py shell
```
```python
from stockstarauthversionone.models import User
for user in User.objects.all():
    print(f"{user.email} - Verified: {user.is_verified}")
```

---

## Getting Help

### Debug Mode
Enable debug mode in settings.py for detailed error messages:
```python
DEBUG = True  # Only for development!
```

### Django Shell
```bash
doppler run -- python manage.py shell
```

### Check Logs
Backend prints all errors to console when running with `runserver`

### Test Endpoints with cURL
```bash
# Test registration
curl -X POST http://localhost:8000/api/authentication/.../register/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_name": "Test",
    "user_surname": "User",
    "email": "test@example.com",
    "user_contact_number": "1234567890",
    "user_country_origin": "USA",
    "password": "Test@12345",
    "password_confirmation": "Test@12345"
  }'
```

---

**Last Updated:** December 21, 2025
**Maintainer:** StockstarCapital Backend Team
