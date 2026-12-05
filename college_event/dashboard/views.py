import csv
from datetime import timedelta
from io import TextIOWrapper

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, HttpResponseNotAllowed, JsonResponse
from django.db.models import Count
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache

from .forms import EventForm
from .models import Event, EventRegistration


def csrf_failure(request, reason=""):
    """Return users to a fresh same-site form when a stale CSRF token is submitted."""
    messages.error(request, "This form expired after a sign-in. Please try again.")
    referer = request.META.get("HTTP_REFERER", "")
    if referer and url_has_allowed_host_and_scheme(
        referer,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(referer)
    return redirect("login")

# ==========================
# LOGIN
# ==========================
@never_cache
def login_view(request):

    if request.method == "POST":

        role = request.POST.get("role")
        enrollment_number = request.POST.get("enrollment_number", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password")

        if role not in {"Student", "Coordinator"}:
            messages.error(request, "Please select a valid login type.")
            return render(request, "login.html")

        if role == "Student":
            user = User.objects.filter(username__iexact=enrollment_number).first()
        else:
            user = User.objects.filter(email__iexact=email).first()

        authenticated_user = None
        if user:
            authenticated_user = authenticate(
                request,
                username=user.username,
                password=password
            )

        if not authenticated_user or not authenticated_user.groups.filter(name=role).exists():
            messages.error(request, "Invalid login details for this account type.")
            return render(request, "login.html")

        login(request, authenticated_user)

        return redirect("index")

    return render(request, "login.html")

# ==========================
# REGISTER
# ==========================

def register_view(request):

    if request.method == "POST":

        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        if password != confirm_password:

            messages.error(request, "Passwords do not match.")
            return render(request, "register.html")

        if User.objects.filter(username=username).exists():

            messages.error(request, "Username already exists.")
            return render(request, "register.html")

        if User.objects.filter(email=email).exists():

            messages.error(request, "Email already registered.")
            return render(request, "register.html")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        coordinator_group, _ = Group.objects.get_or_create(name="Coordinator")
        user.groups.add(coordinator_group)

        messages.success(request, "Coordinator registration successful. Please log in.")

        return redirect("login")

    return render(request, "register.html")


# ==========================
# LOGOUT
# ==========================

@never_cache
def logout_view(request):

    logout(request)

    return redirect("index")


# ==========================
# FORGOT PASSWORD
# ==========================

def forgot_password_view(request):

    return render(request, "forgetpassword.html")


# ==========================
# HOME PAGE
# ==========================

@never_cache
def index(request):

    is_student = False
    is_coordinator = False

    if request.user.is_authenticated:
        is_student = request.user.groups.filter(name="Student").exists()
        is_coordinator = request.user.groups.filter(name="Coordinator").exists()

    return render(
        request,
        "index.html",
        {
            "is_student": is_student,
            "is_coordinator": is_coordinator,
        },
    )


# ==========================
# FEATURES PAGE
# ==========================

@never_cache
def features_view(request):

    return render(request, "features.html")


# ==========================
# CONTACT PAGE
# ==========================

@never_cache
def contact_view(request):

    return render(request, "contact_us.html")


# ==========================
# STUDENT DASHBOARD
# ==========================

@login_required
def student_dashboard(request):

    if not request.user.groups.filter(name="Student").exists():

        return HttpResponseForbidden("Access Denied")

    return redirect("index")


# ==========================
# COORDINATOR DASHBOARD
# ==========================

@login_required
def coordinator_dashboard(request):

    if not request.user.groups.filter(name="Coordinator").exists():

        return HttpResponseForbidden("Access Denied")

    events = Event.objects.filter(created_by=request.user)
    participant_count = EventRegistration.objects.filter(event__created_by=request.user).count()

    return render(
        request,
        "coordinator_dashboard.html",
        {
            "event_count": events.count(),
            "participant_count": participant_count,
        },
    )


@never_cache
def events_view(request):
    today = timezone.localdate()
    event_queryset = Event.objects.annotate(registration_count=Count("registrations"))
    open_events = event_queryset.filter(
        date__gte=today,
        registration_deadline__gte=today,
    )
    closed_events = event_queryset.filter(
        date__gte=today,
        registration_deadline__lt=today,
    )
    past_events = event_queryset.filter(
        date__lt=today,
        date__gte=today - timedelta(days=7),
    )
    registered_event_ids = []
    is_student = False
    event_page_visits = request.session.get("event_page_visits", 0) + 1
    request.session["event_page_visits"] = event_page_visits

    if request.user.is_authenticated and request.user.groups.filter(name="Student").exists():
        is_student = True
        registered_event_ids = set(
            EventRegistration.objects.filter(student=request.user).values_list(
                "event_id", flat=True
            )
        )
    

    response = render(
        request,
        "events.html",
        {
            "open_events": open_events,
            "closed_events": closed_events,
            "past_events": past_events,
            "registered_event_ids": registered_event_ids,
            "is_student": is_student,
            "event_page_visits": event_page_visits,
        }
    )
    response.set_cookie(
        "last_visited_page",
        "events",
        max_age=60 * 60 * 24,
        httponly=True,
        samesite="Lax",
    )
    return response


def events_api(request):
    """Provide public Event data as a JSON REST API response."""
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])

    events = Event.objects.annotate(registration_count=Count("registrations"))
    return JsonResponse(
        {
            "count": events.count(),
            "events": [serialize_event(event) for event in events],
        }
    )


def serialize_event(event):
    """Convert an Event instance into JSON-safe API data."""
    data = {
        "id": event.id,
        "title": event.title,
        "category": event.category,
        "description": event.description,
        "venue": event.venue,
        "date": event.date.isoformat(),
        "time": event.time.isoformat(),
        "registration_deadline": event.registration_deadline.isoformat(),
    }

    if hasattr(event, "registration_count"):
        data["registration_count"] = event.registration_count

    return data


def api_role_error(request, role):
    """Return a JSON error when an API route needs a specific role."""
    if not request.user.is_authenticated:
        return JsonResponse(
            {"detail": "Authentication credentials were not provided."},
            status=401,
        )

    if not request.user.groups.filter(name=role).exists():
        return JsonResponse(
            {"detail": f"{role} access is required."},
            status=403,
        )

    return None


def event_detail_api(request, event_id):
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])

    event = Event.objects.filter(id=event_id).annotate(
        registration_count=Count("registrations")
    ).first()
    if not event:
        return JsonResponse({"detail": "Event not found."}, status=404)

    return JsonResponse({"event": serialize_event(event)})


def event_categories_api(request):
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])

    categories = Event.objects.values("category").annotate(
        event_count=Count("id")
    ).order_by("category")
    return JsonResponse({"categories": list(categories)})


def my_registrations_api(request):
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])

    error = api_role_error(request, "Student")
    if error:
        return error

    registrations = EventRegistration.objects.filter(student=request.user).select_related("event")
    return JsonResponse(
        {
            "student": request.user.username,
            "count": registrations.count(),
            "registrations": [
                {
                    "registration_id": registration.id,
                    "registered_at": registration.registered_at.isoformat(),
                    "event": serialize_event(registration.event),
                }
                for registration in registrations
            ],
        }
    )


def register_for_event_api(request, event_id):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    error = api_role_error(request, "Student")
    if error:
        return error

    event = Event.objects.filter(id=event_id).first()
    if not event:
        return JsonResponse({"detail": "Event not found."}, status=404)

    if event.registration_deadline < timezone.localdate():
        return JsonResponse({"detail": "Registration for this event has closed."}, status=400)

    if event.registrations.count() >= event.max_participants:
        return JsonResponse({"detail": "This event has reached its participant limit."}, status=400)

    registration, created = EventRegistration.objects.get_or_create(
        event=event,
        student=request.user,
    )
    if not created:
        return JsonResponse({"detail": "You are already registered for this event."}, status=409)

    return JsonResponse(
        {
            "detail": "Event registration created.",
            "registration_id": registration.id,
            "event": serialize_event(event),
        },
        status=201,
    )


def coordinator_events_api(request):
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])

    error = api_role_error(request, "Coordinator")
    if error:
        return error

    events = Event.objects.filter(created_by=request.user).annotate(
        registration_count=Count("registrations")
    )
    return JsonResponse({"count": events.count(), "events": [serialize_event(event) for event in events]})


def coordinator_reports_api(request):
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])

    error = api_role_error(request, "Coordinator")
    if error:
        return error

    events = Event.objects.filter(created_by=request.user).annotate(
        registration_count=Count("registrations")
    )
    event_data = [serialize_event(event) for event in events]
    return JsonResponse(
        {
            "event_count": len(event_data),
            "participant_count": sum(event["registration_count"] for event in event_data),
            "events": event_data,
        }
    )


def coordinator_only(request):
    if not request.user.groups.filter(name="Coordinator").exists():
        return False
    return True


@login_required
def create_event(request):
    if not coordinator_only(request):
        return HttpResponseForbidden("Access Denied")

    form = EventForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        event = form.save(commit=False)
        event.created_by = request.user
        event.save()
        messages.success(request, "Event created successfully.")
        return redirect("manage_events")

    return render(request, "coordinator_event_form.html", {"form": form, "mode": "Create"})


@login_required
def manage_events(request):
    if not coordinator_only(request):
        return HttpResponseForbidden("Access Denied")

    events = Event.objects.filter(created_by=request.user).annotate(
        participant_count=Count("registrations")
    )
    return render(request, "coordinator_manage_events.html", {"events": events})


@login_required
def edit_event(request, event_id):
    if not coordinator_only(request):
        return HttpResponseForbidden("Access Denied")

    event = Event.objects.filter(id=event_id, created_by=request.user).first()
    if not event:
        return HttpResponseForbidden("You can only edit your own events.")

    form = EventForm(request.POST or None, request.FILES or None, instance=event)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Event updated successfully.")
        return redirect("manage_events")

    return render(request, "coordinator_event_form.html", {"form": form, "mode": "Edit", "event": event})


@login_required
def delete_event(request, event_id):
    if not coordinator_only(request):
        return HttpResponseForbidden("Access Denied")

    event = Event.objects.filter(id=event_id, created_by=request.user).first()
    if not event:
        return HttpResponseForbidden("You can only delete your own events.")

    if request.method == "POST":
        event.delete()
        messages.success(request, "Event deleted successfully.")

    return redirect("manage_events")


@login_required
def coordinator_participants(request):
    if not coordinator_only(request):
        return HttpResponseForbidden("Access Denied")

    registrations = EventRegistration.objects.filter(
        event__created_by=request.user
    ).select_related("event", "student")
    return render(request, "coordinator_participants.html", {"registrations": registrations})


@login_required
def coordinator_reports(request):
    if not coordinator_only(request):
        return HttpResponseForbidden("Access Denied")

    events = Event.objects.filter(created_by=request.user).annotate(
        participant_count=Count("registrations")
    )
    return render(
        request,
        "coordinator_reports.html",
        {
            "events": events,
            "event_count": events.count(),
            "participant_count": sum(event.participant_count for event in events),
        },
    )


@login_required
def confirm_event_registration(request, event_id):
    if not request.user.groups.filter(name="Student").exists():
        return HttpResponseForbidden("Only student accounts can register for events.")

    event = Event.objects.filter(id=event_id).annotate(
        registration_count=Count("registrations")
    ).first()
    if not event:
        messages.error(request, "This event is no longer available.")
        return redirect("events")

    if EventRegistration.objects.filter(event=event, student=request.user).exists():
        messages.info(request, "You are already registered for this event.")
        return redirect("my_registrations")

    if event.registration_deadline < timezone.localdate():
        messages.error(request, "Registration for this event has closed.")
        return redirect("events")

    if event.registration_count >= event.max_participants:
        messages.error(request, "This event has reached its participant limit.")
        return redirect("events")

    return render(
        request,
        "confirm_event_registration.html",
        {
            "event": event,
            "available_seats": event.max_participants - event.registration_count,
        },
    )


@login_required
def register_for_event(request, event_id):
    if not request.user.groups.filter(name="Student").exists():
        return HttpResponseForbidden("Only student accounts can register for events.")

    if request.method != "POST":
        return redirect("events")

    event = Event.objects.filter(id=event_id).first()
    if not event:
        messages.error(request, "This event is no longer available.")
        return redirect("events")

    if event.registration_deadline < timezone.localdate():
        messages.error(request, "Registration for this event has closed.")
        return redirect("events")

    if event.registrations.count() >= event.max_participants:
        messages.error(request, "This event has reached its participant limit.")
        return redirect("events")

    _, created = EventRegistration.objects.get_or_create(event=event, student=request.user)
    if created:
        messages.success(request, f"You are registered for {event.title}.")
    else:
        messages.info(request, "You are already registered for this event.")

    return redirect("events")


@login_required
def my_registrations(request):
    if not request.user.groups.filter(name="Student").exists():
        return HttpResponseForbidden("Access Denied")

    registrations = EventRegistration.objects.filter(student=request.user).select_related("event")
    today = timezone.localdate()
    return render(
        request,
        "my_registrations.html",
        {
            "upcoming_registrations": registrations.filter(event__date__gte=today),
            "past_registrations": registrations.filter(event__date__lt=today),
            "today": today,
        },
    )


@login_required
def cancel_registration(request, registration_id):
    if not request.user.groups.filter(name="Student").exists():
        return HttpResponseForbidden("Access Denied")

    registration = EventRegistration.objects.filter(
        id=registration_id,
        student=request.user,
    ).select_related("event").first()
    if not registration:
        return HttpResponseForbidden("Registration not found.")

    if request.method == "POST":
        if registration.event.registration_deadline < timezone.localdate():
            messages.error(request, "Registration can no longer be cancelled after the deadline.")
        else:
            registration.delete()
            messages.success(request, "Your event registration was cancelled.")

    return redirect("my_registrations")


@login_required
def import_students(request):
    if not coordinator_only(request):
        return HttpResponseForbidden("Access Denied")

    if request.method == "POST":
        uploaded_file = request.FILES.get("student_file")
        if not uploaded_file or not uploaded_file.name.lower().endswith(".csv"):
            messages.error(request, "Upload a CSV file with enrollment_number, email, and password columns.")
            return redirect("import_students")

        reader = csv.DictReader(TextIOWrapper(uploaded_file.file, encoding="utf-8-sig"))
        required_columns = {"enrollment_number", "email", "password"}
        if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
            messages.error(request, "CSV must contain: enrollment_number, email, password.")
            return redirect("import_students")

        student_group, _ = Group.objects.get_or_create(name="Student")
        created_count = 0
        skipped_count = 0
        for row in reader:
            enrollment_number = row["enrollment_number"].strip()
            email = row["email"].strip()
            password = row["password"].strip()
            if not enrollment_number or not email or not password:
                skipped_count += 1
                continue
            if User.objects.filter(username__iexact=enrollment_number).exists() or User.objects.filter(email__iexact=email).exists():
                skipped_count += 1
                continue

            user = User.objects.create_user(
                username=enrollment_number,
                email=email,
                password=password,
            )
            user.groups.add(student_group)
            created_count += 1

        messages.success(request, f"Created {created_count} student accounts. Skipped {skipped_count} invalid or duplicate rows.")
        return redirect("import_students")

    return render(request, "import_students.html")
@never_cache
def about(request):
    return render(request, 'about.html')
