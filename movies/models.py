
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Screening(models.Model):
    title = models.CharField(max_length=200)
    poster_url = models.URLField(blank=True)  # or use ImageField with MEDIA for uploads
    price = models.DecimalField(max_digits=6, decimal_places=2)
    screening_datetime = models.DateTimeField()
    interest_deadline = models.DateTimeField()
    capacity = models.PositiveIntegerField(default=156)
    confirmed = models.BooleanField(default=False)  # admin sets after deadline
    created_at = models.DateTimeField(auto_now_add=True)
    poster = models.ImageField(upload_to='posters/', blank=True, null=True)


    interested_students = models.ManyToManyField(User, related_name='interested_movies', blank=True)
    ticket_holders = models.ManyToManyField(User, related_name='tickets', blank=True)

    def interested_count(self):
        return self.interested_students.count()

    def is_deadline_passed(self):
        return timezone.now() > self.interest_deadline

    def seats_left(self):
        return max(0, self.capacity - self.ticket_holders.count())

    def _str_(self):
        return f"{self.title} @ {self.screening_datetime:%Y-%m-%d %H:%M}"
class Ticket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    screening = models.ForeignKey(Screening, on_delete=models.CASCADE)
    seat_number = models.CharField(max_length=10)
    booking_time = models.DateTimeField(auto_now_add=True)
    payment_id = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.user.username} - {self.screening.title}"
    