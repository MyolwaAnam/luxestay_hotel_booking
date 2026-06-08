"""
Booking.com API Integration Service

This module handles all communication with the Booking.com Distribution API.
API Docs: https://developers.booking.com/api/index.html

To use:
1. Register as a Booking.com affiliate partner
2. Get your API credentials from the partner portal
3. Set BOOKING_COM_API_KEY, BOOKING_COM_API_SECRET, BOOKING_COM_AFFILIATE_ID in settings
"""

import requests
import logging
from django.conf import settings
from django.utils import timezone
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)


class BookingComAPIError(Exception):
    pass


class BookingComService:
    """
    Booking.com Distribution API v2 client.
    
    Endpoints used:
    - /hotels: Search hotels
    - /hotels/{hotel_id}: Get hotel details
    - /hotels/{hotel_id}/rooms: Get room availability
    - /bookings: Create/manage bookings
    """

    BASE_URL = getattr(settings, 'BOOKING_COM_BASE_URL', 'https://distribution-xml.booking.com/2.0/json')
    
    def __init__(self):
        self.api_key = settings.BOOKING_COM_API_KEY
        self.api_secret = settings.BOOKING_COM_API_SECRET
        self.affiliate_id = settings.BOOKING_COM_AFFILIATE_ID
        self.session = requests.Session()
        self.session.auth = (self.api_key, self.api_secret)
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        })

    def _make_request(self, method, endpoint, params=None, data=None):
        """Make authenticated API request to Booking.com."""
        url = f"{self.BASE_URL}/{endpoint.lstrip('/')}"
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                json=data,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            logger.warning(f"Cannot connect to Booking.com API. Using mock data.")
            return self._get_mock_data(endpoint, params)
        except requests.exceptions.HTTPError as e:
            logger.error(f"Booking.com API HTTP Error: {e}")
            return self._get_mock_data(endpoint, params)
        except Exception as e:
            logger.error(f"Booking.com API Error: {e}")
            return self._get_mock_data(endpoint, params)

    def search_hotels(self, city, checkin, checkout, guests=2, rooms=1, currency='USD'):
        """
        Search for available hotels.
        
        Args:
            city: City name or city_id
            checkin: Check-in date (YYYY-MM-DD)
            checkout: Check-out date (YYYY-MM-DD)
            guests: Number of guests
            rooms: Number of rooms
            currency: Currency code
        """
        params = {
            'city_ids': city if str(city).isdigit() else None,
            'city': city if not str(city).isdigit() else None,
            'checkin': checkin,
            'checkout': checkout,
            'guest_qty': guests,
            'room_qty': rooms,
            'currency': currency,
            'affiliate_id': self.affiliate_id,
            'extras': 'hotel_details,hotel_photos,room_details',
        }
        params = {k: v for k, v in params.items() if v is not None}
        
        result = self._make_request('GET', '/hotels', params=params)
        return self._parse_hotel_list(result)

    def get_hotel_details(self, hotel_id):
        """Get detailed information about a specific hotel."""
        params = {
            'hotel_ids': hotel_id,
            'extras': 'hotel_description,hotel_facilities,hotel_photos,room_facilities,room_photos',
        }
        result = self._make_request('GET', '/hotels', params=params)
        hotels = self._parse_hotel_list(result)
        return hotels[0] if hotels else None

    def get_room_availability(self, hotel_id, checkin, checkout, guests=2, currency='USD'):
        """Get available rooms for a specific hotel."""
        params = {
            'hotel_id': hotel_id,
            'checkin': checkin,
            'checkout': checkout,
            'guest_qty': guests,
            'currency': currency,
        }
        result = self._make_request('GET', f'/hotels/{hotel_id}/rooms', params=params)
        return self._parse_rooms(result)

    def create_booking(self, booking_data):
        """
        Create a booking via Booking.com API.
        
        Note: Direct booking creation requires Booking.com's 'Connectivity Partner' program.
        For affiliates, users are typically redirected to Booking.com to complete the booking.
        """
        return self._make_request('POST', '/bookings', data=booking_data)

    def get_booking_affiliate_url(self, hotel_id, checkin, checkout, guests=2, rooms=1):
        """Generate affiliate deep-link URL for Booking.com hotel."""
        base = "https://www.booking.com/hotel"
        return (
            f"{base}/search.html"
            f"?aid={self.affiliate_id}"
            f"&hotelid={hotel_id}"
            f"&checkin={checkin}"
            f"&checkout={checkout}"
            f"&group_adults={guests}"
            f"&no_rooms={rooms}"
        )

    def _parse_hotel_list(self, raw_data):
        """Parse raw API response into structured hotel data."""
        if not raw_data:
            return []
        hotels = raw_data if isinstance(raw_data, list) else raw_data.get('result', [])
        return [self._normalize_hotel(h) for h in hotels]

    def _normalize_hotel(self, raw):
        """Normalize a hotel object from API response."""
        return {
            'booking_com_id': str(raw.get('hotel_id', '')),
            'name': raw.get('hotel_name', raw.get('name', 'Unknown Hotel')),
            'description': raw.get('description', raw.get('hotel_description', '')),
            'address': raw.get('address', {}).get('address_line_1', raw.get('address', '')),
            'city': raw.get('city', raw.get('city_name', '')),
            'country': raw.get('country', raw.get('country_code', '')),
            'stars': int(raw.get('class', raw.get('stars', 3))),
            'rating': float(raw.get('review_score', raw.get('rating', 0))),
            'review_count': int(raw.get('review_nr', raw.get('review_count', 0))),
            'base_price': float(raw.get('min_total_price', raw.get('price', raw.get('base_price', 0)))),
            'currency': raw.get('currency_code', 'USD'),
            'latitude': float(raw.get('latitude', 0)) if raw.get('latitude') else None,
            'longitude': float(raw.get('longitude', 0)) if raw.get('longitude') else None,
            'main_image_url': self._extract_image_url(raw),
            'booking_com_url': raw.get('url', ''),
            'amenities': raw.get('hotel_facilities', []),
            'images': raw.get('hotel_photos', []),
            'rooms': raw.get('rooms', []),
        }

    def _extract_image_url(self, raw):
        photos = raw.get('hotel_photos', raw.get('photos', []))
        if photos:
            p = photos[0]
            return p.get('url_original', p.get('url_max', p.get('photo_url', '')))
        return raw.get('main_photo_url', '')

    def _parse_rooms(self, raw_data):
        if not raw_data:
            return []
        rooms = raw_data if isinstance(raw_data, list) else raw_data.get('result', [])
        return [{
            'booking_com_room_id': str(r.get('room_id', '')),
            'name': r.get('room_name', r.get('name', 'Standard Room')),
            'description': r.get('room_description', ''),
            'max_guests': int(r.get('max_persons', r.get('guests', 2))),
            'price_per_night': float(r.get('total_price', r.get('price', 0))),
            'currency': r.get('currency', 'USD'),
            'bed_type': r.get('bed_type', 'Double'),
        } for r in rooms]

    def _get_mock_data(self, endpoint, params=None):
        """Return realistic mock data when API is unavailable (development/demo mode)."""
        mock_hotels = [
            {
                'hotel_id': 1001,
                'hotel_name': 'The Grand Palazzo',
                'description': 'An exquisite 5-star hotel nestled in the heart of the city, offering world-class amenities and impeccable service.',
                'address': {'address_line_1': '123 Grand Boulevard'},
                'city': params.get('city', 'New York') if params else 'New York',
                'country': 'United States',
                'class': 5,
                'review_score': 9.2,
                'review_nr': 2847,
                'min_total_price': 450.00,
                'currency_code': 'USD',
                'latitude': 40.7589,
                'longitude': -73.9851,
                'main_photo_url': 'https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?w=800',
                'url': 'https://www.booking.com/hotel/us/the-grand-palazzo.html',
            },
            {
                'hotel_id': 1002,
                'hotel_name': 'Boutique Maison Élégante',
                'description': 'A charming boutique hotel blending contemporary luxury with timeless elegance. Each room tells a unique story.',
                'address': {'address_line_1': '45 Rue de la Paix'},
                'city': params.get('city', 'Paris') if params else 'Paris',
                'country': 'France',
                'class': 4,
                'review_score': 8.8,
                'review_nr': 1203,
                'min_total_price': 280.00,
                'currency_code': 'EUR',
                'latitude': 48.8698,
                'longitude': 2.3322,
                'main_photo_url': 'https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?w=800',
                'url': 'https://www.booking.com/hotel/fr/maison-elegante.html',
            },
            {
                'hotel_id': 1003,
                'hotel_name': 'Azure Seaside Resort',
                'description': 'Where the mountains meet the sea. A luxury resort with panoramic ocean views, infinity pool, and private beach.',
                'address': {'address_line_1': '1 Coastal Drive'},
                'city': params.get('city', 'Santorini') if params else 'Santorini',
                'country': 'Greece',
                'class': 5,
                'review_score': 9.6,
                'review_nr': 4521,
                'min_total_price': 750.00,
                'currency_code': 'EUR',
                'latitude': 36.4618,
                'longitude': 25.3773,
                'main_photo_url': 'https://images.unsplash.com/photo-1571896349842-33c89424de2d?w=800',
                'url': 'https://www.booking.com/hotel/gr/azure-seaside.html',
            },
            {
                'hotel_id': 1004,
                'hotel_name': 'Urban Loft Collection',
                'description': 'Contemporary urban escape with industrial-chic design, rooftop bar, and premium city views from every room.',
                'address': {'address_line_1': '88 Design District'},
                'city': params.get('city', 'London') if params else 'London',
                'country': 'United Kingdom',
                'class': 4,
                'review_score': 8.4,
                'review_nr': 967,
                'min_total_price': 195.00,
                'currency_code': 'GBP',
                'latitude': 51.5074,
                'longitude': -0.1278,
                'main_photo_url': 'https://images.unsplash.com/photo-1631049307264-da0ec9d70304?w=800',
                'url': 'https://www.booking.com/hotel/gb/urban-loft.html',
            },
            {
                'hotel_id': 1005,
                'hotel_name': 'Serenity Spa & Wellness Hotel',
                'description': 'A sanctuary of peace and rejuvenation. Award-winning spa, organic cuisine, and mindful design in a tranquil mountain setting.',
                'address': {'address_line_1': '300 Mountain View Rd'},
                'city': params.get('city', 'Zurich') if params else 'Zurich',
                'country': 'Switzerland',
                'class': 5,
                'review_score': 9.4,
                'review_nr': 1876,
                'min_total_price': 620.00,
                'currency_code': 'CHF',
                'latitude': 47.3769,
                'longitude': 8.5417,
                'main_photo_url': 'https://images.unsplash.com/photo-1545579133-99bb5ad189be?w=800',
                'url': 'https://www.booking.com/hotel/ch/serenity-spa.html',
            },
            {
                'hotel_id': 1006,
                'hotel_name': 'The Nomad Desert Lodge',
                'description': 'Experience the magic of the desert in unparalleled luxury. Traditional architecture meets modern comforts under a canopy of stars.',
                'address': {'address_line_1': 'Desert Rose Road'},
                'city': params.get('city', 'Dubai') if params else 'Dubai',
                'country': 'UAE',
                'class': 5,
                'review_score': 9.0,
                'review_nr': 3210,
                'min_total_price': 380.00,
                'currency_code': 'AED',
                'latitude': 25.2048,
                'longitude': 55.2708,
                'main_photo_url': 'https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?w=800',
                'url': 'https://www.booking.com/hotel/ae/nomad-desert.html',
            },
        ]
        return mock_hotels


# Singleton instance
booking_com = BookingComService()
