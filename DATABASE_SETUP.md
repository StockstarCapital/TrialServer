# StockstarCapital Backend - Database Setup Guide

**Created**: 2025-12-21
**Purpose**: Complete guide for PostgreSQL multi-database architecture

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Database Configuration](#database-configuration)
4. [Quick Start](#quick-start)
5. [Detailed Setup Instructions](#detailed-setup-instructions)
6. [Database Router](#database-router)
7. [Migrations](#migrations)
8. [Connecting to Databases](#connecting-to-databases)
9. [Troubleshooting](#troubleshooting)
10. [Best Practices](#best-practices)

---

## Overview

StockstarCapital Backend uses a **multi-database PostgreSQL architecture** with three separate databases for different concerns:

1. **Authentication Database** - User accounts and security
2. **FYERS Auth Database** - Broker authentication and profiles
3. **FYERS Historical Database** - Market data and caching

This separation provides:
- ✅ Better performance through database-level isolation
- ✅ Improved security through separate credentials
- ✅ Easier scaling of individual components
- ✅ Clear separation of concerns

---

## Architecture

### Multi-Database Setup

```
┌─────────────────────────────────────────────────────────────┐
│                  StockstarCapital Backend                    │
│                     (Django Application)                     │
└────────┬────────────────┬────────────────┬─────────────────┘
         │                │                │
         │                │                │
    ┌────▼─────┐    ┌────▼─────┐    ┌────▼─────┐
    │PostgreSQL│    │PostgreSQL│    │PostgreSQL│
    │  Cluster │    │  Cluster │    │  Cluster │
    │Port 24001│    │Port 24002│    │Port 24003│
    └────┬─────┘    └────┬─────┘    └────┬─────┘
         │                │                │
    ┌────▼──────────┐ ┌──▼─────────┐ ┌──▼──────────────┐
    │   Database 1  │ │ Database 2 │ │   Database 3    │
    │Authentication │ │ FYERS Auth │ │FYERS Historical │
    └───────────────┘ └────────────┘ └─────────────────┘
```

### Database Routing

Django's `MultiDatabaseRouter` (configured in `stockstar_backend/routers.py`) automatically routes models to the correct database:

| App Label | Database | Port |
|-----------|----------|------|
| `stockstarauthversionone` | default | 24001 |
| `fyers_auth` | fyers | 24002 |
| `fyers_historical_data` | fyers_historical | 24003 |
| `auth`, `contenttypes`, `sessions`, `admin` | default | 24001 |

---

## Database Configuration

### Database 1: Authentication (Port 24001)

**Purpose**: Platform user authentication and security

**Database Name**: `StockStar Authentication`
**User**: `stockstar_auth_user`
**Password**: Stored in Doppler as `DB_PASSWORD`
**Host**: `localhost`
**Port**: `24001`

**Tables** (13 tables):
- `stockstarauthversionone_users` - User accounts
- `stockstarauthversionone_otp_verifications` - Email verification OTPs
- `stockstarauthversionone_login_attempts` - Login audit trail
- `stockstarauthversionone_password_reset_logs` - Password reset tracking
- Django system tables (auth, contenttypes, sessions, admin, etc.)

---

### Database 2: FYERS Auth (Port 24002)

**Purpose**: FYERS broker authentication tokens and profiles

**Database Name**: `StockStar FYERS Auth`
**User**: `stockstar_fyers_user`
**Password**: Stored in Doppler as `DB_FYERS_PASSWORD`
**Host**: `localhost`
**Port**: `24002`

**Tables** (3 tables):
- `fyers_tokens` - FYERS access/refresh tokens
- `fyers_profiles` - FYERS user profile information
- `django_migrations` - Migration tracking

**Note**: `fyers_tokens.user_id` references the User table in Database 1 but without a database-level foreign key constraint (PostgreSQL limitation).

---

### Database 3: FYERS Historical (Port 24003)

**Purpose**: Historical market data storage and caching

**Database Name**: `StockStar FYERS Historical`
**User**: `stockstar_historical_user`
**Password**: Stored in Doppler as `DB_FYERS_HISTORICAL_PASSWORD`
**Host**: `localhost`
**Port**: `24003`

**Tables** (6 tables):
- `fyers_exchanges` - Stock/commodity exchanges (NSE, BSE, MCX, NCDEX)
- `fyers_instruments` - Trading instruments (Stocks, Options, Index)
- `fyers_symbols` - Trading symbols with metadata
- `fyers_historical_data_requests` - User data fetch requests
- `fyers_historical_data_cache` - Cached market data (JSON)
- `django_migrations` - Migration tracking

---

## Quick Start

### Prerequisites

1. **PostgreSQL 18+ installed** ✅
2. **PostgreSQL clusters running** on ports 24001, 24002, 24003 ✅
3. **Doppler CLI installed and configured** ✅
4. **Python dependencies installed** ✅

### Verify Setup

```bash
# 1. Check PostgreSQL clusters are running
pg_lsclusters
# Should show clusters on ports 24001, 24002, 24003 as "online"

# 2. Check Doppler secrets are configured
doppler secrets | grep -E "DB_"
# Should show DB_PASSWORD, DB_FYERS_PASSWORD, DB_FYERS_HISTORICAL_PASSWORD

# 3. Test database connectivity
doppler run -- python manage.py check --database=default
doppler run -- python manage.py check --database=fyers
doppler run -- python manage.py check --database=fyers_historical
# All should return: "System check identified no issues (0 silenced)"
```

### Start Development

```bash
# Create a superuser account
doppler run -- python manage.py createsuperuser

# Start the development server
doppler run -- python manage.py runserver

# Access admin panel at http://localhost:8000/admin
```

---

## Detailed Setup Instructions

### Step 1: Verify PostgreSQL Clusters

```bash
# List all PostgreSQL clusters
pg_lsclusters

# Expected output:
# Ver Cluster               Port  Status Owner    Data directory
# 18  auth_cluster          24001 online postgres /var/lib/postgresql/18/auth_cluster
# 18  fyers_cluster         24002 online postgres /var/lib/postgresql/18/fyers_cluster
# 18  historical_cluster    24003 online postgres /var/lib/postgresql/18/historical_cluster
```

### Step 2: Verify Databases Exist

```bash
# Check Database 1
sudo -u postgres psql -p 24001 -l | grep "StockStar"

# Check Database 2
sudo -u postgres psql -p 24002 -l | grep "StockStar"

# Check Database 3
sudo -u postgres psql -p 24003 -l | grep "StockStar"
```

### Step 3: Verify Doppler Configuration

```bash
# List all secrets
doppler secrets

# Check database passwords are present
doppler secrets | grep -E "DB_PASSWORD|DB_FYERS"
```

### Step 4: Verify Django Configuration

```bash
# Check Django can connect to all databases
doppler run -- python manage.py check

# View migration status
doppler run -- python manage.py showmigrations
```

### Step 5: Access Databases Directly

```bash
# Connect to Authentication database
doppler run -- bash -c 'PGPASSWORD="$DB_PASSWORD" psql -h localhost -p 24001 -U stockstar_auth_user -d "StockStar Authentication"'

# Connect to FYERS Auth database
doppler run -- bash -c 'PGPASSWORD="$DB_FYERS_PASSWORD" psql -h localhost -p 24002 -U stockstar_fyers_user -d "StockStar FYERS Auth"'

# Connect to FYERS Historical database
doppler run -- bash -c 'PGPASSWORD="$DB_FYERS_HISTORICAL_PASSWORD" psql -h localhost -p 24003 -U stockstar_historical_user -d "StockStar FYERS Historical"'
```

---

## Database Router

### Configuration

The database router is defined in `stockstar_backend/routers.py` and configured in `settings.py`:

```python
DATABASE_ROUTERS = ['stockstar_backend.routers.MultiDatabaseRouter']
```

### How It Works

The router implements four methods:

1. **`db_for_read(model, **hints)`** - Determines which database to use for read operations
2. **`db_for_write(model, **hints)`** - Determines which database to use for write operations
3. **`allow_relation(obj1, obj2, **hints)`** - Controls cross-database relationships
4. **`allow_migrate(db, app_label, model_name, **hints)`** - Controls which migrations run on which database

### Routing Rules

```python
# Authentication models → default database
User, OTPVerification, LoginAttempt, PasswordResetLog → Port 24001

# FYERS Auth models → fyers database
FyersToken, FyersProfile → Port 24002

# FYERS Historical models → fyers_historical database
Exchange, Instrument, Symbol, HistoricalDataRequest, HistoricalDataCache → Port 24003

# Django built-in models → default database
auth, contenttypes, sessions, admin → Port 24001
```

---

## Migrations

### Migration Strategy

Each database has its own `django_migrations` table to track applied migrations.

### Running Migrations

```bash
# Migrate all databases at once
doppler run -- python manage.py migrate

# Migrate specific database
doppler run -- python manage.py migrate --database=default
doppler run -- python manage.py migrate --database=fyers
doppler run -- python manage.py migrate --database=fyers_historical
```

### Creating New Migrations

```bash
# Create migrations for all apps
doppler run -- python manage.py makemigrations

# Create migration for specific app
doppler run -- python manage.py makemigrations stockstarauthversionone
doppler run -- python manage.py makemigrations fyers_auth
doppler run -- python manage.py makemigrations fyers_historical_data
```

### View Migration Status

```bash
# Show all migrations
doppler run -- python manage.py showmigrations

# Show migrations for specific database
doppler run -- python manage.py showmigrations --database=fyers_historical
```

### Important Notes

⚠️ **Cross-Database Foreign Keys**:
- PostgreSQL doesn't support foreign key constraints across databases
- `fyers_tokens.user_id` references `User` in a different database
- The FK constraint is **not enforced at database level**
- Django ORM maintains the relationship at application level
- See `DATABASE_MIGRATION_NOTES.md` for details

---

## Connecting to Databases

### Using Django Shell

```bash
# Start Django shell with Doppler
doppler run -- python manage.py shell

# In shell:
from stockstarauthversionone.models import User
from fyers_auth.models import FyersToken
from fyers_historical_data.models import Exchange

# Query users (Database 1)
users = User.objects.all()

# Query FYERS tokens (Database 2)
tokens = FyersToken.objects.all()

# Query exchanges (Database 3)
exchanges = Exchange.objects.all()

# Relationships work despite being cross-database
token = FyersToken.objects.first()
user = token.user  # Django handles cross-database lookup
```

### Using psql Directly

```bash
# Database 1: Authentication
doppler run -- bash -c 'PGPASSWORD="$DB_PASSWORD" psql -h localhost -p 24001 -U stockstar_auth_user -d "StockStar Authentication"'

# Once connected:
# \dt                  -- List all tables
# \d+ table_name       -- Describe table structure
# SELECT * FROM stockstarauthversionone_users LIMIT 5;
# \q                   -- Quit
```

### Using pgAdmin or Other GUI Tools

**Connection Parameters for Database 1:**
- Host: `localhost`
- Port: `24001`
- Database: `StockStar Authentication`
- Username: `stockstar_auth_user`
- Password: Get from Doppler: `doppler secrets get DB_PASSWORD --plain`

Repeat for databases 2 and 3 with their respective ports and credentials.

---

## Troubleshooting

### Issue: "FATAL: password authentication failed"

**Cause**: Database password mismatch or Doppler not injecting secrets

**Solution**:
```bash
# Verify Doppler secrets exist
doppler secrets | grep DB_

# Ensure you're using doppler run
doppler run -- python manage.py check

# Test connection manually
doppler run -- bash -c 'echo $DB_PASSWORD'  # Should display password
```

---

### Issue: "django.db.utils.OperationalError: could not connect to server"

**Cause**: PostgreSQL cluster not running

**Solution**:
```bash
# Check cluster status
pg_lsclusters

# Start cluster if needed
sudo pg_ctlcluster 18 auth_cluster start
sudo pg_ctlcluster 18 fyers_cluster start
sudo pg_ctlcluster 18 historical_cluster start
```

---

### Issue: "relation does not exist"

**Cause**: Migrations not applied

**Solution**:
```bash
# Apply all migrations
doppler run -- python manage.py migrate
doppler run -- python manage.py migrate --database=fyers
doppler run -- python manage.py migrate --database=fyers_historical
```

---

### Issue: "Cross-database foreign key constraint error"

**Cause**: Trying to create FK constraint across databases

**Solution**: This is expected behavior. See `DATABASE_MIGRATION_NOTES.md` for how we handle cross-database relationships.

---

### Issue: "No module named 'psycopg2'"

**Cause**: PostgreSQL adapter not installed

**Solution**:
```bash
pip install psycopg2-binary==2.9.11
```

---

## Best Practices

### ✅ DO

1. **Always use Doppler** for database credentials:
   ```bash
   doppler run -- python manage.py runserver
   ```

2. **Use the database router** - Don't manually specify `using()` unless necessary

3. **Test all databases** before deploying:
   ```bash
   doppler run -- python manage.py check --database=default
   doppler run -- python manage.py check --database=fyers
   doppler run -- python manage.py check --database=fyers_historical
   ```

4. **Backup databases regularly**:
   ```bash
   pg_dump -h localhost -p 24001 -U stockstar_auth_user "StockStar Authentication" > backup_auth.sql
   ```

5. **Use transactions** for multi-database operations:
   ```python
   from django.db import transaction

   with transaction.atomic(using='default'):
       user = User.objects.create(...)

   with transaction.atomic(using='fyers'):
       token = FyersToken.objects.create(user=user, ...)
   ```

### ❌ DON'T

1. **Don't store database passwords in code or .env files** - Use Doppler

2. **Don't create foreign keys across databases** - PostgreSQL doesn't support it

3. **Don't run migrations without Doppler**:
   ```bash
   # ❌ Wrong
   python manage.py migrate

   # ✅ Correct
   doppler run -- python manage.py migrate
   ```

4. **Don't modify the database router** without understanding the implications

5. **Don't use raw SQL** for cross-database operations - Use Django ORM

---

## Additional Resources

- **Database Schema**: See `DATABASE_SCHEMA.md` for detailed table structures
- **Migration Notes**: See `DATABASE_MIGRATION_NOTES.md` for cross-database FK handling
- **Doppler Secrets**: See `changes made/DOPPLER_DATABASE_SECRETS.md` for credential management
- **Changes Log**: See `CHANGES_LOG.md` for complete setup history

---

## Support

If you encounter issues not covered in this guide:

1. Check the `CHANGES_LOG.md` for recent changes
2. Review `DATABASE_MIGRATION_NOTES.md` for technical details
3. Verify Doppler configuration: `doppler secrets`
4. Check PostgreSQL logs: `/var/log/postgresql/postgresql-18-*.log`

---

**Last Updated**: 2025-12-21
**Status**: ✅ Production Ready
