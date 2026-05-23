from django.db import transaction
from rest_framework import serializers

from events.models.event import Event
from events.models.reservation import Reservation


class ReservationSerializer(serializers.ModelSerializer):
    def validate_seats_reserved(self, value):
        if value < 1:
            raise serializers.ValidationError("Must reserve at least 1 seat.")
        return value

    def validate(self, attrs):
        event = attrs.get("event")

        if event is None:
            return attrs

        if event.status not in (
            Event.StatusChoice.UPCOMING,
            Event.StatusChoice.ONGOING,
        ):
            raise serializers.ValidationError(
                f"Cannot reserve seats for a {event.get_status_display().lower()} event."
            )

        if attrs.get("seats_reserved", 0) > event.available_seats:
            raise serializers.ValidationError(
                f"Only {event.available_seats} seat(s) available."
            )

        return attrs

    def create(self, validated_data):
        event = validated_data["event"]
        with transaction.atomic():  # type: ignore[type-var]
            event = Event.objects.select_for_update().get(pk=event.pk)
            if validated_data["seats_reserved"] > event.available_seats:
                raise serializers.ValidationError("Seats no longer available.")
            event.available_seats -= validated_data["seats_reserved"]
            event.save()
            return Reservation.objects.create(**validated_data)

    class Meta:
        model = Reservation

        fields = [
            "id",
            "event",
            "attendee_name",
            "attendee_email",
            "seats_reserved",
            "status",
            "created_at",
        ]

        read_only_fields = ["status", "created_at"]
