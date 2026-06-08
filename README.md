# 🏨 LuxeStay — Hotel Booking System

A professional, full-featured hotel booking system built with Django, integrated with the **Booking.com Distribution API**.

![LuxeStay](https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?w=1200)

---

## ✨ Features

- **Booking.com Integration** — Real-time hotel search via Booking.com Distribution API (falls back to rich demo data)
- **Beautiful UI** — Luxury-themed, responsive design with Cormorant Garamond typography and gold accents
- **Hotel Search** — Search by city, date, guests; filter by stars, price, source
- **Hotel Detail Pages** — Gallery, rooms, amenities, reviews, maps
- **Booking Flow** — Complete reservation with guest details, pricing breakdown, confirmation
- **User Accounts** — Registration, login, profile management, loyalty points
- **My Bookings** — View, filter, and cancel reservations
- **Admin Dashboard** — Full Django admin for hotels, bookings, users
- **REST API** — DRF-powered JSON API endpoints
- **Demo Data** — Seed command with 8 beautiful luxury hotels

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Apply migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Seed demo data
```bash
python manage.py seed_data
```

### 4. Create admin user
```bash
python manage.py createsuperuser
```

### 5. Run the server
```bash
python manage.py runserver
```

Visit: **http://127.0.0.1:8000**

---

## 🔑 Booking.com API Setup

To enable live Booking.com data:

1. Register as a [Booking.com Affiliate Partner](https://www.booking.com/affiliate-program)
2. Get your API credentials from the partner portal
3. Set environment variables:

```bash
export BOOKING_COM_API_KEY="your-api-key"
export BOOKING_COM_API_SECRET="your-api-secret"
export BOOKING_COM_AFFILIATE_ID="your-affiliate-id"
```

Or create a `.env` file:
```
BOOKING_COM_API_KEY=your-api-key
BOOKING_COM_API_SECRET=your-api-secret
BOOKING_COM_AFFILIATE_ID=your-affiliate-id
STRIPE_PUBLIC_KEY=pk_test_...
STRIPE_SECRET_KEY=sk_test_...
```

**Without API keys**, the system operates in demo mode with 6 realistic mock hotels.

---

## 🏗️ Project Structure

```
hotel_booking/
├── hotel_booking/          # Django project config
│   ├── settings.py
│   └── urls.py
├── hotels/                 # Hotel catalog app
│   ├── models.py           # Hotel, RoomType, Review, Amenity
│   ├── views.py            # Search, detail, home views
│   ├── booking_com_service.py  # Booking.com API client
│   └── management/commands/seed_data.py
├── bookings/               # Reservation app
│   ├── models.py           # Booking model with status flow
│   ├── views.py            # Create, confirm, cancel
│   └── forms.py
├── accounts/               # Custom user app
│   ├── models.py           # CustomUser with loyalty points
│   └── views.py
├── templates/              # All HTML templates
│   ├── base/base.html      # Layout with navbar/footer
│   ├── hotels/             # home, search, detail
│   ├── bookings/           # create, confirm, list, detail
│   └── accounts/           # login, register, profile
└── static/                 # CSS, JS, images
```

---

## 📡 API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/hotels/` | List all hotels |
| GET | `/api/hotels/<id>/` | Hotel details |
| GET | `/api/search/?city=Paris&checkin=2025-06-01&checkout=2025-06-05` | Live search |

---

## 🎨 Tech Stack

- **Backend:** Django 4.2, Django REST Framework
- **Frontend:** Bootstrap 5, Cormorant Garamond, Jost fonts
- **Database:** SQLite (dev) / PostgreSQL (production)
- **API:** Booking.com Distribution API v2
- **Payments:** Stripe (configured, demo mode)
- **Auth:** Custom user model with email login

---

## 🔐 Admin

Access Django admin at `/admin/` to manage:
- Hotels & room types
- Bookings & reservations
- Users & loyalty points
- Amenities & reviews

---

## 🌍 Deployment

```bash
# Collect static files
python manage.py collectstatic

# Run with gunicorn
gunicorn hotel_booking.wsgi:application --bind 0.0.0.0:8000
```

For production, update `settings.py`:
- Set `DEBUG = False`
- Configure PostgreSQL database
- Set `ALLOWED_HOSTS`
- Use a proper `SECRET_KEY`

---

## 📄 License

MIT License — Free to use and modify.
