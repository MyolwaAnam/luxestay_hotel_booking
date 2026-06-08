from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Hotel, RoomType, Review, Amenity, HotelImage
from .booking_com_service import booking_com
from .forms import HotelSearchForm, ReviewForm
import json


def home(request):
    """Homepage with search and featured hotels."""
    featured_hotels = Hotel.objects.filter(is_active=True, is_featured=True)[:6]
    all_hotels = Hotel.objects.filter(is_active=True)[:8]
    
    tomorrow = (timezone.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    next_week = (timezone.now() + timedelta(days=7)).strftime('%Y-%m-%d')
    
    context = {
        'featured_hotels': featured_hotels,
        'all_hotels': all_hotels,
        'checkin_default': tomorrow,
        'checkout_default': next_week,
        'popular_destinations': [
            {'name': 'New York', 'country': 'USA', 'img': 'https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=600'},
            {'name': 'Paris', 'country': 'France', 'img': 'https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=600'},
            {'name': 'Tokyo', 'country': 'Japan', 'img': 'https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=600'},
            {'name': 'Dubai', 'country': 'UAE', 'img': 'https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=600'},
            {'name': 'Santorini', 'country': 'Greece', 'img': 'https://images.unsplash.com/photo-1570077188670-e3a8d69ac5ff?w=600'},
            {'name': 'Bali', 'country': 'Indonesia', 'img': 'https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=600'},
        ]
    }
    return render(request, 'hotels/home.html', context)


def search_hotels(request):
    """Search hotels - combines local DB and Booking.com results."""
    form = HotelSearchForm(request.GET)
    hotels_data = []
    booking_com_hotels = []
    source = request.GET.get('source', 'all')
    
    city = request.GET.get('city', '')
    checkin = request.GET.get('checkin', '')
    checkout = request.GET.get('checkout', '')
    guests = int(request.GET.get('guests', 2))
    rooms = int(request.GET.get('rooms', 1))
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    stars = request.GET.get('stars')
    sort_by = request.GET.get('sort_by', 'recommended')

    # Local hotels
    local_qs = Hotel.objects.filter(is_active=True)
    if city:
        local_qs = local_qs.filter(Q(city__icontains=city) | Q(country__icontains=city))
    if min_price:
        local_qs = local_qs.filter(base_price__gte=min_price)
    if max_price:
        local_qs = local_qs.filter(base_price__lte=max_price)
    if stars:
        local_qs = local_qs.filter(stars=stars)

    if sort_by == 'price_low':
        local_qs = local_qs.order_by('base_price')
    elif sort_by == 'price_high':
        local_qs = local_qs.order_by('-base_price')
    elif sort_by == 'rating':
        local_qs = local_qs.order_by('-rating')
    else:
        local_qs = local_qs.order_by('-is_featured', '-rating')

    # Booking.com hotels
    if city and checkin and checkout and source in ['all', 'booking_com']:
        try:
            bk_results = booking_com.search_hotels(city, checkin, checkout, guests, rooms)
            booking_com_hotels = bk_results
            # Save/update to DB
            for bk_hotel in bk_results:
                _sync_booking_com_hotel(bk_hotel)
        except Exception as e:
            messages.warning(request, f'Could not fetch Booking.com results: {e}')

    # Merge results
    all_local = list(local_qs)
    bk_ids = {h['booking_com_id'] for h in booking_com_hotels}
    local_ids = {str(h.booking_com_id) for h in all_local if h.booking_com_id}
    extra_bk = [h for h in booking_com_hotels if h['booking_com_id'] not in local_ids]

    context = {
        'form': form,
        'local_hotels': all_local,
        'extra_bk_hotels': extra_bk,
        'city': city,
        'checkin': checkin,
        'checkout': checkout,
        'guests': guests,
        'rooms': rooms,
        'total_results': len(all_local) + len(extra_bk),
        'sort_by': sort_by,
        'stars_filter': stars,
    }
    return render(request, 'hotels/search.html', context)


def _sync_booking_com_hotel(bk_data):
    """Sync Booking.com hotel data to local database."""
    try:
        hotel, created = Hotel.objects.update_or_create(
            booking_com_id=bk_data['booking_com_id'],
            defaults={
                'name': bk_data['name'],
                'description': bk_data.get('description', ''),
                'address': bk_data.get('address', ''),
                'city': bk_data.get('city', ''),
                'country': bk_data.get('country', ''),
                'stars': bk_data.get('stars', 3),
                'rating': min(bk_data.get('rating', 0), 10),
                'review_count': bk_data.get('review_count', 0),
                'base_price': bk_data.get('base_price', 0),
                'currency': bk_data.get('currency', 'USD'),
                'main_image_url': bk_data.get('main_image_url', ''),
                'booking_com_url': bk_data.get('booking_com_url', ''),
                'source': 'booking_com',
                'latitude': bk_data.get('latitude'),
                'longitude': bk_data.get('longitude'),
            }
        )
        return hotel
    except Exception:
        pass


def hotel_detail(request, slug):
    """Hotel detail page."""
    hotel = get_object_or_404(Hotel, slug=slug, is_active=True)
    rooms = hotel.room_types.filter(is_available=True)
    reviews = hotel.reviews.all()[:10]
    gallery = hotel.images.all()
    
    checkin = request.GET.get('checkin', (timezone.now() + timedelta(days=1)).strftime('%Y-%m-%d'))
    checkout = request.GET.get('checkout', (timezone.now() + timedelta(days=3)).strftime('%Y-%m-%d'))
    guests = int(request.GET.get('guests', 2))

    # Fetch live availability from Booking.com
    if hotel.booking_com_id:
        try:
            live_rooms = booking_com.get_room_availability(
                hotel.booking_com_id, checkin, checkout, guests
            )
            if live_rooms and not rooms.exists():
                # Use live data if no local rooms
                pass
        except Exception:
            pass

    user_review = None
    if request.user.is_authenticated:
        user_review = Review.objects.filter(hotel=hotel, user=request.user).first()

    review_form = ReviewForm() if not user_review else None

    context = {
        'hotel': hotel,
        'rooms': rooms,
        'reviews': reviews,
        'gallery': gallery,
        'checkin': checkin,
        'checkout': checkout,
        'guests': guests,
        'user_review': user_review,
        'review_form': review_form,
        'booking_com_url': (
            booking_com.get_booking_affiliate_url(hotel.booking_com_id, checkin, checkout, guests)
            if hotel.booking_com_id else None
        ),
    }
    return render(request, 'hotels/detail.html', context)


@login_required
def submit_review(request, slug):
    hotel = get_object_or_404(Hotel, slug=slug)
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.hotel = hotel
            review.user = request.user
            review.save()
            # Update hotel rating
            avg = hotel.reviews.aggregate(avg=Avg('rating'))['avg']
            hotel.rating = round(avg, 1)
            hotel.review_count = hotel.reviews.count()
            hotel.save()
            messages.success(request, 'Review submitted successfully!')
    return redirect('hotel_detail', slug=slug)


def api_search(request):
    """AJAX endpoint for live search suggestions."""
    q = request.GET.get('q', '')
    if len(q) < 2:
        return JsonResponse({'results': []})
    hotels = Hotel.objects.filter(
        Q(name__icontains=q) | Q(city__icontains=q) | Q(country__icontains=q),
        is_active=True
    )[:8]
    results = [{'name': h.name, 'city': h.city, 'slug': h.slug, 'stars': h.stars} for h in hotels]
    return JsonResponse({'results': results})
