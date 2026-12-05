def navigation_roles(request):
    """Expose simple role flags to every public navigation template."""
    is_student = False
    is_coordinator = False

    if request.user.is_authenticated:
        is_student = request.user.groups.filter(name="Student").exists()
        is_coordinator = request.user.groups.filter(name="Coordinator").exists()

    return {
        "is_student": is_student,
        "is_coordinator": is_coordinator,
    }
