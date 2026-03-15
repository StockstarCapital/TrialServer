#!/bin/bash
# PostgreSQL Database Setup Script for StockstarCapital
# Creates 3 databases on ports 24001, 24002, 24003

set -e  # Exit on any error

echo "=========================================="
echo "Creating PostgreSQL Databases"
echo "=========================================="

# Database 1: Authentication (Port 24001)
echo ""
echo "📦 Creating Authentication Database (Port 24001)..."
sudo -u postgres psql -p 24001 -c "CREATE DATABASE \"StockStar Authentication\";"
sudo -u postgres psql -p 24001 -c "CREATE USER stockstar_auth_user WITH PASSWORD 'utj4emtj8hBAjv4gVx2RLGI5S9lsQqk7DgxFX-M7qs8';"
sudo -u postgres psql -p 24001 -c "GRANT ALL PRIVILEGES ON DATABASE \"StockStar Authentication\" TO stockstar_auth_user;"
sudo -u postgres psql -p 24001 -c "ALTER DATABASE \"StockStar Authentication\" OWNER TO stockstar_auth_user;"
sudo -u postgres psql -p 24001 -d "StockStar Authentication" -c "GRANT ALL ON SCHEMA public TO stockstar_auth_user;"
sudo -u postgres psql -p 24001 -d "StockStar Authentication" -c "GRANT CREATE ON SCHEMA public TO stockstar_auth_user;"
echo "✅ Authentication database created"

# Database 2: FYERS Auth (Port 24002)
echo ""
echo "📦 Creating FYERS Auth Database (Port 24002)..."
sudo -u postgres psql -p 24002 -c "CREATE DATABASE \"StockStar FYERS Auth\";"
sudo -u postgres psql -p 24002 -c "CREATE USER stockstar_fyers_user WITH PASSWORD 'U6Scr4wUm-b_XdSmjB_Uz8I15Sj88_UyFZbKpv1bnhs';"
sudo -u postgres psql -p 24002 -c "GRANT ALL PRIVILEGES ON DATABASE \"StockStar FYERS Auth\" TO stockstar_fyers_user;"
sudo -u postgres psql -p 24002 -c "ALTER DATABASE \"StockStar FYERS Auth\" OWNER TO stockstar_fyers_user;"
sudo -u postgres psql -p 24002 -d "StockStar FYERS Auth" -c "GRANT ALL ON SCHEMA public TO stockstar_fyers_user;"
sudo -u postgres psql -p 24002 -d "StockStar FYERS Auth" -c "GRANT CREATE ON SCHEMA public TO stockstar_fyers_user;"
echo "✅ FYERS Auth database created"

# Database 3: FYERS Historical (Port 24003)
echo ""
echo "📦 Creating FYERS Historical Database (Port 24003)..."
sudo -u postgres psql -p 24003 -c "CREATE DATABASE \"StockStar FYERS Historical\";"
sudo -u postgres psql -p 24003 -c "CREATE USER stockstar_historical_user WITH PASSWORD 'w2N3ynCV83mh8l6kUhKQGfEiKvNBQs-b2-UpyhnRoSk';"
sudo -u postgres psql -p 24003 -c "GRANT ALL PRIVILEGES ON DATABASE \"StockStar FYERS Historical\" TO stockstar_historical_user;"
sudo -u postgres psql -p 24003 -c "ALTER DATABASE \"StockStar FYERS Historical\" OWNER TO stockstar_historical_user;"
sudo -u postgres psql -p 24003 -d "StockStar FYERS Historical" -c "GRANT ALL ON SCHEMA public TO stockstar_historical_user;"
sudo -u postgres psql -p 24003 -d "StockStar FYERS Historical" -c "GRANT CREATE ON SCHEMA public TO stockstar_historical_user;"
echo "✅ FYERS Historical database created"

echo ""
echo "=========================================="
echo "✅ All databases created successfully!"
echo "=========================================="
echo ""
echo "Verifying databases:"
echo ""
echo "Port 24001 (Authentication):"
sudo -u postgres psql -p 24001 -l | grep "StockStar"
echo ""
echo "Port 24002 (FYERS Auth):"
sudo -u postgres psql -p 24002 -l | grep "StockStar"
echo ""
echo "Port 24003 (FYERS Historical):"
sudo -u postgres psql -p 24003 -l | grep "StockStar"
echo ""
echo "=========================================="
echo "Setup complete!"
echo "=========================================="
