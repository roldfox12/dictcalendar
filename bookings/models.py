from django.db import models

SECTOR_CHOICES = [
	('LGU', 'LGU'),
	('NGA', 'NGA'),
	('NGO', 'NGO'),
	('FREE_LANCER', 'Free Lancer'),
	('PRIVATE_INDIVIDUAL', 'Private Individual'),
	('ACADEME', 'Academe'),
	('OTHER', 'Other (Specify)'),
]

STATUS_CHOICES = [
	('PENDING', 'Pending'),
	('APPROVED', 'Approved'),
	('REJECTED', 'Rejected'),
]

RESERVATION_TYPE_CHOICES = [
	('EVENT', 'Event Reservation'),
	('STARLINK', 'Starlink Reservation'),
]

class Booking(models.Model):
	name = models.CharField(max_length=100)
	event_name = models.CharField(max_length=200)
	date = models.DateField()
	email = models.EmailField()
	time_start = models.TimeField()
	time_end = models.TimeField()
	contact = models.CharField(max_length=20)
	sector = models.CharField(max_length=20, choices=SECTOR_CHOICES)
	sector_other = models.CharField(max_length=100, blank=True, null=True, verbose_name='Please specify')
	requirements = models.FileField(upload_to='requirements/', blank=True, null=True)
	status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
	rejection_reason = models.TextField(blank=True, null=True)
	reservation_type = models.CharField(max_length=20, choices=RESERVATION_TYPE_CHOICES, default='EVENT')

	def __str__(self):
		return f"{self.event_name} by {self.name} on {self.date}"
