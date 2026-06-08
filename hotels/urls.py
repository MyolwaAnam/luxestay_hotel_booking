from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('search/', views.search_hotels, name='search'),
    path('hotel/<slug:slug>/', views.hotel_detail, name='hotel_detail'),
    path('hotel/<slug:slug>/review/', views.submit_review, name='submit_review'),
    path('api/search-suggest/', views.api_search, name='api_search'),
]
