# New
from django.utils.deprecation import MiddlewareMixin
from django.contrib.messages import get_messages
from django.http import HttpRequest, HttpResponse
import json

class HtmxMessageMiddleware(MiddlewareMixin):
    """
    Middleware that moves messages into the HX-Trigger header when request is made with HTMX.
    It allows messages to still show on full page refresh if they haven't been triggered by HTMX yet.
    """

    def process_response(self, request: HttpRequest, response: HttpResponse) -> HttpResponse:
        # Only act on HTMX requests
        if "HX-Request" not in request.headers:
            return response

        # Ignore redirections (HTMX cannot read headers from redirect responses)
        if 300 <= response.status_code < 400:
            return response

        # Don't consume messages if it's an error response
        if response.status_code >= 400:
            return response

        # Accessing messages consumes them — so only call this when necessary
        storage = get_messages(request)
        # messages = [{"message": m.message, "tags": m.tags} for m in storage]
        messages = [{"message": str(m.message), "tags": m.tags} for m in storage]

        if not messages:
            return response

        # Build or extend HX-Trigger header
        hx_trigger = response.headers.get("HX-Trigger")
        if hx_trigger is None:
            hx_trigger = {}
        elif hx_trigger.startswith("{"):
            hx_trigger = json.loads(hx_trigger)
        else:
            hx_trigger = {hx_trigger: True}

        hx_trigger["messages"] = messages
        response.headers["HX-Trigger"] = json.dumps(hx_trigger)

        return response
    


# from django.http import JsonResponse

# class LoginRequired401Middleware(MiddlewareMixin):
#     def process_view(self, request, view_func, view_args, view_kwargs):
#         if request.user.is_authenticated:
#             return None

#         # If view requires login
#         if hasattr(view_func, '__login_required') or getattr(view_func, 'login_required', False):
#             if request.headers.get('HX-Request') == 'true':
#                 return JsonResponse({'auth_required': True}, status=401)
#         return None

