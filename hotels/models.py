from django.db import models
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator


class Amenity(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, default='bi-check-circle')  # Bootstrap icons

    class Meta:
        verbose_name_plural = 'amenities'

    def __str__(self):
        return self.name


class Hotel(models.Model):
    STAR_CHOICES = [(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)]
    SOURCE_CHOICES = [
        ('local', 'Local'),
        ('booking_com', 'Booking.com'),
    ]

    # Basic info
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    short_description = models.CharField(max_length=300, blank=True)
    stars = models.IntegerField(choices=STAR_CHOICES, default=3)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='local')
    booking_com_id = models.CharField(max_length=50, blank=True, null=True, unique=True)
    booking_com_url = models.URLField(blank=True)

    # Location
    address = models.CharField(max_length=300)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    zip_code = models.CharField(max_length=20, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    # Media
    main_image = models.ImageField(upload_to='hotels/', blank=True, null=True)
    main_image_url = models.URLField(blank=True)  # For Booking.com images

    # Pricing
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    currency = models.CharField(max_length=10, default='USD')

    # Ratings
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0,
                                  validators=[MinValueValidator(0), MaxValueValidator(10)])
    review_count = models.IntegerField(default=0)

    # Amenities
    amenities = models.ManyToManyField(Amenity, blank=True)

    # Meta
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', '-rating']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def image_url(self):
        if self.main_image:
            return self.main_image.url
        return self.main_image_url or '/static/images/hotel-placeholder.jpg'

    @property
    def star_range(self):
        return range(self.stars)

    @property
    def rating_percentage(self):
        return (self.rating / 10) * 100

    @property
    def rating_label(self):
        if self.rating >= 9:
            return 'Exceptional'
        elif self.rating >= 8:
            return 'Excellent'
        elif self.rating >= 7:
            return 'Very Good'
        elif self.rating >= 6:
            return 'Good'
        else:
            return 'Fair'


class HotelImage(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='hotels/gallery/', blank=True, null=True)
    image_url = models.URLField(blank=True)
    caption = models.CharField(max_length=200, blank=True)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.hotel.name} - Image {self.order}"

    @property
    def url(self):
        if self.image:
            return self.image.url
        return self.image_url


class RoomType(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='room_types')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    max_guests = models.IntegerField(default=2)
    bed_type = models.CharField(max_length=50, default='Double')
    size_sqm = models.IntegerField(null=True, blank=True)
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    total_rooms = models.IntegerField(default=1)
    amenities = models.ManyToManyField(Amenity, blank=True)
    image = models.ImageField(upload_to='rooms/', blank=True, null=True)
    image_url = models.URLField(blank=True)
    booking_com_room_id = models.CharField(max_length=50, blank=True)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.hotel.name} - {self.name}"

    @property
    def img_url(self):
        if self.image:
            return self.image.url
        return self.image_url or '/static/images/room-placeholder.jpg'


class Review(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey('accounts.CustomUser', on_delete=models.CASCADE)
    rating = models.DecimalField(max_digits=3, decimal_places=1,
                                  validators=[MinValueValidator(1), MaxValueValidator(10)])
    title = models.CharField(max_length=200)
    body = models.TextField()
    pros = models.TextField(blank=True)
    cons = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['hotel', 'user']

    def __str__(self):
        return f"{self.user.full_name} - {self.hotel.name} ({self.rating})"
