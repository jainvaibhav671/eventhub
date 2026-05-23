from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from events.models.event import Event
from events.models.reservation import Reservation
from events.serializers.event import EventSerializer


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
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
