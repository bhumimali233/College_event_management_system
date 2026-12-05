from datetime import timedelta

from django.contrib.auth.models import Group, User
from django.core import mail
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.test.utils import override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Event, EventRegistration


class EventApiTests(TestCase):

    def setUp(self):
        self.student_group, _ = Group.objects.get_or_create(name="Student")
        self.coordinator_group, _ = Group.objects.get_or_create(name="Coordinator")

        self.student = User.objects.create_user(
            username="TEST2026999",
            password="Student@123",
        )
        self.student.groups.add(self.student_group)

        self.coordinator = User.objects.create_user(
            username="api-coordinator",
            password="Coordinator@123",
        )
        self.coordinator.groups.add(self.coordinator_group)

        self.event = Event.objects.create(
            title="API Test Event",
            category="Technical",
            description="Event used to test the REST API.",
            venue="Computer Lab",
            date=timezone.localdate() + timedelta(days=7),
            time="10:00:00",
            registration_deadline=timezone.localdate() + timedelta(days=2),
            created_by=self.coordinator,
        )

    def test_public_event_list_api_returns_events(self):
        response = self.client.get(reverse("events_api"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 1)
        self.assertEqual(response.json()["events"][0]["title"], self.event.title)

    def test_stale_csrf_submission_returns_to_a_fresh_login_page(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.get(reverse("login"))

        response = csrf_client.post(
            reverse("login"),
            {"csrfmiddlewaretoken": "stale-token"},
            HTTP_REFERER="http://testserver/login/",
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "http://testserver/login/")

    def test_student_can_register_once_through_api(self):
        self.client.force_login(self.student)
        url = reverse("api_register_for_event", args=[self.event.id])

        response = self.client.post(url)
        duplicate_response = self.client.post(url)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(duplicate_response.status_code, 409)
        self.assertEqual(EventRegistration.objects.count(), 1)

    def test_student_can_view_registration_confirmation(self):
        self.client.force_login(self.student)

        response = self.client.get(reverse("confirm_event_registration", args=[self.event.id]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Confirm Registration")
        self.assertContains(response, self.event.title)

    def test_registered_student_sees_registered_status_on_events_page(self):
        EventRegistration.objects.create(event=self.event, student=self.student)
        self.client.force_login(self.student)

        response = self.client.get(reverse("events"))

        self.assertContains(response, "Registered")
        self.assertNotContains(response, "Register Now")

    def test_completed_events_are_separated_from_open_events(self):
        completed_event = Event.objects.create(
            title="Completed Event",
            category="Workshop",
            description="An event that has already finished.",
            venue="Seminar Hall",
            date=timezone.localdate() - timedelta(days=1),
            time="10:00:00",
            registration_deadline=timezone.localdate() - timedelta(days=2),
            created_by=self.coordinator,
        )
        EventRegistration.objects.create(event=completed_event, student=self.student)
        self.client.force_login(self.student)

        response = self.client.get(reverse("events"))

        self.assertContains(response, "Previous Events")
        self.assertContains(response, "Event Completed")
        self.assertContains(response, completed_event.title)

    def test_student_registration_api_requires_student_login(self):
        response = self.client.post(reverse("api_register_for_event", args=[self.event.id]))

        self.assertEqual(response.status_code, 401)

    def test_coordinator_events_api_only_returns_owned_events(self):
        self.client.force_login(self.coordinator)
        response = self.client.get(reverse("coordinator_events_api"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["events"][0]["id"], self.event.id)

    def test_event_rejects_deadline_after_event_date(self):
        self.event.registration_deadline = self.event.date + timedelta(days=1)

        with self.assertRaises(ValidationError):
            self.event.full_clean()

    def test_capacity_prevents_second_student_registration(self):
        self.event.max_participants = 1
        self.event.save()
        EventRegistration.objects.create(event=self.event, student=self.student)
        second_student = User.objects.create_user(username="TEST2026998", password="Student@123")
        second_student.groups.add(self.student_group)
        self.client.force_login(second_student)

        response = self.client.post(reverse("register_for_event", args=[self.event.id]))

        self.assertRedirects(response, reverse("events"))
        self.assertEqual(EventRegistration.objects.filter(event=self.event).count(), 1)

    def test_student_can_cancel_before_deadline(self):
        registration = EventRegistration.objects.create(event=self.event, student=self.student)
        self.client.force_login(self.student)

        response = self.client.post(reverse("cancel_registration", args=[registration.id]))

        self.assertRedirects(response, reverse("my_registrations"))
        self.assertFalse(EventRegistration.objects.filter(id=registration.id).exists())

    def test_coordinator_can_import_students_from_csv(self):
        self.client.force_login(self.coordinator)
        csv_file = SimpleUploadedFile(
            "students.csv",
            b"enrollment_number,email,password\n202600777,newstudent@example.com,Student@123\n",
            content_type="text/csv",
        )

        response = self.client.post(reverse("import_students"), {"student_file": csv_file})

        self.assertRedirects(response, reverse("import_students"))
        imported_student = User.objects.get(username="202600777")
        self.assertTrue(imported_student.groups.filter(name="Student").exists())

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_password_reset_sends_email_for_registered_user(self):
        self.student.email = "student@example.com"
        self.student.save()

        response = self.client.post(reverse("forgot_password"), {"email": self.student.email})

        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
