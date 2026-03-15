# StockstarCapital Backend

**Version**: Trial Version
**Framework**: Django 4.2.7
**Database**: PostgreSQL 18.1 (Multi-Database Architecture)
**Python**: 3.13
**Status**: ✅ Development Ready

---

## Overview

StockstarCapital Backend is a Django-based API server for a stock trading platform with FYERS broker integration. The backend implements a sophisticated multi-database PostgreSQL architecture for optimal performance, security, and scalability.

### Key Features

- ✅ Email-based user authentication with OTP verification
- ✅ FYERS broker API integration
- ✅ Historical market data management
- ✅ Multi-database architecture for data separation
- ✅ Secure secrets management with Doppler
- ✅ Comprehensive security audit trails
- ✅ RESTful API with Django REST Framework

---

## Quick Start

### Prerequisites

- Python 3.13+
- PostgreSQL 18+
- Doppler CLI (for secrets management)
- Git

### Installation

```bash
# 1. Clone the repository
cd "/home/stockstar/Desktop/StockstarCapital  TrialVersion/Backend"

# 2. Install dependencies
pip install -r requirements.txt

# 3. Verify Doppler is configured
doppler secrets

# 4. Verify database connectivity
doppler run -- python manage.py check

# 5. Create a superuser
doppler run -- python manage.py createsuperuser

# 6. Start the development server
doppler run -- python manage.py runserver
```

### Access Points

- **API Server**: http://localhost:8000/
- **Admin Panel**: http://localhost:8000/admin/
- **API Documentation**: http://localhost:8000/api/

---

## Technology Stack

### Core Framework
- **Django 4.2.7** - Web framework
- **Django REST Framework 3.14.0** - API development
- **python-decouple 3.8** - Configuration management

### Database
- **PostgreSQL 18.1** - Multi-database setup
- **psycopg2-binary 2.9.11** - PostgreSQL adapter

### Email & Communication
- **Brevo (Sendinblue) API** - Transactional emails
- **sib-api-v3-sdk 7.6.0** - Brevo Python SDK

### Security & Secrets
- **Doppler** - Secrets management platform
- **Django Auth System** - User authentication
- **OTP Verification** - Email-based verification

### Other
- **django-cors-headers 4.3.1** - CORS handling
- **Ray 2.9.0** - Distributed computing
- **requests 2.31.0** - HTTP library

---

## Architecture

### Multi-Database Setup

StockstarCapital uses three separate PostgreSQL databases:

```
┌─────────────────────────────────────────────────────────┐
│             StockstarCapital Backend                     │
│                  (Django 4.2.7)                          │
└────────┬────────────────┬────────────────┬──────────────┘
         │                │                │
    ┌────▼─────┐    ┌────▼─────┐    ┌────▼─────┐
    │Database 1│    │Database 2│    │Database 3│
    │   Auth   │    │  FYERS   │    │Historical│
    │Port 24001│    │Port 24002│    │Port 24003│
    └──────────┘    └──────────┘    └──────────┘
```

#### Database 1: Authentication (Port 24001)
- **Purpose**: User accounts, authentication, security
- **Tables**: 13 tables
- **Key Models**: User, OTPVerification, LoginAttempt, PasswordResetLog

#### Database 2: FYERS Auth (Port 24002)
- **Purpose**: FYERS broker authentication
- **Tables**: 3 tables
- **Key Models**: FyersToken, FyersProfile

#### Database 3: FYERS Historical (Port 24003)
- **Purpose**: Market data and caching
- **Tables**: 6 tables
- **Key Models**: Exchange, Instrument, Symbol, HistoricalDataRequest, HistoricalDataCache

**Benefits**:
- 🔒 Enhanced security through database isolation
- ⚡ Better performance through separation of concerns
- 📈 Easier scaling of individual components
- 🎯 Clear data boundaries

---

## Project Structure

```
Backend/
├── stockstar_backend/          # Django project configuration
│   ├── settings.py            # Main settings (multi-DB config)
│   ├── urls.py                # URL routing
│   ├── routers.py             # Database router
│   └── wsgi.py / asgi.py      # Server gateways
│
├── stockstarauthversionone/    # Authentication app
│   ├── models.py              # User, OTP, LoginAttempt, PasswordResetLog
│   ├── views.py               # API endpoints (916 lines)
│   ├── serializers.py         # Data validation
│   ├── utils.py               # Helper functions
│   └── migrations/            # Database migrations
│
├── fyers_auth/                 # FYERS authentication app
│   ├── models.py              # FyersToken, FyersProfile
│   ├── views.py               # FYERS auth endpoints
│   ├── serializers.py         # Data validation
│   └── migrations/            # Database migrations
│
├── fyers_historical_data/      # Historical data app
│   ├── models.py              # Exchange, Instrument, Symbol, etc.
│   ├── views.py               # Data fetching endpoints
│   ├── serializers.py         # Data validation
│   ├── services/              # Business logic
│   └── migrations/            # Database migrations
│
├── tests/                      # Test scripts
│   ├── test_brevo_simple.py   # Email testing
│   └── README.md              # Test documentation
│
├── changes made/               # Change tracking
│   ├── DOPPLER_MIGRATION_GUIDE.md
│   └── DOPPLER_DATABASE_SECRETS.md
│
├── manage.py                   # Django management CLI
├── requirements.txt            # Python dependencies
├── docker-compose.yml          # Docker setup (optional)
├── setup_databases.sh          # Database creation script
│
└── Documentation:
    ├── README.md               # This file
    ├── CHANGES_LOG.md          # Complete change history
    ├── DATABASE_SETUP.md       # Database architecture guide
    ├── DATABASE_SCHEMA.md      # Detailed schema reference
    └── DATABASE_MIGRATION_NOTES.md  # Technical migration notes
```

---

## Documentation

### Complete Documentation Set

1. **README.md** (this file) - Project overview and quick start
2. **CHANGES_LOG.md** - Complete change history with commands and outputs
3. **DATABASE_SETUP.md** - Database architecture and setup guide
4. **DATABASE_SCHEMA.md** - Detailed schema reference for all tables
5. **DATABASE_MIGRATION_NOTES.md** - Technical notes on multi-database migrations
6. **changes made/DOPPLER_MIGRATION_GUIDE.md** - Doppler setup guide
7. **changes made/DOPPLER_DATABASE_SECRETS.md** - Database credentials management
8. **tests/README.md** - Testing documentation

---

## Running the Application

### Always Use Doppler

**Important**: Always run Django commands with `doppler run --` to inject database credentials and secrets.

```bash
# Start development server
doppler run -- python manage.py runserver

# Run migrations
doppler run -- python manage.py migrate

# Create superuser
doppler run -- python manage.py createsuperuser

# Django shell
doppler run -- python manage.py shell

# Run tests
doppler run -- python manage.py test
```

---

## Database Management

### Connecting to Databases

```bash
# Database 1: Authentication (Port 24001)
doppler run -- bash -c 'PGPASSWORD="$DB_PASSWORD" psql -h localhost -p 24001 -U stockstar_auth_user -d "StockStar Authentication"'

# Database 2: FYERS Auth (Port 24002)
doppler run -- bash -c 'PGPASSWORD="$DB_FYERS_PASSWORD" psql -h localhost -p 24002 -U stockstar_fyers_user -d "StockStar FYERS Auth"'

# Database 3: FYERS Historical (Port 24003)
doppler run -- bash -c 'PGPASSWORD="$DB_FYERS_HISTORICAL_PASSWORD" psql -h localhost -p 24003 -U stockstar_historical_user -d "StockStar FYERS Historical"'
```

### Running Migrations

```bash
# Migrate all databases
doppler run -- python manage.py migrate

# Migrate specific database
doppler run -- python manage.py migrate --database=default
doppler run -- python manage.py migrate --database=fyers
doppler run -- python manage.py migrate --database=fyers_historical
```

For complete database documentation, see **DATABASE_SETUP.md**.

---

## Troubleshooting

### Common Issues

**Issue**: "FATAL: password authentication failed"
```bash
# Solution: Ensure using doppler run
doppler run -- python manage.py runserver
```

**Issue**: "django.db.utils.OperationalError: could not connect"
```bash
# Solution: Check PostgreSQL clusters are running
pg_lsclusters
```

**Issue**: "relation does not exist"
```bash
# Solution: Run migrations
doppler run -- python manage.py migrate
```

**Issue**: "doppler: command not found"
```bash
# Solution: Install Doppler CLI
curl -Ls https://cli.doppler.com/install.sh | sh
```

For more troubleshooting, see **DATABASE_SETUP.md**.

---

## Changelog

### 2025-12-21 - Database Infrastructure Setup
- ✅ Created multi-database PostgreSQL architecture
- ✅ Set up 3 databases on ports 24001, 24002, 24003
- ✅ Applied all Django migrations (22 tables created)
- ✅ Configured Doppler for database credentials
- ✅ Documented complete database schema
- ✅ Created comprehensive documentation

### 2025-12-17 - Doppler Integration
- ✅ Installed Doppler CLI
- ✅ Configured Brevo email secrets
- ✅ Created test scripts for email verification
- ✅ Created Doppler migration guide

---

**Last Updated**: 2025-12-21
**Status**: ✅ Production Ready
**Version**: Trial Version
