from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from apps.core.utils import get_safe_next_url

from .forms import (
    UserLoginForm,
    UserProfileForm,
    UserRegistrationForm,
)
from .services import register_user, update_user_profile


def register_view(request):
    """Handle new user registration."""

    if request.user.is_authenticated:
        return redirect("core:dashboard")

    if request.method == "POST":
        form = UserRegistrationForm(request.POST)

        if form.is_valid():
            try:
                user = register_user(
                    username=form.cleaned_data["username"],
                    email=form.cleaned_data["email"],
                    password=form.cleaned_data["password1"],
                    first_name=form.cleaned_data["first_name"],
                    last_name=form.cleaned_data["last_name"],
                )

                login(request, user)

                messages.success(
                    request,
                    "Your account has been created successfully.",
                )

                return redirect("core:dashboard")

            except ValueError as exc:
                form.add_error(None, str(exc))

    else:
        form = UserRegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form, "page_title": "Register"},
    )


def login_view(request):
    """Authenticate an existing user."""

    if request.user.is_authenticated:
        return redirect("core:dashboard")

    if request.method == "POST":
        form = UserLoginForm(
            request=request,
            data=request.POST,
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            messages.success(request, "Welcome back!")

            return redirect(get_safe_next_url(request))

    else:
        form = UserLoginForm(request=request)

    return render(
        request,
        "accounts/login.html",
        {"form": form, "page_title": "Login"},
    )


@login_required
@require_POST
def logout_view(request):
    """Log out the currently authenticated user."""

    logout(request)
    messages.success(request, "You have been logged out.")

    return redirect("accounts:login")


@login_required
def profile_view(request):
    """Display and update the current user's profile."""

    if request.method == "POST":
        form = UserProfileForm(
            request.POST,
            instance=request.user,
        )

        if form.is_valid():
            update_user_profile(
                request.user,
                form.cleaned_data,
            )

            messages.success(
                request,
                "Your profile has been updated.",
            )

            return redirect("accounts:profile")

    else:
        form = UserProfileForm(instance=request.user)

    return render(
        request,
        "accounts/profile.html",
        {
            "form": form,
            "profile": request.user,
            "page_title": "My Profile",
        },
    )