# django related imports
from django.shortcuts import render
from django.contrib import messages
from django.db.models import Q
from django.db.models import Count, Prefetch

# authentication related
from django.contrib.auth.decorators import login_required

# modals related
from core.models import Project, Logbook


@login_required
def render_index(request):
    """renders the homepage of the app"""
    if request.user.is_authenticated:

        # get current projects for the user
        projects = Project.objects.filter(owner=request.user).select_related('owner').annotate(
            logbook_count=Count('logbook')
        ).order_by('-timestamp_created')

        context = {
            "existing_projects": projects
        }

        return render(request, 'core/index.html', context=context)
    else:
        # render the login page if the user is not authenticated.
        return render(request, 'core/login.html')
