#!/bin/bash

# ST_CAT Deployment Script for Ubuntu 24.04
# Run this script as root or with sudo

set -e

echo "=== ST_CAT Deployment Script ==="

# Update system
echo "Updating system packages..."
apt update && apt upgrade -y

# Install required packages
echo "Installing required packages..."
apt install -y python3 python3-pip python3-venv postgresql postgresql-contrib nginx curl

# Install certbot for SSL (optional)
# apt install -y certbot python3-certbot-nginx

# Create database and user
echo "Setting up PostgreSQL database..."
sudo -u postgres psql -c "CREATE DATABASE st_cat_db;"
sudo -u postgres psql -c "CREATE USER st_cat_user WITH PASSWORD 'your_secure_password';"
sudo -u postgres psql -c "ALTER ROLE st_cat_user SET client_encoding TO 'utf8';"
sudo -u postgres psql -c "ALTER ROLE st_cat_user SET default_transaction_isolation TO 'read committed';"
sudo -u postgres psql -c "ALTER ROLE st_cat_user SET timezone TO 'UTC';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE st_cat_db TO st_cat_user;"

echo "Database setup complete. Please update your .env file with production database credentials."

# Create application user
echo "Creating application user..."
useradd -m -s /bin/bash st_cat_user
usermod -a -G www-data st_cat_user

echo "=== Manual Steps Required ==="
echo "1. Upload your project files to /home/st_cat_user/st_cat"
echo "2. Update file paths in configuration files"
echo "3. Set up virtual environment and install requirements"
echo "4. Configure .env file with production settings"
echo "5. Run migrations and collect static files"
echo "6. Configure Nginx and systemd services"
echo "7. Set up SSL certificate (optional)"

echo "=== Next Steps ==="
echo "1. cd /home/st_cat_user/st_cat"
echo "2. python3 -m venv venv"
echo "3. source venv/bin/activate"
echo "4. pip install -r requirements.txt"
echo "5. python manage.py migrate"
echo "6. python manage.py collectstatic"
echo "7. Configure and enable systemd service"
echo "8. Configure Nginx"