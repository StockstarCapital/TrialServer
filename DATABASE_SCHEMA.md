# StockstarCapital Backend - Database Schema Reference

**Created**: 2025-12-21
**Purpose**: Comprehensive database schema documentation

---

## Table of Contents

1. [Overview](#overview)
2. [Database 1: Authentication](#database-1-authentication-port-24001)
3. [Database 2: FYERS Auth](#database-2-fyers-auth-port-24002)
4. [Database 3: FYERS Historical](#database-3-fyers-historical-port-24003)
5. [Indexes](#indexes)
6. [Constraints](#constraints)
7. [Relationships](#relationships)

---

## Overview

This document provides detailed schema information for all tables across the three PostgreSQL databases used by StockstarCapital Backend.

**Total Tables**: 22 tables
- Database 1 (Authentication): 13 tables
- Database 2 (FYERS Auth): 3 tables
- Database 3 (FYERS Historical): 6 tables

---

## Database 1: Authentication (Port 24001)

**Database Name**: `StockStar Authentication`
**Port**: 24001
**Purpose**: User authentication and security

### Table: `stockstarauthversionone_users`

**Purpose**: Core user accounts with email-based authentication

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | bigint | NO | AUTO | Primary key |
| `email` | varchar(255) | NO | - | Unique email (USERNAME_FIELD) |
| `password` | varchar(128) | NO | - | Hashed password |
| `user_name` | varchar(100) | NO | - | First name |
| `user_middle_name` | varchar(100) | YES | NULL | Middle name (optional) |
| `user_surname` | varchar(100) | NO | - | Last name |
| `user_country_origin` | varchar(100) | NO | - | Country of origin |
| `user_contact_number` | varchar(20) | NO | - | Phone number |
| `is_active` | boolean | NO | false | Account active status |
| `is_staff` | boolean | NO | false | Staff/admin access |
| `is_verified` | boolean | NO | false | Email verified status |
| `is_superuser` | boolean | NO | false | Superuser privileges |
| `date_joined` | timestamp with time zone | NO | NOW() | Account creation date |
| `last_login` | timestamp with time zone | YES | NULL | Last login timestamp |
| `updated_at` | timestamp with time zone | NO | NOW() | Last update timestamp |

**Indexes**:
- PRIMARY KEY on `id`
- UNIQUE INDEX on `email`
- INDEX on `email` (B-tree)
- INDEX on (`is_active`, `is_verified`) (composite)

**Relationships**:
- One-to-Many with `stockstarauthversionone_otp_verifications`
- One-to-Many with `stockstarauthversionone_password_reset_logs`
- Many-to-Many with `auth_group` (via `stockstarauthversionone_users_groups`)
- Many-to-Many with `auth_permission` (via `stockstarauthversionone_users_user_permissions`)
- One-to-Many with `fyers_tokens` (cross-database, no FK constraint)

---

### Table: `stockstarauthversionone_otp_verifications`

**Purpose**: Email verification and password reset OTP codes

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | bigint | NO | AUTO | Primary key |
| `user_id` | bigint | NO | - | Foreign key to User |
| `otp_code` | varchar(6) | NO | - | 6-digit OTP code |
| `created_at` | timestamp with time zone | NO | NOW() | OTP creation time |
| `expires_at` | timestamp with time zone | NO | - | OTP expiration (auto-calculated) |
| `is_used` | boolean | NO | false | Whether OTP was used |
| `verification_type` | varchar(20) | NO | 'signup' | 'signup' or 'password_reset' |
| `ip_address` | inet | YES | NULL | Requestor IP address |
| `used_at` | timestamp with time zone | YES | NULL | When OTP was used |

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on (`user_id`, `otp_code`, `is_used`) (composite)
- INDEX on `expires_at`
- INDEX on (`user_id`, `verification_type`, `is_used`) (composite)

**Constraints**:
- FOREIGN KEY `user_id` → `stockstarauthversionone_users(id)` ON DELETE CASCADE
- CHECK `verification_type` IN ('signup', 'password_reset')

---

### Table: `stockstarauthversionone_login_attempts`

**Purpose**: Security audit trail for login attempts

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | bigint | NO | AUTO | Primary key |
| `email` | varchar(254) | NO | - | Email used in login attempt |
| `ip_address` | inet | YES | NULL | Source IP address |
| `user_agent` | text | YES | NULL | Browser/client user agent |
| `attempted_at` | timestamp with time zone | NO | NOW() | Timestamp of attempt |
| `success` | boolean | NO | false | Whether login succeeded |
| `failure_reason` | varchar(255) | YES | NULL | Reason for failure |

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on (`email`, `attempted_at`) (composite)
- INDEX on (`ip_address`, `attempted_at`) (composite)

**Use Cases**:
- Identify brute force attacks
- Monitor suspicious login patterns
- Audit trail for security investigations

---

### Table: `stockstarauthversionone_password_reset_logs`

**Purpose**: Audit trail for password reset requests

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | bigint | NO | AUTO | Primary key |
| `user_id` | bigint | NO | - | Foreign key to User |
| `ip_address` | inet | YES | NULL | Source IP address |
| `user_agent` | text | YES | NULL | Browser/client user agent |
| `requested_at` | timestamp with time zone | NO | NOW() | When reset was requested |
| `completed_at` | timestamp with time zone | YES | NULL | When reset was completed |
| `success` | boolean | NO | false | Whether reset succeeded |

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on (`user_id`, `requested_at`) (composite)
- INDEX on (`success`, `requested_at`) (composite)

**Constraints**:
- FOREIGN KEY `user_id` → `stockstarauthversionone_users(id)` ON DELETE CASCADE

---

### Django System Tables

**Table**: `auth_group` - User groups for permissions
**Table**: `auth_permission` - Available permissions
**Table**: `auth_group_permissions` - Group-permission mapping
**Table**: `django_content_type` - Installed models tracking
**Table**: `django_session` - User session data
**Table**: `django_admin_log` - Admin action audit trail
**Table**: `django_migrations` - Applied migrations tracking

---

## Database 2: FYERS Auth (Port 24002)

**Database Name**: `StockStar FYERS Auth`
**Port**: 24002
**Purpose**: FYERS broker authentication

### Table: `fyers_tokens`

**Purpose**: FYERS API access tokens for users

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | bigint | NO | AUTO | Primary key |
| `user_id` | bigint | NO | - | Reference to User (NO FK CONSTRAINT) |
| `client_id` | varchar(255) | NO | - | FYERS client ID |
| `access_token` | text | NO | - | FYERS access token |
| `refresh_token` | text | YES | NULL | FYERS refresh token |
| `created_at` | timestamp with time zone | NO | NOW() | Token creation time |
| `updated_at` | timestamp with time zone | NO | NOW() | Last token update |
| `is_active` | boolean | NO | true | Token active status |

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `user_id`

**Important Note**:
⚠️ `user_id` references `stockstarauthversionone_users(id)` in Database 1, but PostgreSQL doesn't support cross-database foreign keys. The constraint is enforced at the application level by Django ORM, not at the database level.

---

### Table: `fyers_profiles`

**Purpose**: FYERS user profile information

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | bigint | NO | AUTO | Primary key |
| `token_id` | bigint | NO | - | One-to-One with FyersToken |
| `fy_id` | varchar(100) | NO | - | FYERS user ID (unique) |
| `name` | varchar(255) | NO | - | Full name |
| `email` | varchar(255) | YES | NULL | Email address |
| `email_verified` | varchar(1) | NO | 'N' | Email verified ('Y'/'N') |
| `mobile` | varchar(20) | YES | NULL | Mobile number |
| `mobile_verified` | varchar(1) | NO | 'N' | Mobile verified ('Y'/'N') |
| `pan` | varchar(20) | YES | NULL | PAN card number |
| `display_name` | varchar(255) | YES | NULL | Display name |
| `pin_created` | varchar(1) | NO | 'N' | Trading PIN created ('Y'/'N') |
| `created_at` | timestamp with time zone | NO | NOW() | Profile creation time |
| `updated_at` | timestamp with time zone | NO | NOW() | Last profile update |

**Indexes**:
- PRIMARY KEY on `id`
- UNIQUE INDEX on `fy_id`
- UNIQUE INDEX on `token_id`
- LIKE INDEX on `fy_id` (for pattern matching)

**Constraints**:
- FOREIGN KEY `token_id` → `fyers_tokens(id)` ON DELETE CASCADE (OneToOne)
- UNIQUE constraint on `fy_id`
- UNIQUE constraint on `token_id`

---

## Database 3: FYERS Historical (Port 24003)

**Database Name**: `StockStar FYERS Historical`
**Port**: 24003
**Purpose**: Historical market data management

### Table: `fyers_exchanges`

**Purpose**: Stock and commodity exchanges

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | bigint | NO | AUTO | Primary key |
| `code` | varchar(10) | NO | - | Exchange code (NSE, BSE, MCX, NCDEX) |
| `name` | varchar(100) | NO | - | Full exchange name |
| `is_active` | boolean | NO | true | Exchange active status |
| `display_order` | integer | NO | 0 | Display order in UI |
| `created_at` | timestamp with time zone | NO | NOW() | Record creation time |
| `updated_at` | timestamp with time zone | NO | NOW() | Last update time |

**Indexes**:
- PRIMARY KEY on `id`
- UNIQUE INDEX on `code`
- LIKE INDEX on `code` (for pattern matching)

**Example Data**:
- NSE - National Stock Exchange
- BSE - Bombay Stock Exchange
- MCX - Multi Commodity Exchange
- NCDEX - National Commodity & Derivatives Exchange

---

### Table: `fyers_instruments`

**Purpose**: Trading instrument types

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | bigint | NO | AUTO | Primary key |
| `code` | varchar(50) | NO | - | Instrument code |
| `name` | varchar(100) | NO | - | Instrument name |
| `is_active` | boolean | NO | true | Instrument active status |
| `display_order` | integer | NO | 0 | Display order in UI |
| `created_at` | timestamp with time zone | NO | NOW() | Record creation time |
| `updated_at` | timestamp with time zone | NO | NOW() | Last update time |

**Indexes**:
- PRIMARY KEY on `id`
- UNIQUE INDEX on `code`
- LIKE INDEX on `code` (for pattern matching)

**Example Data**:
- EQ - Equity (Stocks)
- OPTIDX - Index Options
- FUTSTK - Stock Futures
- FUTIDX - Index Futures

---

### Table: `fyers_symbols`

**Purpose**: Trading symbols with detailed metadata

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | bigint | NO | AUTO | Primary key |
| `exchange_id` | bigint | NO | - | Foreign key to Exchange |
| `instrument_id` | bigint | NO | - | Foreign key to Instrument |
| `symbol_code` | varchar(50) | NO | - | Symbol code (e.g., RELIANCE) |
| `symbol_name` | varchar(255) | NO | - | Full symbol name |
| `fyers_symbol` | varchar(100) | NO | - | FYERS format symbol (unique) |
| `isin` | varchar(50) | YES | NULL | ISIN code |
| `lot_size` | integer | NO | 1 | Trading lot size |
| `tick_size` | numeric(10,2) | NO | 0.05 | Minimum price movement |
| `is_active` | boolean | NO | true | Symbol active status |
| `created_at` | timestamp with time zone | NO | NOW() | Record creation time |
| `updated_at` | timestamp with time zone | NO | NOW() | Last update time |

**Indexes**:
- PRIMARY KEY on `id`
- UNIQUE INDEX on `fyers_symbol`
- INDEX on (`exchange_id`, `instrument_id`, `is_active`) (composite)
- INDEX on `symbol_code`
- INDEX on `fyers_symbol`
- LIKE INDEX on `fyers_symbol` (for pattern matching)

**Constraints**:
- FOREIGN KEY `exchange_id` → `fyers_exchanges(id)` ON DELETE CASCADE
- FOREIGN KEY `instrument_id` → `fyers_instruments(id)` ON DELETE CASCADE
- UNIQUE constraint on (`exchange_id`, `instrument_id`, `symbol_code`)

---

### Table: `fyers_historical_data_requests`

**Purpose**: User requests for historical data fetching

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | bigint | NO | AUTO | Primary key |
| `user_email` | varchar(254) | NO | - | User's email address |
| `exchange_id` | bigint | NO | - | Foreign key to Exchange |
| `instrument_id` | bigint | NO | - | Foreign key to Instrument |
| `symbol_id` | bigint | NO | - | Foreign key to Symbol |
| `from_date` | date | NO | - | Data start date |
| `to_date` | date | NO | - | Data end date |
| `account_type` | varchar(20) | NO | - | 'round_robin' or 'specific' |
| `fyers_account_id` | integer | YES | NULL | Specific FYERS account ID |
| `status` | varchar(50) | NO | 'pending' | Request status |
| `result_file_path` | varchar(500) | YES | NULL | Path to result CSV file |
| `error_message` | text | YES | NULL | Error details if failed |
| `total_records` | integer | NO | 0 | Number of records fetched |
| `file_size_kb` | integer | NO | 0 | Result file size in KB |
| `processing_time_seconds` | numeric(10,2) | NO | 0 | Processing duration |
| `created_at` | timestamp with time zone | NO | NOW() | Request creation time |
| `processed_at` | timestamp with time zone | YES | NULL | Processing completion time |

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on (`user_email`, `status`) (composite)
- INDEX on (`status`, `created_at`) (composite)
- INDEX on `exchange_id`
- INDEX on `instrument_id`
- INDEX on `symbol_id`

**Constraints**:
- FOREIGN KEY `exchange_id` → `fyers_exchanges(id)` ON DELETE CASCADE
- FOREIGN KEY `instrument_id` → `fyers_instruments(id)` ON DELETE CASCADE
- FOREIGN KEY `symbol_id` → `fyers_symbols(id)` ON DELETE CASCADE
- CHECK `account_type` IN ('round_robin', 'specific')
- CHECK `status` IN ('pending', 'processing', 'completed', 'failed')

---

### Table: `fyers_historical_data_cache`

**Purpose**: Cache for historical data to reduce API calls

| Column | Type | Nullable | Default | Description |
|--------|------|----------|---------|-------------|
| `id` | bigint | NO | AUTO | Primary key |
| `exchange_id` | bigint | NO | - | Foreign key to Exchange |
| `symbol_id` | bigint | NO | - | Foreign key to Symbol |
| `date` | date | NO | - | Data date |
| `data` | jsonb | NO | - | Cached market data (JSON) |
| `cached_at` | timestamp with time zone | NO | NOW() | Cache creation time |
| `expires_at` | timestamp with time zone | NO | - | Cache expiration time |
| `hit_count` | integer | NO | 0 | Number of cache hits |

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `expires_at`
- INDEX on (`symbol_id`, `date`) (composite)
- INDEX on `exchange_id`

**Constraints**:
- FOREIGN KEY `exchange_id` → `fyers_exchanges(id)` ON DELETE CASCADE
- FOREIGN KEY `symbol_id` → `fyers_symbols(id)` ON DELETE CASCADE
- UNIQUE constraint on (`exchange_id`, `symbol_id`, `date`)

**JSON Data Structure** (`data` column):
```json
{
  "open": 2500.50,
  "high": 2550.75,
  "low": 2480.25,
  "close": 2530.00,
  "volume": 1250000,
  "timestamp": "2025-12-21T09:15:00Z"
}
```

---

## Indexes

### Performance Optimization Indexes

**Database 1 - Authentication**:
- Email lookups: `email` (UNIQUE, B-tree)
- Active users: (`is_active`, `is_verified`)
- OTP validation: (`user_id`, `otp_code`, `is_used`)
- Login audits: (`email`, `attempted_at`), (`ip_address`, `attempted_at`)

**Database 2 - FYERS Auth**:
- User tokens: `user_id`
- Profile lookup: `fy_id` (UNIQUE)
- Token-profile relation: `token_id` (UNIQUE)

**Database 3 - FYERS Historical**:
- Symbol lookup: (`exchange_id`, `instrument_id`, `is_active`)
- Cache retrieval: (`symbol_id`, `date`)
- Request filtering: (`user_email`, `status`), (`status`, `created_at`)
- Cache expiration: `expires_at`

---

## Constraints

### Foreign Key Constraints

**Within Same Database** (enforced at DB level):
- ✅ `stockstarauthversionone_otp_verifications.user_id` → `stockstarauthversionone_users.id`
- ✅ `stockstarauthversionone_password_reset_logs.user_id` → `stockstarauthversionone_users.id`
- ✅ `fyers_profiles.token_id` → `fyers_tokens.id`
- ✅ `fyers_symbols.exchange_id` → `fyers_exchanges.id`
- ✅ `fyers_symbols.instrument_id` → `fyers_instruments.id`
- ✅ `fyers_historical_data_requests.exchange_id` → `fyers_exchanges.id`
- ✅ `fyers_historical_data_requests.instrument_id` → `fyers_instruments.id`
- ✅ `fyers_historical_data_requests.symbol_id` → `fyers_symbols.id`
- ✅ `fyers_historical_data_cache.exchange_id` → `fyers_exchanges.id`
- ✅ `fyers_historical_data_cache.symbol_id` → `fyers_symbols.id`

**Cross-Database** (enforced at application level only):
- ⚠️ `fyers_tokens.user_id` → `stockstarauthversionone_users.id` (NO DB CONSTRAINT)

### Unique Constraints

- `stockstarauthversionone_users.email` - One account per email
- `fyers_profiles.fy_id` - One profile per FYERS ID
- `fyers_profiles.token_id` - One profile per token (OneToOne)
- `fyers_exchanges.code` - Unique exchange codes
- `fyers_instruments.code` - Unique instrument codes
- `fyers_symbols.fyers_symbol` - Unique symbol identifiers
- `fyers_symbols(exchange_id, instrument_id, symbol_code)` - Unique combination
- `fyers_historical_data_cache(exchange_id, symbol_id, date)` - One cache per symbol per day

---

## Relationships

### One-to-Many Relationships

```
User (1) → (*) OTPVerification
User (1) → (*) PasswordResetLog
User (1) → (*) FyersToken (cross-database, application-level)
FyersToken (1) → (*) can exist but Profile is OneToOne
Exchange (1) → (*) Symbol
Instrument (1) → (*) Symbol
Exchange (1) → (*) HistoricalDataRequest
Instrument (1) → (*) HistoricalDataRequest
Symbol (1) → (*) HistoricalDataRequest
Exchange (1) → (*) HistoricalDataCache
Symbol (1) → (*) HistoricalDataCache
```

### One-to-One Relationships

```
FyersToken (1) ↔ (1) FyersProfile
```

### Many-to-Many Relationships

```
User (*) ↔ (*) Group (via stockstarauthversionone_users_groups)
User (*) ↔ (*) Permission (via stockstarauthversionone_users_user_permissions)
```

---

## Data Types Reference

| PostgreSQL Type | Python/Django Type | Description |
|----------------|-------------------|-------------|
| `bigint` | `BigAutoField`, `BigIntegerField` | 8-byte integer |
| `varchar(N)` | `CharField(max_length=N)` | Variable-length string |
| `text` | `TextField` | Unlimited length text |
| `boolean` | `BooleanField` | True/False |
| `timestamp with time zone` | `DateTimeField` | Timestamp with timezone |
| `date` | `DateField` | Date only |
| `integer` | `IntegerField` | 4-byte integer |
| `numeric(M,D)` | `DecimalField(max_digits=M, decimal_places=D)` | Fixed precision decimal |
| `inet` | `GenericIPAddressField` | IPv4/IPv6 address |
| `jsonb` | `JSONField` | Binary JSON data |

---

## Schema Diagrams

### Database 1: Authentication

```
┌─────────────────────────────────┐
│  stockstarauthversionone_users  │
│  (User Accounts)                │
└─────────────┬───────────────────┘
              │
              │ 1:N
              │
    ┌─────────┴──────────┬─────────────────────────────┐
    │                    │                             │
    ▼                    ▼                             ▼
┌────────────────┐  ┌────────────────────┐  ┌───────────────────────┐
│ otp_           │  │ login_attempts     │  │ password_reset_logs   │
│ verifications  │  │ (Audit Trail)      │  │ (Audit Trail)         │
└────────────────┘  └────────────────────┘  └───────────────────────┘
```

### Database 2: FYERS Auth

```
┌──────────────────┐
│  fyers_tokens    │
│  (API Tokens)    │
└────────┬─────────┘
         │ 1:1
         ▼
┌──────────────────┐
│  fyers_profiles  │
│  (User Profiles) │
└──────────────────┘
```

### Database 3: FYERS Historical

```
┌─────────────┐          ┌──────────────┐
│  exchanges  │          │ instruments  │
└──────┬──────┘          └──────┬───────┘
       │                        │
       │ N:1          N:1      │
       └────────┬──────┬────────┘
                │      │
                ▼      ▼
          ┌──────────────┐
          │   symbols    │
          └──────┬───────┘
                 │
           ┌─────┴─────┐
           │ 1:N  1:N  │
           ▼           ▼
┌──────────────────┐  ┌────────────────────┐
│ historical_data_ │  │ historical_data_   │
│ requests         │  │ cache              │
└──────────────────┘  └────────────────────┘
```

---

## Related Documentation

- **DATABASE_SETUP.md** - Database architecture and setup guide
- **DATABASE_MIGRATION_NOTES.md** - Cross-database FK handling details
- **CHANGES_LOG.md** - Complete change history

---

**Last Updated**: 2025-12-21
**Schema Version**: 1.0
**Django Migrations**: All applied successfully
