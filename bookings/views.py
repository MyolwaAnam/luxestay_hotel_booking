from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from hotels.models import Hotel, RoomType
from .models import Booking
from .forms import BookingForm
import json


@login_required
def create_booking(request, slug):
    """Create a new booking for a hotel/room."""
    hotel = get_object_or_404(Hotel, slug=slug, is_active=True)
    room_type_id = request.GET.get('room_type') or request.POST.get('room_type')
    room_type = None
    if room_type_id:
        room_type = RoomType.objects.filter(id=room_type_id, hotel=hotel).first()

    price_per_night = room_type.price_per_night if room_type else hotel.base_price

    if request.method == 'POST':
        form = BookingForm(request.POST, user=request.user, hotel=hotel)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.hotel = hotel
            booking.room_type = room_type
            booking.room_price_per_night = price_per_night
            booking.currency = hotel.currency
            booking.status = 'confirmed'  # Auto-confirm for demo; use payment flow in production
            booking.confirmed_at = timezone.now()
            booking.save()

            # Award loyalty points (1 point per $10 spent)
            points_earned = int(float(booking.total_amount) / 10)
            request.user.loyalty_points += points_earned
            request.user.save()

            messages.success(request, f'Booking confirmed! Reference: #{booking.booking_ref}')
            return redirect('booking_confirmation', ref=booking.booking_ref)
    else:
        initial = {
            'checkin_date': request.GET.get('checkin', ''),
            'checkout_date': request.GET.get('checkout', ''),
            'num_guests': request.GET.get('guests', 2),
        }
        form = BookingForm(initial=initial, user=request.user, hotel=hotel)

    nights = 1
    checkin = request.GET.get('checkin')
    checkout = request.GET.get('checkout')
    if checkin and checkout:
        from datetime import datetime
        try:
            ci = datetime.strptime(checkin, '%Y-%m-%d').date()
            co = datetime.strptime(checkout, '%Y-%m-%d').date()
            nights = max(1, (co - ci).days)
        except Exception:
            pass

    context = {
        'hotel': hotel,
        'room_type': room_type,
        'form': form,
        'price_per_night': price_per_night,
        'nights': nights,
        'estimated_total': float(price_per_night) * nights,
        'taxes': float(price_per_night) * nights * 0.12,
    }
    return render(request, 'bookings/create.html', context)


@login_required
def booking_confirmation(request, ref):
    booking = get_object_or_404(Booking, booking_ref=ref, user=request.user)
    return render(request, 'bookings/confirmation.html', {'booking': booking})


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    status_filter = request.GET.get('status', '')
    if status_filter:
        bookings = bookings.filter(status=status_filter)
    return render(request, 'bookings/list.html', {
        'bookings': bookings,
        'status_filter': status_filter,
        'status_choices': Booking.STATUS_CHOICES,
    })


@login_required
def booking_detail(request, ref):
    booking = get_object_or_404(Booking, booking_ref=ref, user=request.user)
    return render(request, 'bookings/detail.html', {'booking': booking})


@login_required
def cancel_booking(request, ref):
    booking = get_object_or_404(Booking, booking_ref=ref, user=request.user)
    if not booking.can_cancel:
        messages.error(request, 'This booking cannot be cancelled.')
        return redirect('booking_detail', ref=ref)

    if request.method == 'POST':
        reason = request.POST.get('reason', 'Guest cancellation')
        booking.status = 'cancelled'
        booking.cancelled_at = timezone.now()
        booking.cancellation_reason = reason
        booking.save()
        messages.success(request, f'Booking #{ref} has been cancelled.')
        return redirect('my_bookings')

    return render(request, 'bookings/cancel.html', {'booking': booking})
