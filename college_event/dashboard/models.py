from django.db import models
from django.conf import settings
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

class Event(models.Model):

    CATEGORY_CHOICES = [
        ("Technical", "Technical"),
        ("Workshop", "Workshop"),
        ("Hackathon", "Hackathon"),
        ("Sports", "Sports"),
        ("Cultural", "Cultural"),
        ("Seminar", "Seminar"),
        ("Other", "Other"),
    ]

    title = models.CharField(max_length=200)

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES
    )

    description = models.TextField()

    venue = models.CharField(max_length=150)

    date = models.DateField()

    time = models.TimeField()

    image = models.ImageField(
        upload_to="events/",
        blank=True,
        null=True
    )

    registration_deadline = models.DateField()

    max_participants = models.PositiveIntegerField(default=100)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_events",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    def clean(self):
        if self.date and self.registration_deadline and self.registration_deadline > self.date:
            raise ValidationError({
                "registration_deadline": "The deadline must be on or before the event date.",
            })

    class Meta:
        ordering = ["date"]


class EventRegistration(models.Model):

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="registrations",
    )

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="event_registrations",
    )

    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["event", "student"],
                name="unique_event_registration",
            ),
        ]
        ordering = ["-registered_at"]

    def __str__(self):
        return f"{self.student.username} - {self.event.title}"


class AdministratorAccount(User):
    """A proxy used to show only administrator accounts in Django Admin."""

    class Meta:
        proxy = True
        verbose_name = "Administrator Account"
        verbose_name_plural = "Administrator Accounts"


class StudentAccount(User):
    """A proxy used to show only Student-group accounts in Django Admin."""

    class Meta:
        proxy = True
        verbose_name = "Student Account"
        verbose_name_plural = "Student Accounts"


class CoordinatorAccount(User):
    """A proxy used to show only Coordinator-group accounts in Django Admin."""

    class Meta:
        proxy = True
        verbose_name = "Coordinator Account"
        verbose_name_plural = "Coordinator Accounts"
