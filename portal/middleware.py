import logging
import time

from django.core.exceptions import PermissionDenied
from django.db.utils import OperationalError, ProgrammingError
from django.http import Http404
from django.shortcuts import render

from .models import VisitLog

logger = logging.getLogger("portal")


class RequestAuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        started = time.perf_counter()
        response = self.get_response(request)
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        username = request.user.username if getattr(request, "user", None) and request.user.is_authenticated else "anonymous"

        logger.info(
            "%s %s user=%s status=%s duration_ms=%s",
            request.method,
            request.path,
            username,
            getattr(response, "status_code", "unknown"),
            duration_ms,
        )

        if request.path.startswith("/static/"):
            return response

        try:
            VisitLog.objects.create(
                method=request.method,
                path=request.path,
                username=username,
                status_code=getattr(response, "status_code", 200),
                duration_ms=duration_ms,
                metadata={
                    "authenticated": getattr(request.user, "is_authenticated", False),
                    "query_string": request.META.get("QUERY_STRING", ""),
                },
            )
        except (OperationalError, ProgrammingError):
            return response

        return response


class FriendlyExceptionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            return self.get_response(request)
        except (PermissionDenied, Http404):
            raise
        except Exception as exception:
            logger.exception("Unhandled application error on %s", request.path)
            return render(
                request,
                "portal/error.html",
                {
                    "error_message": str(exception),
                    "path": request.path,
                },
                status=500,
            )


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response["X-Content-Type-Options"] = "nosniff"
        response["Referrer-Policy"] = "same-origin"
        response["Cross-Origin-Opener-Policy"] = "same-origin"
        response["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
        response["Content-Security-Policy"] = "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:;"
        return response
