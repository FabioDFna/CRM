from .permissions import is_crm_admin, is_crm_employee


def crm_role_context(request):
    # Espone al template solo le informazioni necessarie per costruire il menu.
    return {
        "crm_is_admin": is_crm_admin(request.user),
        "crm_is_employee": is_crm_employee(request.user),
    }
