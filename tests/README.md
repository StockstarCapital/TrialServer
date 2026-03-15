# Test Scripts for StockstarCapital Backend

This folder contains test scripts for validating backend functionality.

## Available Tests

### 1. `test_brevo_simple.py` ✅ Recommended
**Purpose**: Test Brevo OTP email sending (standalone, no Django required)

**Usage**:
```bash
# Run with Doppler (from Backend directory)
cd ..
doppler run -- python tests/test_brevo_simple.py
```

**What it tests**:
- Brevo API authentication
- OTP email sending
- Email template rendering
- Doppler secrets injection

**Requirements**:
- Doppler CLI installed and configured
- Brevo secrets in Doppler (BREVO_API_KEY, BREVO_SENDER_EMAIL, BREVO_SENDER_NAME)
- Python packages: sib-api-v3-sdk

---

### 2. `test_brevo_email.py`
**Purpose**: Test Brevo email via Django framework (requires full Django setup)

**Usage**:
```bash
# Requires database configuration
cd ..
doppler run -- python tests/test_brevo_email.py
```

**What it tests**:
- Django email service integration
- OTP generation and sending
- Full Django environment

**Requirements**:
- Full Django setup with database configured
- All Doppler secrets configured

---

## Test Results History

### 2025-12-17 - Initial Brevo Email Test
- ✅ Test email sent successfully
- ✅ Recipient: jayytsali@gmail.com
- ✅ OTP Code: 319995
- ✅ Message ID: `<202512171524.47111317509@smtp-relay.mailin.fr>`
- ✅ Sender: StockstarCapital Support <noreply@stockstarcapital.com>

---

## Adding New Tests

When creating new test scripts:
1. Place them in this `tests/` folder
2. Use descriptive names: `test_<feature>_<description>.py`
3. Add usage instructions to this README
4. Document test results in CHANGES_LOG.md
5. Use Doppler for secrets: `doppler run -- python tests/test_name.py`
