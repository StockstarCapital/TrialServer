# Doppler Migration Guide for StockstarCapital Backend

**Created**: 2025-12-17
**Purpose**: Guide to migrate environment variables from local .env to Doppler

---

## What is Doppler?

Doppler is a **universal secrets manager** that:
- Stores environment variables securely in the cloud
- Syncs secrets across teams and environments
- Provides version control for configuration
- Integrates with CI/CD pipelines
- Supports multiple environments (development, staging, production)

---

## Step 1: Install Doppler CLI

### For Linux:
```bash
# Install Doppler CLI
curl -Ls https://cli.doppler.com/install.sh | sh

# Verify installation
doppler --version
```

### Alternative (using package manager):
```bash
# Using apt (Debian/Ubuntu)
sudo apt-get update && sudo apt-get install -y apt-transport-https ca-certificates curl gnupg
curl -sLf --retry 3 --tlsv1.2 --proto "=https" 'https://packages.doppler.com/public/cli/gpg.DE2A7741A397C129.key' | sudo apt-key add -
echo "deb https://packages.doppler.com/public/cli/deb/debian any-version main" | sudo tee /etc/apt/sources.list.d/doppler-cli.list
sudo apt-get update && sudo apt-get install doppler
```

---

## Step 2: Create Doppler Account & Project

1. **Sign up at Doppler**:
   - Go to: https://www.doppler.com/
   - Create a free account (supports unlimited secrets for individuals)

2. **Create a New Project**:
   - Project Name: `StockstarCapital`
   - Description: `Backend environment variables`

3. **Set up Environments**:
   Doppler automatically creates:
   - `dev` - Development environment
   - `stg` - Staging environment
   - `prd` - Production environment

---

## Step 3: Login to Doppler CLI

```bash
# Navigate to your Backend directory
cd "/home/stockstar/Desktop/StockstarCapital  TrialVersion/Backend"

# Login to Doppler
doppler login

# This will open a browser window for authentication
# Follow the prompts to authenticate
```

---

## Step 4: Initialize Doppler in Your Project

```bash
# Setup Doppler for this project
doppler setup

# You'll be prompted to select:
# 1. Project: StockstarCapital
# 2. Config: dev (for development)
```

This creates a `.doppler.yaml` file in your project root.

---

## Step 5: Current Environment Variables to Migrate

Based on your `settings.py`, here are the variables you need to configure:

### **Django Settings**
```
SECRET_KEY=<your-secret-key>
DEBUG=True
```

### **Database Configuration**
```
DB_NAME=StockStar Authentication
DB_USER=postgres
DB_PASSWORD=<your-postgres-password>
DB_HOST=localhost
DB_PORT=5432

DB_FYERS_NAME=StockStar FYERS
```

### **CORS Settings**
```
CORS_ORIGINS=http://localhost:5173
```

### **Brevo Email Configuration**
```
BREVO_API_KEY=<your-brevo-api-key>
BREVO_SENDER_EMAIL=<verified-email@yourdomain.com>
BREVO_SENDER_NAME=StockstarCapital
```

### **OTP Configuration**
```
OTP_EXPIRY_MINUTES=10
OTP_LENGTH=6
```

---

## Step 6: Add Secrets to Doppler

### Option A: Using Doppler Dashboard (Recommended for first-time)

1. Go to https://dashboard.doppler.com/
2. Select your project: `StockstarCapital`
3. Select environment: `dev`
4. Click "Add Secret" button
5. Add each variable one by one:
   - Name: `SECRET_KEY`
   - Value: `<your-secret-key-value>`
   - Click "Save"

### Option B: Using Doppler CLI (Faster for bulk upload)

```bash
# Add secrets one by one
doppler secrets set SECRET_KEY "your-secret-key-here"
doppler secrets set DEBUG "True"
doppler secrets set DB_NAME "StockStar Authentication"
doppler secrets set DB_USER "postgres"
doppler secrets set DB_PASSWORD "your-password-here"
doppler secrets set DB_HOST "localhost"
doppler secrets set DB_PORT "5432"
doppler secrets set DB_FYERS_NAME "StockStar FYERS"
doppler secrets set CORS_ORIGINS "http://localhost:5173"
doppler secrets set BREVO_API_KEY "your-brevo-api-key"
doppler secrets set BREVO_SENDER_EMAIL "noreply@stockstarcapital.com"
doppler secrets set BREVO_SENDER_NAME "StockstarCapital"
doppler secrets set OTP_EXPIRY_MINUTES "10"
doppler secrets set OTP_LENGTH "6"
```

### Option C: Import from .env file (if you create one)

```bash
# Create a .env file with all your variables first
# Then import it
doppler secrets upload .env
```

---

## Step 7: Verify Secrets

```bash
# List all secrets (values will be hidden)
doppler secrets

# View secret values (be careful - displays in terminal)
doppler secrets get SECRET_KEY --plain

# Download all secrets to verify
doppler secrets download --no-file --format env
```

---

## Step 8: Run Django with Doppler

Instead of running Django directly, run it through Doppler:

```bash
# Instead of: python manage.py runserver
# Use this:
doppler run -- python manage.py runserver

# Other Django commands
doppler run -- python manage.py migrate
doppler run -- python manage.py createsuperuser
doppler run -- python manage.py collectstatic
```

**How it works**:
- `doppler run` injects all secrets as environment variables
- Your Django app uses `python-decouple` which reads from environment variables
- No .env file needed!

---

## Step 9: Set Up Different Environments

### Development Environment (already set up)
```bash
doppler setup --config dev
```

### Staging Environment
```bash
# Switch to staging
doppler setup --config stg

# Add staging-specific values
doppler secrets set DEBUG "False"
doppler secrets set DB_HOST "staging-db.example.com"
# ... other staging values
```

### Production Environment
```bash
# Switch to production
doppler setup --config prd

# Add production-specific values
doppler secrets set DEBUG "False"
doppler secrets set DB_HOST "production-db.example.com"
doppler secrets set CORS_ORIGINS "https://stockstarcapital.com"
# ... other production values
```

### Switching Between Environments
```bash
# Switch to development
doppler setup --config dev

# Switch to production
doppler setup --config prd

# Or run specific environment without switching
doppler run --config prd -- python manage.py runserver
```

---

## Step 10: Team Collaboration

### Invite Team Members
1. Go to Doppler Dashboard
2. Settings → Team Members
3. Invite members by email
4. Assign appropriate roles:
   - **Admin**: Full access
   - **Developer**: Read/write secrets
   - **Read-only**: View secrets only

### Service Tokens (for CI/CD)
```bash
# Create a service token for CI/CD
# Go to Dashboard → Project → Tokens → Generate
# Use in GitHub Actions, Docker, etc.

# Example in CI/CD:
DOPPLER_TOKEN=dp.st.xxxx doppler run -- python manage.py test
```

---

## Step 11: Security Best Practices

### ✅ DO:
- Use different secrets for dev/staging/production
- Rotate secrets regularly (especially API keys)
- Use service tokens for automated deployments
- Enable audit logging in Doppler dashboard
- Review access logs periodically

### ❌ DON'T:
- Don't commit `.env` files to Git
- Don't share Doppler tokens in Slack/Email
- Don't use production secrets in development
- Don't give everyone admin access

---

## Step 12: Add .gitignore Rules

Make sure these are in your `.gitignore`:

```gitignore
# Environment variables
.env
.env.*
!.env.example

# Doppler
.doppler.yaml  # This is safe to commit, but contains project mapping
```

---

## Troubleshooting

### Issue: "doppler: command not found"
```bash
# Verify installation
which doppler

# Reinstall if needed
curl -Ls https://cli.doppler.com/install.sh | sh
```

### Issue: "Not authenticated"
```bash
# Re-login
doppler logout
doppler login
```

### Issue: "Project not found"
```bash
# Check current setup
doppler setup --no-interactive

# Re-setup project
doppler setup
```

### Issue: Django not reading environment variables
```bash
# Verify Doppler is injecting variables
doppler run -- env | grep SECRET_KEY

# Check python-decouple is installed
pip install python-decouple
```

---

## Quick Reference Commands

```bash
# Login
doppler login

# Setup project
doppler setup

# Add secret
doppler secrets set KEY "value"

# List secrets
doppler secrets

# Get specific secret
doppler secrets get KEY --plain

# Run Django with Doppler
doppler run -- python manage.py runserver

# Switch environment
doppler setup --config dev|stg|prd

# Download secrets to .env (for backup)
doppler secrets download --no-file --format env > .env.backup
```

---

## Benefits of Using Doppler

✅ **No more .env files** - Secrets stored securely in cloud
✅ **Team sync** - Everyone gets latest secrets automatically
✅ **Environment management** - Easy dev/staging/prod separation
✅ **Audit logs** - See who changed what and when
✅ **Version history** - Rollback to previous secret versions
✅ **CI/CD integration** - Use service tokens in pipelines
✅ **Secret rotation** - Update secrets without code changes

---

## Cost

- **Free Tier**: Unlimited secrets, 5 team members
- **Team Tier**: $8/user/month (unlimited everything)
- **Enterprise**: Custom pricing

For your trial version, the **free tier is sufficient**.

---

## Next Steps After Migration

1. ✅ Install Doppler CLI
2. ✅ Create Doppler account & project
3. ✅ Add all secrets to Doppler
4. ✅ Test with: `doppler run -- python manage.py runserver`
5. ✅ Update your deployment scripts to use Doppler
6. ✅ Document for team members
7. ✅ Delete any local .env files (after backup)

---

## Questions?

If you face any issues during migration:
1. Check Doppler docs: https://docs.doppler.com/
2. Review this guide
3. Ask for help with specific error messages

---

**Note**: No code changes are needed! Your existing `python-decouple` setup works perfectly with Doppler because Doppler injects secrets as environment variables, which `config()` automatically reads.
