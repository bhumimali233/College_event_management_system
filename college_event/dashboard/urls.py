from django.urls import path
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy
from . import views

urlpatterns = [
    # ==========================
    # HOME
    # ==========================

    path("",views.index,name="index"),

    # ==========================
    # AUTHENTICATION
    # ==========================

    path("login/",views.login_view,name="login"),

    path("register/",views.register_view,name="register"),

    path("logout/",views.logout_view,name="logout"),

    path(
        "forgot-password/",
        auth_views.PasswordResetView.as_view(
            template_name="forgetpassword.html",
            email_template_name="registration/password_reset_email.html",
            subject_template_name="registration/password_reset_subject.txt",
            success_url=reverse_lazy("password_reset_done"),
        ),
        name="forgot_password",
    ),
    path("forgot-password/done/", auth_views.PasswordResetDoneView.as_view(template_name="registration/password_reset_done.html"), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(template_name="registration/password_reset_confirm.html", success_url=reverse_lazy("password_reset_complete")), name="password_reset_confirm"),
    path("reset/done/", auth_views.PasswordResetCompleteView.as_view(template_name="registration/password_reset_complete.html"), name="password_reset_complete"),

    # ==========================
    # DASHBOARDS
    # ==========================

    path("student-dashboard/",views.student_dashboard,name="student_dashboard" ),

    path("coordinator-dashboard/",views.coordinator_dashboard,name="coordinator_dashboard"),
    path("coordinator/events/create/", views.create_event, name="create_event"),
    path("coordinator/events/", views.manage_events, name="manage_events"),
    path("coordinator/events/<int:event_id>/edit/", views.edit_event, name="edit_event"),
    path("coordinator/events/<int:event_id>/delete/", views.delete_event, name="delete_event"),
    path("coordinator/participants/", views.coordinator_participants, name="coordinator_participants"),
    path("coordinator/reports/", views.coordinator_reports, name="coordinator_reports"),
    path("events/<int:event_id>/confirm-registration/", views.confirm_event_registration, name="confirm_event_registration"),
    path("events/<int:event_id>/register/", views.register_for_event, name="register_for_event"),
    path("my-registrations/", views.my_registrations, name="my_registrations"),
    path("my-registrations/<int:registration_id>/cancel/", views.cancel_registration, name="cancel_registration"),
    path("coordinator/students/import/", views.import_students, name="import_students"),
    path("api/events/", views.events_api, name="events_api"),
    path("api/events/categories/", views.event_categories_api, name="event_categories_api"),
    path("api/events/<int:event_id>/", views.event_detail_api, name="event_detail_api"),
    path("api/events/<int:event_id>/register/", views.register_for_event_api, name="api_register_for_event"),
    path("api/my-registrations/", views.my_registrations_api, name="my_registrations_api"),
    path("api/coordinator/events/", views.coordinator_events_api, name="coordinator_events_api"),
    path("api/coordinator/reports/", views.coordinator_reports_api, name="coordinator_reports_api"),

    # ==========================
    # OTHER PAGES
    # ==========================

    path("features/",views.features_view,name="features"),

    path("contact/",views.contact_view,name="contact"),

    path( "events/", views.events_view,name="events"),
    path('about/', views.about, name='about'),
]
