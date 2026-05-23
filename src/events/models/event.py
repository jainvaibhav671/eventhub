from django.db import models


class Event(models.Model):
    objects = models.Manager()
    class StatusChoice(models.TextChoices):
        UPCOMING = "UPCOMING"
        ONGOING = "ONGOING"
        COMPLETED = "COMPLETED"
        CANCELLED = "CANCELLED"

    title = models.CharField(max_length=200)
    venue = models.CharField(max_length=200)
    date = models.DateField()
    total_seats = models.PositiveIntegerField()
    available_seats = models.PositiveIntegerField()
    status = models.CharField(
        max_length=20,
        choices=StatusChoice,
        default=StatusChoice.UPCOMING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} at {self.venue}"

    class Meta:
        ordering = ["date"]
