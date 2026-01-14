from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('', views.reservation_choice, name='reservation_choice'),
    path('calendar/', views.calendar_view, name='calendar'),
    path('book/', views.book_event, name='book_event'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('dashboard/choice/', views.admin_dashboard_choice, name='admin_dashboard_choice'),
    path('approve/<int:booking_id>/', views.approve_booking, name='approve_booking'),
    path('reject/<int:booking_id>/', views.reject_booking, name='reject_booking'),
    path('login/', views.custom_login_view, name='login'),
    path('logout/', views.custom_logout_view, name='logout'),
    path('edit/<int:booking_id>/', views.edit_booking, name='edit_booking'),
    path('delete/<int:booking_id>/', views.delete_booking, name='delete_booking'),
    path('dashboard/create-event/', views.admin_create_event, name='admin_create_event'),
    path('events-json/', views.get_events, name='get_events'),
]