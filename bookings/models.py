from django.db import models
from django.utils import timezone
import uuid


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
        ('no_show', 'No Show'),
    ]
    SOURCE_CHOICES = [
        ('direct', 'Direct'),
        ('booking_com', 'Booking.com'),
    ]

    # Identifiers
    booking_ref = models.CharField(max_length=20, unique=True, editable=False)
    booking_com_ref = models.CharField(max_length=50, blank=True)

    # Relations
    user = models.ForeignKey('accounts.CustomUser', on_delete=models.CASCADE, related_name='bookings')
    hotel = models.ForeignKey('hotels.Hotel', on_delete=models.CASCADE, related_name='bookings')
    room_type = models.ForeignKey('hotels.RoomType', on_delete=models.SET_NULL, null=True, blank=True)

    # Stay details
    checkin_date = models.DateField()
    checkout_date = models.DateField()
    num_guests = models.IntegerField(default=1)
    num_rooms = models.IntegerField(default=1)
    special_requests = models.TextField(blank=True)

    # Guest info (can differ from user account)
    guest_first_name = models.CharField(max_length=100)
    guest_last_name = models.CharField(max_length=100)
    guest_email = models.EmailField()
    guest_phone = models.CharField(max_length=20, blank=True)

    # Pricing
    room_price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    total_nights = models.IntegerField(default=1)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    taxes = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='USD')

    # Payment
    is_paid = models.BooleanField(default=False)
    payment_intent_id = models.CharField(max_length=100, blank=True)
    payment_method = models.CharField(max_length=50, blank=True)

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='direct')
    cancellation_reason = models.TextField(blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"#{self.booking_ref} - {self.guest_first_name} at {self.hotel.name}"

    def save(self, *args, **kwargs):
        if not self.booking_ref:
            self.booking_ref = self._generate_ref()
        # Calculate totals
        self.total_nights = (self.checkout_date - self.checkin_date).days
        self.subtotal = self.room_price_per_night * self.total_nights * self.num_rooms
        self.taxes = self.subtotal * 0.12  # 12% tax
        self.total_amount = self.subtotal + self.taxes
        super().save(*args, **kwargs)

    def _generate_ref(self):
        import random, string
        chars = string.ascii_uppercase + string.digits
        return 'LX' + ''.join(random.choices(chars, k=8))

    @property
    def duration(self):
        return (self.checkout_date - self.checkin_date).days

    @property
    def guest_full_name(self):
        return f"{self.guest_first_name} {self.guest_last_name}"

    @property
    def can_cancel(self):
        from django.utils import timezone
        return (
            self.status in ('pending', 'confirmed') and
            self.checkin_date > timezone.now().date()
        )

    @property
    def status_color(self):
        colors = {
            'pending': 'warning',
            'confirmed': 'success',
            'cancelled': 'danger',
            'completed': 'info',
            'no_show': 'secondary',
        }
        return colors.get(self.status, 'secondary')
