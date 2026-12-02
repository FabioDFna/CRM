from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


ADMIN_GROUP_NAME = "CRM Admin"
EMPLOYEE_GROUP_NAME = "CRM Dipendente"


def is_crm_admin(user):
    # Il superuser ha sempre accesso completo; gli altri admin usano il gruppo CRM.
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name=ADMIN_GROUP_NAME).exists()
    )


def is_crm_employee(user):
    return user.is_authenticated and user.groups.filter(
        name=EMPLOYEE_GROUP_NAME
    ).exists()


def crm_admin_required(view):
    # login_required gestisce gli utenti anonimi; gli altri ruoli ricevono un 403.
    @login_required
    @wraps(view)
    def wrapped_view(request, *args, **kwargs):
        if not is_crm_admin(request.user):
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapped_view


def crm_user_required(view):
    # Le pagine condivise sono accessibili a admin, superuser e dipendenti.
    @login_required
    @wraps(view)
    def wrapped_view(request, *args, **kwargs):
        if not (
            is_crm_admin(request.user) or is_crm_employee(request.user)
        ):
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapped_view
