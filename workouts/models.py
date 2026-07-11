from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone

WORKOUT_TYPE_CHOICES = (
    ('cardio', 'Cardio'),
    ('strength', 'Strength'),
    ('flexibility', 'Flexibility'),
    ('sport', 'Sport'),
    ('other', 'Other'),
)

GOAL_STATUS_CHOICES = (
    ('active', 'Active'),
    ('achieved', 'Achieved'),
    ('abandoned', 'Abandoned'),
)


class Workout(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='workouts'
    )
    workout_type = models.CharField(max_length=20, choices=WORKOUT_TYPE_CHOICES, default='other')
    date = models.DateField()
    duration_minutes = models.PositiveIntegerField()
    calories_burned = models.PositiveIntegerField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f'{self.get_workout_type_display()} - {self.user.username} ({self.date})'

    def get_absolute_url(self):
        return reverse('workouts:workout-detail', kwargs={'pk': self.pk})


class Goal(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='goals'
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    target_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=GOAL_STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} ({self.user.username})'

    @property
    def time_progress_percent(self):
        """Percentage of time elapsed between when the goal was created and
        its target date, clamped to 0-100. Returns None if there's no target
        date to measure against. Used to render a progress bar on the goals
        page - a rough visual of "how close is the deadline", not a measure
        of actual completion."""
        if not self.target_date:
            return None
        created_date = self.created_at.date() if self.created_at else timezone.localdate()
        total_days = (self.target_date - created_date).days
        if total_days <= 0:
            return 100
        elapsed_days = (timezone.localdate() - created_date).days
        return max(0, min(100, round(elapsed_days / total_days * 100)))


class ProgressEntry(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='progress_entries'
    )
    date = models.DateField()
    weight_kg = models.DecimalField(max_digits=5, decimal_places=1)
    body_fat_percent = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-date']
        verbose_name_plural = 'Progress entries'

    def __str__(self):
        return f'{self.user.username} - {self.date} - {self.weight_kg}kg'


class CoachFeedback(models.Model):
    coach = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='given_feedback',
        limit_choices_to={'role': 'coach'},
    )
    workout = models.ForeignKey(Workout, on_delete=models.CASCADE, related_name='feedback')
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Feedback by {self.coach.username} on {self.workout}'
