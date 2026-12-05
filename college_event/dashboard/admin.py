from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group, User

from .models import (
    AdministratorAccount,
    CoordinatorAccount,
    Event,
    EventRegistration,
    StudentAccount,
)


# Replace Django's mixed Users page with clear role-specific account sections.
admin.site.unregister(User)


class RoleAccountAdmin(UserAdmin):
    """Base admin class for accounts that belong to one application role."""

    role_name = None
    list_display = ("username", "email", "first_name", "last_name", "is_active")
    list_filter = ("is_active",)
    search_fields = ("username", "email", "first_name", "last_name")

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.filter(groups__name=self.role_name).distinct()

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        role_group, _ = Group.objects.get_or_create(name=self.role_name)
        form.instance.groups.add(role_group)


@admin.register(StudentAccount)
class StudentAccountAdmin(RoleAccountAdmin):
    role_name = "Student"


@admin.register(CoordinatorAccount)
class CoordinatorAccountAdmin(RoleAccountAdmin):
    role_name = "Coordinator"


@admin.register(AdministratorAccount)
class AdministratorAccountAdmin(UserAdmin):
    list_display = ("username", "email", "first_name", "last_name", "is_active")
    list_filter = ("is_active",)
    search_fields = ("username", "email", "first_name", "last_name")

    def get_queryset(self, request):
        return super().get_queryset(request).filter(is_superuser=True)

    def save_model(self, request, obj, form, change):
        obj.is_staff = True
        obj.is_superuser = True
        super().save_model(request, obj, form, change)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "category",
        "date",
        "venue",
        "created_by",
    )

    search_fields = (
        "title",
        "category",
        "venue",
    )

    list_filter = (
        "category",
        "date",
    )


@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):

    list_display = ("event", "student", "registered_at")
    search_fields = ("event__title", "student__username", "student__email")
    list_filter = ("event", "registered_at")
