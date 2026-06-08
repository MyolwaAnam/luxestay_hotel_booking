"""
Management command to populate the database with demo hotel data.
Run: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from hotels.models import Hotel, RoomType, Amenity, HotelImage
from django.utils.text import slugify


DEMO_HOTELS = [
    {
        'name': 'The Grand Palazzo',
        'description': 'An exquisite 5-star hotel nestled in the heart of Manhattan, The Grand Palazzo offers world-class amenities and impeccable service. From the moment you arrive, our dedicated concierge team ensures every detail of your stay exceeds expectations. Featuring 320 elegantly appointed rooms and suites, two award-winning restaurants, a full-service spa, and rooftop infinity pool with panoramic city views.',
        'short_description': 'Manhattan luxury redefined with panoramic skyline views and world-class service.',
        'address': '123 Grand Boulevard, Midtown',
        'city': 'New York',
        'country': 'United States',
        'stars': 5,
        'rating': 9.2,
        'review_count': 2847,
        'base_price': 450.00,
        'currency': 'USD',
        'main_image_url': 'https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?w=1200',
        'is_featured': True,
        'is_active': True,
    },
    {
        'name': 'Boutique Maison Élégante',
        'description': 'A charming boutique hotel in the heart of Paris, Maison Élégante blends contemporary luxury with timeless Haussmann elegance. Each of our 48 rooms tells a unique story through bespoke furnishings, original artwork, and carefully sourced textiles. Enjoy breakfast on the terrace overlooking the Tuileries, or unwind in our intimate champagne bar.',
        'short_description': 'Parisian elegance meets modern luxury in a charming Haussmann setting.',
        'address': '45 Rue de Rivoli, 1er Arrondissement',
        'city': 'Paris',
        'country': 'France',
        'stars': 4,
        'rating': 8.8,
        'review_count': 1203,
        'base_price': 280.00,
        'currency': 'EUR',
        'main_image_url': 'https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?w=1200',
        'is_featured': True,
        'is_active': True,
    },
    {
        'name': 'Azure Seaside Resort',
        'description': 'Perched on the iconic caldera cliffs of Santorini, Azure Seaside Resort offers unrivalled views of the Aegean Sea. Our 65 cave-carved suites and villas feature private plunge pools and sun terraces. Award-winning Greek cuisine, curated wine cellar, and a healing spa make Azure the ultimate Mediterranean retreat.',
        'short_description': 'Santorini caldera views with private plunge pools and Aegean splendour.',
        'address': '1 Oia Cliff Road',
        'city': 'Santorini',
        'country': 'Greece',
        'stars': 5,
        'rating': 9.6,
        'review_count': 4521,
        'base_price': 750.00,
        'currency': 'EUR',
        'main_image_url': 'https://images.unsplash.com/photo-1571896349842-33c89424de2d?w=1200',
        'is_featured': True,
        'is_active': True,
    },
    {
        'name': 'Urban Loft Collection',
        'description': 'London\'s most talked-about boutique hotel, Urban Loft Collection brings industrial-chic design to the heart of Shoreditch. 112 artfully designed rooms, a celebrated rooftop bar with 360-degree city views, and a ground-floor gallery showcasing emerging British artists. Steps from the city\'s best dining, art, and nightlife.',
        'short_description': 'East London industrial-chic with rooftop bar and gallery spaces.',
        'address': '88 Shoreditch High Street',
        'city': 'London',
        'country': 'United Kingdom',
        'stars': 4,
        'rating': 8.4,
        'review_count': 967,
        'base_price': 195.00,
        'currency': 'GBP',
        'main_image_url': 'https://images.unsplash.com/photo-1631049307264-da0ec9d70304?w=1200',
        'is_featured': False,
        'is_active': True,
    },
    {
        'name': 'Serenity Spa & Wellness Hotel',
        'description': 'Set against the majestic Swiss Alps, Serenity is where luxury meets mindful living. Our award-winning spa spans 3,000 sqm featuring thermal baths, Alpine herb treatments, and cutting-edge cryotherapy. The organic restaurant sources ingredients from our on-site garden. A UNESCO biosphere reserve surrounds the property.',
        'short_description': 'Alpine sanctuary with award-winning spa and organic mountain cuisine.',
        'address': '300 Bergweg, Rigi Region',
        'city': 'Zurich',
        'country': 'Switzerland',
        'stars': 5,
        'rating': 9.4,
        'review_count': 1876,
        'base_price': 620.00,
        'currency': 'CHF',
        'main_image_url': 'https://images.unsplash.com/photo-1545579133-99bb5ad189be?w=1200',
        'is_featured': True,
        'is_active': True,
    },
    {
        'name': 'The Nomad Desert Lodge',
        'description': 'Experience the timeless magic of the Arabian desert in extraordinary luxury at The Nomad. Traditional mudbrick architecture meets contemporary comforts across 40 private lodges, each with a private courtyard and outdoor shower under the stars. Private dune excursions, falconry, and stargazing sessions await.',
        'short_description': 'Desert luxury with private lodges, dune excursions, and starlit skies.',
        'address': 'Desert Rose Road, Al Marmoom',
        'city': 'Dubai',
        'country': 'UAE',
        'stars': 5,
        'rating': 9.0,
        'review_count': 3210,
        'base_price': 380.00,
        'currency': 'AED',
        'main_image_url': 'https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?w=1200',
        'is_featured': False,
        'is_active': True,
    },
    {
        'name': 'Kyoto Ryokan Sublime',
        'description': 'Step into centuries of Japanese hospitality at Ryokan Sublime, a lovingly restored 19th-century inn in Higashiyama. Our 22 tatami suites feature private engawa terraces overlooking moss gardens. Experience authentic kaiseki dining, sake ceremony, and ikebana workshops. A 5-minute walk to Kiyomizudera Temple.',
        'short_description': 'Authentic ryokan in Higashiyama with kaiseki dining and moss gardens.',
        'address': '12 Higashiyama, Kyoto-shi',
        'city': 'Kyoto',
        'country': 'Japan',
        'stars': 5,
        'rating': 9.7,
        'review_count': 892,
        'base_price': 520.00,
        'currency': 'JPY',
        'main_image_url': 'https://images.unsplash.com/photo-1490806843957-31f4c9a91c65?w=1200',
        'is_featured': True,
        'is_active': True,
    },
    {
        'name': 'Maldives Overwater Villas',
        'description': 'The ultimate tropical escape: a collection of 58 overwater villas on a pristine private atoll. Each villa features a glass floor panel revealing the coral reef below, private infinity pool, and direct lagoon access. Dine under the stars on a sandbank, snorkel with manta rays, and watch the sunset from your hammock over the Indian Ocean.',
        'short_description': 'Overwater villas on a private Maldivian atoll with glass floors over coral.',
        'address': 'Private Island, North Malé Atoll',
        'city': 'Malé',
        'country': 'Maldives',
        'stars': 5,
        'rating': 9.8,
        'review_count': 2134,
        'base_price': 1200.00,
        'currency': 'USD',
        'main_image_url': 'https://images.unsplash.com/photo-1573843981267-be1999ff37cd?w=1200',
        'is_featured': True,
        'is_active': True,
    },
]

AMENITIES = [
    ('Free WiFi', 'bi-wifi'),
    ('Swimming Pool', 'bi-water'),
    ('Spa & Wellness', 'bi-heart'),
    ('Restaurant', 'bi-cup-hot'),
    ('Bar & Lounge', 'bi-cup-straw'),
    ('Fitness Center', 'bi-activity'),
    ('Parking', 'bi-p-square'),
    ('Room Service', 'bi-bell'),
    ('Concierge', 'bi-person-check'),
    ('Airport Shuttle', 'bi-airplane'),
    ('Pet Friendly', 'bi-emoji-smile'),
    ('Business Center', 'bi-briefcase'),
    ('Air Conditioning', 'bi-thermometer-snow'),
    ('Laundry Service', 'bi-bag'),
    ('Non-smoking', 'bi-slash-circle'),
    ('24h Front Desk', 'bi-clock'),
]

ROOM_TYPES = [
    ('Deluxe Room', 'Elegantly appointed room with premium bedding and city views.', 2, 'King', 35, 1.2),
    ('Superior Suite', 'Spacious suite with separate living area and panoramic views.', 3, 'King', 65, 2.0),
    ('Junior Suite', 'Contemporary suite with a private terrace and lounge area.', 2, 'Queen', 50, 1.6),
    ('Penthouse Suite', 'The ultimate in luxury — a full-floor suite with butler service.', 4, 'King', 120, 4.0),
]


class Command(BaseCommand):
    help = 'Seed database with demo hotel data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Creating amenities...')
        amenities = []
        for name, icon in AMENITIES:
            a, _ = Amenity.objects.get_or_create(name=name, defaults={'icon': icon})
            amenities.append(a)

        self.stdout.write('Creating hotels...')
        for data in DEMO_HOTELS:
            slug = slugify(data['name'])
            hotel, created = Hotel.objects.update_or_create(
                slug=slug,
                defaults=data
            )
            if created:
                hotel.amenities.set(amenities[:10])
                # Add rooms
                for room_name, room_desc, max_guests, bed, size, multiplier in ROOM_TYPES:
                    RoomType.objects.create(
                        hotel=hotel,
                        name=room_name,
                        description=room_desc,
                        max_guests=max_guests,
                        bed_type=bed,
                        size_sqm=size,
                        price_per_night=hotel.base_price * multiplier,
                        total_rooms=3,
                    )
                self.stdout.write(f'  ✓ Created: {hotel.name}')
            else:
                self.stdout.write(f'  → Updated: {hotel.name}')

        self.stdout.write(self.style.SUCCESS(f'\n✅ Done! {len(DEMO_HOTELS)} hotels seeded.'))
        self.stdout.write('\nNext steps:')
        self.stdout.write('  python manage.py createsuperuser')
        self.stdout.write('  python manage.py runserver')
