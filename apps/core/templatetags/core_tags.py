"""
Template helpers. Load them with ``{% load core_tags %}``.

    {% if request.user|has_role:"Admin,Recruiter" %} ... {% endif %}

    <li class="nav-item {% nav_active 'jobs' %}">          highlights the jobs app
    <a class="{% nav_active 'core:dashboard' %}" ...>      or one exact URL name

    <a href="?{% query_transform page=page_obj.next_page_number %}">Next</a>

    {{ request.user|display_name }}     Jane Doe  (or the email if no name)
    {{ request.user|initials }}         JD        (for avatar circles)

File sizes: use Django's own ``{{ file.size|filesizeformat }}``.
"""

from django import template

from ..permissions import has_role as user_has_role
from ..utils import display_name as get_display_name
from ..utils import initials as get_initials

register = template.Library()


@register.filter
def has_role(user, roles):
    """True if the user has any of the comma-separated role names."""
    names = [name.strip() for name in str(roles).split(",") if name.strip()]
    return user_has_role(user, *names)


@register.filter
def bs(field):
    """Render a bound field with the matching Bootstrap CSS class."""
    widget = field.field.widget
    kind = getattr(widget, "input_type", "")
    if kind == "checkbox":
        css = "form-check-input"
    elif kind == "select":
        css = "form-select"
    else:
        css = "form-control"
    if field.errors:
        css += " is-invalid"
    existing = widget.attrs.get("class", "").split()
    classes = [c for c in existing if c not in css.split()] + css.split()
    return field.as_widget(attrs={"class": " ".join(classes)})


@register.filter(name="display_name")
def display_name_filter(user):
    return get_display_name(user)


@register.filter(name="initials")
def initials_filter(value):
    """Initials of a user object or of a plain string."""
    name = value if isinstance(value, str) else get_display_name(value)
    return get_initials(name)


@register.simple_tag(takes_context=True)
def nav_active(context, *names, css_class="active"):
    """``css_class`` if the current page matches any name, else "".

    A name is a URL name such as "jobs:job_list", or a URL namespace such as
    "jobs" (which matches every page of that app).
    """
    request = context.get("request")
    match = getattr(request, "resolver_match", None)
    if match is None:
        return ""
    if match.view_name in names or match.namespace in names:
        return css_class
    return ""


@register.simple_tag(takes_context=True)
def query_transform(context, **kwargs):
    """The current query string with some parameters changed.

    ``?q=python&page=2`` with ``{% query_transform page=3 %}`` gives
    ``q=python&page=3``. A value of None or "" removes the parameter. Keeps
    filters and sorting intact when you link to another page.
    """
    query = context["request"].GET.copy()
    for key, value in kwargs.items():
        if value is None or value == "":
            query.pop(key, None)
        else:
            query[key] = value
    return query.urlencode()