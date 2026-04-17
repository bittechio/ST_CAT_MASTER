# django related imports
from django.shortcuts import render, redirect, get_object_or_404, HttpResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count

# modals related
from core.models import Project, Logbook

# application specific
from analytics.graphs_utils import render_overview_row


@login_required
def render_project_analytics(request, project_id):
    # check if project exists
    project = get_object_or_404(Project, projectID=project_id, owner=request.user)

    # overview row
    overview_data, total_count = render_overview_row(project_id)

    context = {
        "project": project,
        "current_project_id": project_id,
        "total_logbook_count": total_count,
        "overview_data": overview_data,
    }
    return render(request, "analytics/project_analytics.html", context=context)
