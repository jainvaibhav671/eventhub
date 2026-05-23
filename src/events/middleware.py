import logging
import time

from django.utils.deprecation import MiddlewareMixin

from events.models.request_log import RequestLog

logger = logging.getLogger("eventhub.requests")


class RequestLoggingMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request._start_time = time.perf_counter()

    def process_response(self, request, response):
        duration = time.perf_counter() - getattr(request, "_start_time", time.perf_counter())
        user = request.user if request.user.is_authenticated else None

        RequestLog.objects.create(
            method=request.method,
            path=request.get_full_path(),
            query_string=request.META.get("QUERY_STRING", ""),
            status_code=response.status_code,
            duration=duration,
            ip_address=request.META.get("REMOTE_ADDR", None),
            user_agent=request.META.get("HTTP_USER_AGENT", "")[:500],
            user=user,
        )

        logger.info(
            "%s %s %d %.3fs",
            request.method,
            request.get_full_path(),
            response.status_code,
            duration,
        )

        return response

    def process_exception(self, request, exception):
        duration = time.perf_counter() - getattr(request, "_start_time", time.perf_counter())
        user = request.user if request.user.is_authenticated else None

        RequestLog.objects.create(
            method=request.method,
            path=request.get_full_path(),
            query_string=request.META.get("QUERY_STRING", ""),
            status_code=500,
            duration=duration,
            ip_address=request.META.get("REMOTE_ADDR", None),
            user_agent=request.META.get("HTTP_USER_AGENT", "")[:500],
            user=user,
            exception=str(exception),
        )

        logger.exception(
            "%s %s failed after %.3fs: %s",
            request.method,
            request.get_full_path(),
            duration,
            exception,
        )
