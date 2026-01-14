from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django import forms
from django.conf import settings
from django.utils import timezone
from django.http import JsonResponse
from .forms import BookingForm
from .models import Booking

def reservation_choice(request):
	return render(request, 'bookings/reservation_choice.html')

def calendar_view(request):
	context = {}
	if 'type' not in request.GET:
		return redirect('bookings:reservation_choice')
	
	context['reservation_type'] = request.GET['type']
	
	# Fetch upcoming approved events for the sidebar list
	today = timezone.now().date()
	context['events_list'] = Booking.objects.filter(
		reservation_type=request.GET['type'],
		status='APPROVED',
		date__gte=today
	).order_by('date', 'time_start')
	
	return render(request, 'bookings/calendar.html', context)

def book_event(request):
	if request.method == 'POST':
		form = BookingForm(request.POST, request.FILES)
		if form.is_valid():
			booking = form.save()
			# Send email notification (placeholder, configure settings for real use)
			send_mail(
				'Booking Confirmation',
				f"Thank you {booking.name} for booking {booking.event_name} on {booking.date}.",
				settings.DEFAULT_FROM_EMAIL,
				[booking.email],
				fail_silently=True,
			)
			return render(request, 'bookings/confirmation.html', {'booking': booking})
	else:
		if 'date' not in request.GET:
			return redirect('bookings:calendar')
		initial_data = {'date': request.GET['date']}
		initial_data['reservation_type'] = request.GET.get('type', 'EVENT')
		form = BookingForm(initial=initial_data)
	return render(request, 'bookings/book_event.html', {'form': form})

def custom_login_view(request):
	if request.method == 'POST':
		form = AuthenticationForm(request, data=request.POST)
		if form.is_valid():
			user = form.get_user()
			login(request, user)
			if 'next' in request.GET:
				return redirect(request.GET.get('next'))
			return redirect('bookings:admin_dashboard_choice')
	else:
		form = AuthenticationForm()
	return render(request, 'bookings/login.html', {'form': form})

def custom_logout_view(request):
	logout(request)
	return redirect('bookings:reservation_choice')

def is_staff_check(user):
	return user.is_staff

@user_passes_test(is_staff_check, login_url='bookings:login')
def admin_dashboard_choice(request):
	return render(request, 'bookings/admin_dashboard_choice.html')

@user_passes_test(is_staff_check, login_url='bookings:login')
def dashboard_view(request):
	reservation_type = request.GET.get('type')
	if not reservation_type:
		return redirect('bookings:admin_dashboard_choice')

	today = timezone.now().date()
	bookings = Booking.objects.filter(reservation_type=reservation_type).order_by('-date')
	
	ongoing_events = bookings.filter(date=today, status='APPROVED').order_by('time_start')
	upcoming_events = bookings.filter(date__gt=today, status='APPROVED').order_by('date', 'time_start')
	
	context = {
		'bookings': bookings,
		'pending_count': bookings.filter(status='PENDING').count(),
		'approved_count': bookings.filter(status='APPROVED').count(),
		'rejected_count': bookings.filter(status='REJECTED').count(),
		'ongoing_events': ongoing_events,
		'upcoming_events': upcoming_events,
		'reservation_type': reservation_type,
	}
	return render(request, 'bookings/dashboard.html', context)

@user_passes_test(is_staff_check, login_url='bookings:login')
def approve_booking(request, booking_id):
	booking = get_object_or_404(Booking, id=booking_id)
	booking.status = 'APPROVED'
	booking.save()
	return redirect('bookings:dashboard')

@user_passes_test(is_staff_check, login_url='bookings:login')
def reject_booking(request, booking_id):
	booking = get_object_or_404(Booking, id=booking_id)
	if request.method == 'POST':
		booking.status = 'REJECTED'
		booking.rejection_reason = request.POST.get('rejection_reason')
		booking.save()
	return redirect('bookings:dashboard')

@user_passes_test(is_staff_check, login_url='bookings:login')
def delete_booking(request, booking_id):
	booking = get_object_or_404(Booking, id=booking_id)
	booking.delete()
	return redirect('bookings:dashboard')

@user_passes_test(is_staff_check, login_url='bookings:login')
def edit_booking(request, booking_id):
	booking = get_object_or_404(Booking, id=booking_id)
	if request.method == 'POST':
		form = BookingForm(request.POST, request.FILES, instance=booking)
		if form.is_valid():
			form.save()
			return redirect('bookings:dashboard')
	else:
		form = BookingForm(instance=booking)
		# Allow admin to edit the date
		form.fields['date'].widget = forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
		form.fields['reservation_type'].widget = forms.Select(attrs={'class': 'form-control'})
	return render(request, 'bookings/edit_booking.html', {'form': form, 'booking': booking})

@user_passes_test(is_staff_check, login_url='bookings:login')
def admin_create_event(request):
	if request.method == 'POST':
		form = BookingForm(request.POST, request.FILES)
		if form.is_valid():
			booking = form.save(commit=False)
			booking.status = 'APPROVED'
			booking.save()
			return redirect('bookings:dashboard')
	else:
		initial_data = {}
		if 'type' in request.GET:
			initial_data['reservation_type'] = request.GET['type']
		form = BookingForm(initial=initial_data)
		# Override the hidden date widget so admin can select a date
		form.fields['date'].widget = forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
		form.fields['reservation_type'].widget = forms.Select(attrs={'class': 'form-control'})
	return render(request, 'bookings/admin_create_event.html', {'form': form})

def get_events(request):
	events = Booking.objects.filter(status='APPROVED')
	reservation_type = request.GET.get('type')
	if reservation_type:
		events = events.filter(reservation_type=reservation_type)
	event_list = []
	for event in events:
		event_list.append({
			'title': event.event_name,
			'start': f"{event.date}T{event.time_start}",
			'end': f"{event.date}T{event.time_end}",
		})
	return JsonResponse(event_list, safe=False)
