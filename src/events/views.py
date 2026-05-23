from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from events.models.event import Event
from events.models.reservation import Reservation
from events.serializers.event import EventSerializer
from events.serializers.reservation import ReservationSerializer


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["status", "venue", "date"]
    search_fields = ["title", "venue"]
    ordering_fields = ["date", "title", "created_at"]

    def get_queryset(self):
        return EventSerializer.annotate_queryset(Event.objects.all())

    @action(detail=True, methods=["get"], url_path="status")
    def check_status(self, request, pk=None):
        event = self.get_object()
        return Response({"id": event.id, "status": event.status})

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        event = self.get_object()
        if event.status == Event.StatusChoice.CANCELLED:
            return Response(
                {"detail": "Event is already cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            event = Event.objects.select_for_update().get(pk=event.pk)
            active = Reservation.objects.filter(
                event=event,
                status__in=[Reservation.Status.CONFIRMED, Reservation.Status.PENDING],
            )
            restored = active.update(status=Reservation.Status.CANCELLED)
            event.status = Event.StatusChoice.CANCELLED
            event.save()

        return Response(
            {
                "detail": f"Event cancelled. {restored} reservation(s) cancelled.",
                "status": event.status,
            }
        )


class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["status", "event"]
    search_fields = ["attendee_name", "attendee_email"]
    ordering_fields = ["created_at"]

    @action(detail=True, methods=["get"], url_path="status")
    def check_status(self, request, pk=None):
        reservation = self.get_object()
        return Response(
            {"id": reservation.id, "status": reservation.status, "event": reservation.event.id}
        )

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        reservation = self.get_object()
        if reservation.status == Reservation.Status.CANCELLED:
            return Response(
                {"detail": "Reservation is already cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            reservation = Reservation.objects.select_for_update().get(pk=reservation.pk)
            reservation.status = Reservation.Status.CANCELLED
            reservation.save()
            event = Event.objects.select_for_update().get(pk=reservation.event_id)
            event.available_seats += reservation.seats_reserved
            event.save()

        return Response(
            {
                "detail": "Reservation cancelled.",
                "status": reservation.status,
                "seats_restored": reservation.seats_reserved,
            }
        )
