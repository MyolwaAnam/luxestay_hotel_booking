from django.contrib import admin
from .models import Booking

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('booking_ref', 'guest_full_name', 'hotel', 'checkin_date', 'checkout_date', 'total_amount', 'status', 'created_at')
    list_filter = ('status', 'source', 'is_paid')
    search_fields = ('booking_ref', 'guest_first_name', 'guest_last_name', 'guest_email', 'hotel__name')
    readonly_fields = ('booking_ref', 'subtotal', 'taxes', 'total_amount', 'total_nights', 'created_at')
    date_hierarchy = 'created_at'
