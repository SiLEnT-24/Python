from functools import wraps

from django.http import HttpResponseForbidden
from django.shortcuts import redirect
from django1.models import mstuser1


def role_required(role=None):
    def decorate(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            user = getattr(request, "portal_user", None)
            if user is None:
                user_id = request.session.get("user_id")
                email = request.session.get("emailid")
                lookup = {"pk": user_id} if user_id else {"emailid": email}
                if not email and not user_id:
                    return redirect("login")
                user = mstuser1.objects.filter(is_active=True, **lookup).first()
            if user is None or not user.is_active:
                request.session.flush()
                return redirect("login")
            if user.role not in {"admin", "student"}:
                return HttpResponseForbidden("This account has no portal role.")
            if role and user.role != role:
                return HttpResponseForbidden("You do not have access to this page.")
            request.portal_user = user
            return view(request, *args, **kwargs)

        return wrapped

    return decorate
