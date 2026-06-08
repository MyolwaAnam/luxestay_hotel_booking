#!/bin/bash
# LuxeStay Quick Setup Script

echo "🏨 Setting up LuxeStay Hotel Booking System..."
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "🗄️  Running migrations..."
python manage.py makemigrations accounts
python manage.py makemigrations hotels
python manage.py makemigrations bookings
python manage.py migrate

echo ""
echo "🌱 Seeding demo data..."
python manage.py seed_data

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next: Create an admin user with:"
echo "  python manage.py createsuperuser"
echo ""
echo "Then start the server:"
echo "  python manage.py runserver"
echo ""
echo "Visit: http://127.0.0.1:8000"
