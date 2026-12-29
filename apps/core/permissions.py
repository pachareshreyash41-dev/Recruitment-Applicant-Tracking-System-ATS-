"""
Role checks. A role is a Django auth Group named after a ``constants.Role``;
superusers always count as Admin.

    has_role(request.user, Role.RECRUITER, Role.ADMIN)   # any of these
    primary_role(request.user)                           # highest-priority role

    @role_required(Role.ADMIN)                           # function views
    def settings_page(request): ...

For class-based views use ``mixins.RoleRequiredMixin``.

A user's roles are read once and remembered on the user object. A request
gets a fresh user object, so this is effectively per request. If you change a
user's groups and then check roles on the same object, call
``clear_role_cache(user)`` first.
"""

from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

from .constants import ROLE_PRIORITY, Role

_CACHE_ATTR = "_ats_role_cache"


def _role_value(role):
    return role.value if isinstance(role, Role) else str(role)


def get_user_roles(user):
    """The set of role names (strings) the user has. Empty if not logged in."""
    if user is None or not user.is_authenticated or not user.is_active:
        return frozenset()

    cached = getattr(user, _CACHE_ATTR, None)
    if cached is not None:
        return cached

    roles = set(
        user.groups.filter(name__in=Role.values).values_list("name", flat=True)
    )
    if user.is_superuser:
        roles.add(Role.ADMIN.value)

    roles = frozenset(roles)
    setattr(user, _CACHE_ATTR, roles)
    return roles


def clear_role_cache(user):
    try:
        delattr(user, _CACHE_ATTR)
    except AttributeError:
        pass


def has_role(user, *roles):
    """True if the user has at least one of *roles*. No roles given: False."""
    wanted = {_role_value(role) for role in roles}
    return bool(wanted & get_user_roles(user))


def primary_role(user):
    """The user's highest-priority Role, or None if they have none."""
    owned = get_user_roles(user)
    for role in ROLE_PRIORITY:
        if role.value in owned:
            return role
    return None


def is_admin(user):
    return has_role(user, Role.ADMIN)


def is_recruiter(user):
    return has_role(user, Role.RECRUITER)


def is_hiring_manager(user):
    return has_role(user, Role.HIRING_MANAGER)


def is_interviewer(user):
    return has_role(user, Role.INTERVIEWER)


def role_required(*roles):
    """Decorator for function views.

    Not logged in: redirect to the login page. Logged in without one of the
    roles: 403 (renders templates/errors/403.html).
    """
    if not roles:
        raise ValueError("role_required() needs at least one role.")

    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if not has_role(request.user, *roles):
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return wrapper

    return decorator