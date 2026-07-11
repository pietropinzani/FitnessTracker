from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user model with a role (standard user or coach).

    A standard user can optionally be linked to a coach (self-referential
    foreign key). A coach can therefore see every user assigned to them
    through the related name ``assigned_users``.
    """

    ROLE_USER = 'user'
    ROLE_COACH = 'coach'
    ROLE_CHOICES = (
        (ROLE_USER, 'Standard user'),
        (ROLE_COACH, 'Coach'),
    )

    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=ROLE_USER)
    coach = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        limit_choices_to={'role': ROLE_COACH},
        related_name='assigned_users',
        help_text='The coach assigned to this user (standard users only).',
    )
    bio = models.TextField(blank=True)
    height_cm = models.PositiveSmallIntegerField(null=True, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    specialties = models.CharField(
        max_length=255,
        blank=True,
        help_text='Comma-separated areas of expertise, e.g. "running, weight loss, strength training" (coaches only).',
    )
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        null=True,
        blank=True,
        help_text='Optional profile photo. If left empty, a colored initial is shown instead.',
    )

    def is_coach(self):
        return self.role == self.ROLE_COACH

    def is_standard_user(self):
        return self.role == self.ROLE_USER

    def __str__(self):
        return self.username


class CoachRequest(models.Model):
    """An athlete's request to be coached by a specific coach.

    Assignment (``User.coach``) only changes when the coach accepts the
    request, so athletes can browse coaches and ask, while coaches keep
    full control over who they take on.
    """

    STATUS_PENDING = 'pending'
    STATUS_ACCEPTED = 'accepted'
    STATUS_DECLINED = 'declined'
    STATUS_CHOICES = (
        (STATUS_PENDING, 'Pending'),
        (STATUS_ACCEPTED, 'Accepted'),
        (STATUS_DECLINED, 'Declined'),
    )

    athlete = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='coach_requests_sent'
    )
    coach = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='coach_requests_received',
        limit_choices_to={'role': User.ROLE_COACH},
    )
    message = models.TextField(
        blank=True, help_text='Optional note to the coach explaining your goals.'
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.athlete.username} -> {self.coach.username} ({self.status})'
