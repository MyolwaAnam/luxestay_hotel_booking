from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Hotel
from .booking_com_service import booking_com


class HotelListAPI(APIView):
    def get(self, request):
        hotels = Hotel.objects.filter(is_active=True)[:20]
        data = [{
            'id': h.id, 'name': h.name, 'city': h.city,
            'stars': h.stars, 'rating': float(h.rating),
            'base_price': float(h.base_price), 'slug': h.slug,
            'image': h.image_url,
        } for h in hotels]
        return Response(data)


class HotelDetailAPI(APIView):
    def get(self, request, pk):
        try:
            hotel = Hotel.objects.get(pk=pk, is_active=True)
            return Response({
                'id': hotel.id, 'name': hotel.name, 'description': hotel.description,
                'city': hotel.city, 'country': hotel.country, 'address': hotel.address,
                'stars': hotel.stars, 'rating': float(hotel.rating),
                'review_count': hotel.review_count, 'base_price': float(hotel.base_price),
                'currency': hotel.currency, 'slug': hotel.slug, 'image': hotel.image_url,
                'booking_com_id': hotel.booking_com_id, 'source': hotel.source,
            })
        except Hotel.DoesNotExist:
            return Response({'error': 'Hotel not found'}, status=404)


class SearchAPI(APIView):
    def get(self, request):
        city = request.query_params.get('city', '')
        checkin = request.query_params.get('checkin', '')
        checkout = request.query_params.get('checkout', '')
        guests = int(request.query_params.get('guests', 2))
        
        results = []
        if city and checkin and checkout:
            results = booking_com.search_hotels(city, checkin, checkout, guests)
        
        return Response({'results': results, 'count': len(results)})
