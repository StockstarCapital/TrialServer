# Doppler Database Secrets Configuration

**Created**: 2025-12-21
**Purpose**: Guide for managing database credentials in Doppler

---

## Table of Contents

1. [Overview](#overview)
2. [Database Credentials in Doppler](#database-credentials-in-doppler)
3. [How to View Secrets](#how-to-view-secrets)
4. [How to Update Secrets](#how-to-update-secrets)
5. [Using Secrets in Django](#using-secrets-in-django)
6. [Environment Variables](#environment-variables)
7. [Security Best Practices](#security-best-practices)
8. [Troubleshooting](#troubleshooting)

---

## Overview

All database credentials for StockstarCapital backend are securely stored in **Doppler** (secrets management platform).

**Benefits**:
- ✅ No passwords in code or .env files
- ✅ Centralized secret management
- ✅ Easy rotation without code changes
- ✅ Team collaboration with access control
- ✅ Audit logs for secret access

---

## Database Credentials in Doppler

### Secrets Added (2025-12-21)

The following database credentials were added to Doppler `dev` environment:

| Secret Name | Purpose | Database | Port |
|-------------|---------|----------|------|
| `DB_PASSWORD` | Authentication database password | StockStar Authentication | 24001 |
| `DB_FYERS_PASSWORD` | FYERS auth database password | StockStar FYERS Auth | 24002 |
| `DB_FYERS_HISTORICAL_PASSWORD` | Historical data database password | StockStar FYERS Historical | 24003 |

### How They Were Added

```bash
doppler secrets set DB_PASSWORD="utj4emtj8hBAjv4gVx2RLGI5S9lsQqk7DgxFX-M7qs8"
doppler secrets set DB_FYERS_PASSWORD="U6Scr4wUm-b_XdSmjB_Uz8I15Sj88_UyFZbKpv1bnhs"
doppler secrets set DB_FYERS_HISTORICAL_PASSWORD="w2N3ynCV83mh8l6kUhKQGfEiKvNBQs-b2-UpyhnRoSk"
```

---

## How to View Secrets

### View All Secrets (values hidden)

```bash
doppler secrets
```

**Output**:
```
┌─────────────────────────────┬─────────────────────────────┬──────┐
│ NAME                        │ VALUE                       │ NOTE │
├─────────────────────────────┼─────────────────────────────┼──────┤
│ DB_PASSWORD                 │ utj4emtj8hBAjv4gVx2RLGI5... │      │
│ DB_FYERS_PASSWORD           │ U6Scr4wUm-b_XdSmjB_Uz8I1... │      │
│ DB_FYERS_HISTORICAL_PASSWORD│ w2N3ynCV83mh8l6kUhKQGfEi... │      │
└─────────────────────────────┴─────────────────────────────┴──────┘
```

### View Specific Secret (plaintext)

```bash
# View authentication database password
doppler secrets get DB_PASSWORD --plain

# View FYERS auth database password
doppler secrets get DB_FYERS_PASSWORD --plain

# View FYERS historical database password
doppler secrets get DB_FYERS_HISTORICAL_PASSWORD --plain
```

⚠️ **Warning**: `--plain` displays the password in your terminal. Use carefully!

### View All Database Secrets

```bash
# Filter for database-related secrets
doppler secrets | grep -E "DB_"
```

---

## How to Update Secrets

### Update Individual Secret

```bash
doppler secrets set DB_PASSWORD="new_password_here"
```

### Update Multiple Secrets

```bash
doppler secrets set DB_PASSWORD="new_password_1"
doppler secrets set DB_FYERS_PASSWORD="new_password_2"
doppler secrets set DB_FYERS_HISTORICAL_PASSWORD="new_password_3"
```

### Verify Updates

```bash
# Check that secrets were updated
doppler secrets | grep -E "DB_"
```

### Important Notes

⚠️ **Before updating database passwords in Doppler**:
1. Update the password in PostgreSQL first
2. Then update Doppler to match
3. Restart Django application to pick up new passwords

**Example workflow**:
```bash
# Step 1: Update password in PostgreSQL
sudo -u postgres psql -p 24001 -c "ALTER USER stockstar_auth_user WITH PASSWORD 'new_password';"

# Step 2: Update password in Doppler
doppler secrets set DB_PASSWORD="new_password"

# Step 3: Restart Django
doppler run -- python manage.py runserver
```

---

## Using Secrets in Django

### How Doppler Injects Secrets

When you run Django with `doppler run --`, Doppler:
1. Fetches secrets from cloud
2. Injects them as environment variables
3. Django's `python-decouple` reads from environment variables

### Django Settings Configuration

Your `settings.py` already uses `python-decouple` to read database credentials:

```python
from decouple import config

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME', default='StockStar Authentication'),
        'USER': config('DB_USER', default='stockstar_auth_user'),
        'PASSWORD': config('DB_PASSWORD'),  # ← From Doppler
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='24001'),
    },
    'fyers': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_FYERS_NAME', default='StockStar FYERS Auth'),
        'USER': config('DB_FYERS_USER', default='stockstar_fyers_user'),
        'PASSWORD': config('DB_FYERS_PASSWORD'),  # ← From Doppler
        'HOST': config('DB_FYERS_HOST', default='localhost'),
        'PORT': config('DB_FYERS_PORT', default='24002'),
    },
    'fyers_historical': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_FYERS_HISTORICAL_NAME', default='StockStar FYERS Historical'),
        'USER': config('DB_FYERS_HISTORICAL_USER', default='stockstar_historical_user'),
        'PASSWORD': config('DB_FYERS_HISTORICAL_PASSWORD'),  # ← From Doppler
        'HOST': config('DB_FYERS_HISTORICAL_HOST', default='localhost'),
        'PORT': config('DB_FYERS_HISTORICAL_PORT', default='24003'),
    }
}
```

### Running Django with Doppler

**Always use `doppler run --` when running Django**:

```bash
# Start development server
doppler run -- python manage.py runserver

# Run migrations
doppler run -- python manage.py migrate

# Create superuser
doppler run -- python manage.py createsuperuser

# Open Django shell
doppler run -- python manage.py shell

# Run tests
doppler run -- python manage.py test
```

### Verify Secrets Are Injected

```bash
# Check that environment variables are set
doppler run -- bash -c 'echo $DB_PASSWORD'
doppler run -- bash -c 'echo $DB_FYERS_PASSWORD'
doppler run -- bash -c 'echo $DB_FYERS_HISTORICAL_PASSWORD'
```

---

## Environment Variables

### All Database-Related Environment Variables

| Variable | Default Value | Required | Description |
|----------|---------------|----------|-------------|
| `DB_PASSWORD` | - | ✅ Yes | Authentication DB password |
| `DB_FYERS_PASSWORD` | - | ✅ Yes | FYERS Auth DB password |
| `DB_FYERS_HISTORICAL_PASSWORD` | - | ✅ Yes | FYERS Historical DB password |
| `DB_NAME` | `StockStar Authentication` | ❌ No | Authentication DB name |
| `DB_USER` | `stockstar_auth_user` | ❌ No | Authentication DB user |
| `DB_HOST` | `localhost` | ❌ No | Authentication DB host |
| `DB_PORT` | `24001` | ❌ No | Authentication DB port |
| `DB_FYERS_NAME` | `StockStar FYERS Auth` | ❌ No | FYERS Auth DB name |
| `DB_FYERS_USER` | `stockstar_fyers_user` | ❌ No | FYERS Auth DB user |
| `DB_FYERS_HOST` | `localhost` | ❌ No | FYERS Auth DB host |
| `DB_FYERS_PORT` | `24002` | ❌ No | FYERS Auth DB port |
| `DB_FYERS_HISTORICAL_NAME` | `StockStar FYERS Historical` | ❌ No | FYERS Historical DB name |
| `DB_FYERS_HISTORICAL_USER` | `stockstar_historical_user` | ❌ No | FYERS Historical DB user |
| `DB_FYERS_HISTORICAL_HOST` | `localhost` | ❌ No | FYERS Historical DB host |
| `DB_FYERS_HISTORICAL_PORT` | `24003` | ❌ No | FYERS Historical DB port |

### Other Secrets Already in Doppler

| Variable | Purpose |
|----------|---------|
| `BREVO_API_KEY` | Email service API key |
| `BREVO_SENDER_EMAIL` | Email sender address |
| `BREVO_SENDER_NAME` | Email sender name |
| `DOPPLER_CONFIG` | Doppler environment (dev) |
| `DOPPLER_ENVIRONMENT` | Doppler environment |
| `DOPPLER_PROJECT` | Doppler project name |

---

## Security Best Practices

### ✅ DO

1. **Always use Doppler** for sensitive credentials:
   ```bash
   doppler run -- python manage.py runserver
   ```

2. **Rotate passwords regularly** (e.g., every 90 days):
   ```bash
   # Generate new strong password
   openssl rand -base64 32

   # Update in PostgreSQL
   sudo -u postgres psql -p 24001 -c "ALTER USER stockstar_auth_user WITH PASSWORD 'new_password';"

   # Update in Doppler
   doppler secrets set DB_PASSWORD="new_password"
   ```

3. **Use different passwords** for each database

4. **Use different passwords** for each environment (dev/staging/prod):
   ```bash
   # Switch to production config
   doppler setup --config prd

   # Set production password (different from dev)
   doppler secrets set DB_PASSWORD="production_password_here"
   ```

5. **Review Doppler audit logs** regularly:
   - Go to https://dashboard.doppler.com/
   - Navigate to Activity Log
   - Review who accessed/modified secrets

### ❌ DON'T

1. **Don't commit passwords** to Git:
   ```gitignore
   # Ensure .env files are in .gitignore
   .env
   .env.*
   !.env.example
   ```

2. **Don't share passwords** via email, Slack, or other insecure channels

3. **Don't use the same password** across environments

4. **Don't store passwords** in code comments or documentation

5. **Don't run Django without Doppler**:
   ```bash
   # ❌ Wrong - passwords not available
   python manage.py runserver

   # ✅ Correct - Doppler injects passwords
   doppler run -- python manage.py runserver
   ```

---

## Troubleshooting

### Issue: "django.core.exceptions.ImproperlyConfigured: Set the DB_PASSWORD environment variable"

**Cause**: Running Django without Doppler

**Solution**:
```bash
# Always use doppler run
doppler run -- python manage.py runserver
```

---

### Issue: "FATAL: password authentication failed for user"

**Cause**: Password mismatch between Doppler and PostgreSQL

**Solution**:
```bash
# Check what password Doppler has
doppler secrets get DB_PASSWORD --plain

# Update PostgreSQL password to match
sudo -u postgres psql -p 24001 -c "ALTER USER stockstar_auth_user WITH PASSWORD '<password_from_doppler>';"

# Or update Doppler to match PostgreSQL
doppler secrets set DB_PASSWORD="<password_from_postgresql>"
```

---

### Issue: "doppler: command not found"

**Cause**: Doppler CLI not installed

**Solution**:
```bash
# Install Doppler CLI
curl -Ls https://cli.doppler.com/install.sh | sh

# Verify installation
doppler --version
```

---

### Issue: "Not authenticated to Doppler"

**Cause**: Not logged into Doppler CLI

**Solution**:
```bash
# Login to Doppler
doppler login

# Verify authentication
doppler me
```

---

### Issue: "Project not configured"

**Cause**: Doppler not set up in project directory

**Solution**:
```bash
# Navigate to project directory
cd "/home/stockstar/Desktop/StockstarCapital  TrialVersion/Backend"

# Setup Doppler
doppler setup --project stockstarcapital --config dev

# Verify setup
doppler setup --no-interactive
```

---

### Issue: Environment variable not updating

**Cause**: Cached values or not using `doppler run`

**Solution**:
```bash
# Force refresh from Doppler
doppler run --no-cache -- python manage.py runserver

# Verify variable value
doppler run -- bash -c 'echo $DB_PASSWORD'
```

---

## Additional Information

### Viewing Full Secret Configuration

```bash
# Download all secrets as .env format (for backup)
doppler secrets download --no-file --format env > backup.env

# ⚠️ Don't commit backup.env to Git!
```

### Switching Between Environments

```bash
# Development
doppler setup --config dev
doppler run -- python manage.py runserver

# Staging
doppler setup --config stg
doppler run -- python manage.py runserver

# Production
doppler setup --config prd
doppler run -- python manage.py runserver
```

### Service Tokens (for CI/CD)

For automated deployments, use Doppler service tokens:

1. Go to https://dashboard.doppler.com/
2. Navigate to your project → Tokens
3. Generate a service token
4. Use in CI/CD:

```bash
# In GitHub Actions, GitLab CI, etc.
DOPPLER_TOKEN=dp.st.xxxx doppler run -- python manage.py migrate
```

---

## Related Documentation

- **DOPPLER_MIGRATION_GUIDE.md** - Complete Doppler setup guide
- **DATABASE_SETUP.md** - Database architecture and configuration
- **CHANGES_LOG.md** - History of all changes including Doppler setup

---

## Summary

✅ **Database passwords are stored securely in Doppler**
✅ **No passwords in code or .env files**
✅ **Always use `doppler run --` when running Django**
✅ **Rotate passwords regularly for security**
✅ **Use different passwords per environment**

---

**Last Updated**: 2025-12-21
**Doppler Project**: `stockstarcapital`
**Environment**: `dev`
