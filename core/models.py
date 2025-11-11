from django.db import models
from django.contrib.auth.models import User
from datetime import timedelta

class PeriodEntry(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.start_date} to {self.end_date or 'Ongoing'}"

    def get_cycle_length(self):
        """Return the number of days in the cycle if end_date is available."""
        if self.end_date:
            return (self.end_date - self.start_date).days
        return None

    def predict_next_period(self):
        """Estimate next period start date based on average 28-day cycle."""
        avg_cycle_length = 28
        base_date = self.end_date if self.end_date else self.start_date
        return base_date + timedelta(days=avg_cycle_length)

    def get_ovulation_day(self):
        """Ovulation usually happens ~14 days before next period."""
        next_period = self.predict_next_period()
        return next_period - timedelta(days=14)

class HealthNote(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    mood = models.CharField(max_length=100, blank=True, null=True)
    symptoms = models.TextField(blank=True, null=True)
    note = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)  # 👈 Add this line

    def __str__(self):
        return f"{self.user.username} - {self.date}"

class CycleData(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    last_period_date = models.DateField()
    cycle_length = models.PositiveIntegerField(default=28)

    def __str__(self):
        return f"{self.user.username}'s cycle data"
