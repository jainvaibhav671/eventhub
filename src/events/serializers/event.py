from django.db.models import Count, Q
from rest_framework import serializers

from events.models.event import Event
from events.models.reservation import Reservation


class EventSerializer(serializers.ModelSerializer):
    reservations_count = serializers.IntegerField(read_only=True)

    @staticmethod
    def annotate_queryset(queryset):
        return queryset.annotate(
            reservations_count=Count(
                "reservations",
                filter=Q(reservations__status=Reservation.Status.CONFIRMED),
            )
        )

    def validate(self, attrs):
        available = attrs.get("available_seats")
        total = attrs.get("total_seats")
        if available is not None and total is not None and available > total:
            raise serializers.ValidationError(
                "available_seats cannot exceed total_seats."
            )
        return attrs

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "venue",
            "date",
            "total_seats",
            "available_seats",
            "status",
            "created_at",
            "reservations_count",
        ]
