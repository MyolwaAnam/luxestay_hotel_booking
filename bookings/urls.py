from django.urls import path
from . import views

urlpatterns = [
    path('book/<slug:slug>/', views.create_booking, name='create_booking'),
    path('confirmation/<str:ref>/', views.booking_confirmation, name='booking_confirmation'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('my-bookings/<str:ref>/', views.booking_detail, name='booking_detail'),
    path('my-bookings/<str:ref>/cancel/', views.cancel_booking, name='cancel_booking'),
]
