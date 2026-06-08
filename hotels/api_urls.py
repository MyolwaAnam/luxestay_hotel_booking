from django.urls import path
from . import api_views

urlpatterns = [
    path('hotels/', api_views.HotelListAPI.as_view(), name='api_hotels'),
    path('hotels/<int:pk>/', api_views.HotelDetailAPI.as_view(), name='api_hotel_detail'),
    path('search/', api_views.SearchAPI.as_view(), name='api_search_full'),
]
