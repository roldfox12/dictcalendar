from django.contrib import admin
from .models import Booking

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
	list_display = ('event_name', 'name', 'date', 'sector', 'email', 'reservation_type')
