from django.contrib import admin
from .models import Hotel, RoomType, HotelImage, Review, Amenity

@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'stars', 'rating', 'base_price', 'source', 'is_active', 'is_featured')
    list_filter = ('stars', 'source', 'is_active', 'is_featured', 'country')
    search_fields = ('name', 'city', 'country')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('is_active', 'is_featured')

@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'hotel', 'max_guests', 'price_per_night', 'total_rooms', 'is_available')
    list_filter = ('is_available', 'hotel')

@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('hotel', 'user', 'rating', 'created_at')
    list_filter = ('rating',)

admin.site.register(HotelImage)
