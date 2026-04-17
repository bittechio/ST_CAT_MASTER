import csv
import json
from datetime import datetime

# django related imports
from django.db.models.functions import Log
from django.shortcuts import render, redirect, get_object_or_404, HttpResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import StreamingHttpResponse
from django.db.models import Count
from django.utils.datastructures import MultiValueDictKeyError
from django.db import transaction

# modals related
from core.models import Project, Logbook

# application specific
from core.app_utils import get_current_utc_time, strip_text_or_none
from core.dataset_ingestion_util import FileProcessor


@login_required()
def upload_new_project(request):
    if request.method == 'POST':
            project_name = request.POST.get('project_name', '').strip()
            project_description = request.POST.get('project_description', '').strip()
            uploaded_file = request.FILES.get('uploaded_file')

            # Basic validation
            if not project_name:
                messages.error(request, "Project name is required.")
                return redirect('core:render_index')

            if not uploaded_file:
                messages.error(request, "Please upload a file.")
                return redirect('core:render_index')

            # Check file size (e.g., 10MB limit)
            if uploaded_file.size > 10 * 1024 * 1024:
                messages.error(request, "File size exceeds 10MB limit.")
                return redirect('core:render_index')

            # Process file
            valid_data, errors = FileProcessor.process_file(uploaded_file)

            if errors:
                for error in errors[:10]:  # Show first 10 errors
                    messages.error(request, error)

                if len(errors) > 10:
                    messages.error(request, f"... and {len(errors) - 10} more errors.")

                return redirect('core:render_index')

            if not valid_data:
                messages.error(request, "No valid data found in the file.")
                return redirect('core:render_index')

            # Save to database
            try:
                with transaction.atomic():
                    # Create project
                    project = Project.objects.create(
                        name=project_name,
                        description=project_description,
                        owner=request.user
                    )

                    # Bulk create entries
                    entries = [
                        Logbook(
                            projectID=project,
                            service_location=row['Service Location'],
                            entry_date=row['Entry Date'],
                            subject=row['Subject'],
                            entry=row['Entry'],
                            author=row['Author'],
                            private=row['Private']
                        )
                        for row in valid_data
                    ]

                    Logbook.objects.bulk_create(entries, batch_size=1000)

                    messages.success(
                        request,
                        f"Project '{project_name}' created successfully with {len(entries)} entries."
                    )
                    return redirect('core:render_index')

            except Exception as e:
                messages.error(request, f"Error saving data: {str(e)}")
                return redirect('core:render_index')

    return redirect('core:render_index')


@login_required
def delete_project(request, project_id):
    try:
        item_to_delete = Project.objects.get(projectID=project_id)
        item_to_delete.delete()
        return HttpResponse(
            status=200,
            headers={
                'HX-Trigger': json.dumps({
                    "showMessage": "Project successfully deleted."
                })
            })

    except:
        return HttpResponse(
            status=204,
            headers={
                'HX-Trigger': json.dumps({
                    "showMessage": "Project does not exist."
                })
            })



@login_required
def render_project_logbooks(request, project_id):
    # Verify user owns the project
    project = get_object_or_404(Project, projectID=project_id, owner=request.user)

    # Get logbooks for this project
    logbooks = Logbook.objects.filter(projectID=project).order_by('keywords_found') # TODO keywords_found or entry_date or id

    # Get page size from request or use default
    page_size = request.GET.get('page_size', 25)
    try:
        page_size = int(page_size)
        # Limit page size to reasonable values
        if page_size not in [10, 25, 50, 100]:
            page_size = 25
    except (ValueError, TypeError):
        page_size = 25

    # Pagination
    paginator = Paginator(logbooks, page_size)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'current_project_id': project.projectID,
        'project': project,
        'page_obj': page_obj,
        'logbook_count': paginator.count,
        'page_size': page_size,
    }

    return render(request, 'core/project_logbook.html', context)


@login_required
def render_update_logbook_form(request, project_id, logbook_id):

    # verify project ownership
    project = get_object_or_404(Project, projectID=project_id, owner=request.user)

    #TODO error message or template if the user does not have permission

    # get logbook that belongs to this project
    logbook = get_object_or_404(Logbook, id=logbook_id, projectID=project)

    context = {
        'logbook_entry': logbook,
        'project': project
    }
    return render(request, 'core/partials/view_update_logbook_form.html', context=context)


@login_required
def edit_logbook(request, logbook_id):

    # get logbook with ownership verification
    logbook = get_object_or_404(
        Logbook.objects.select_related('projectID'),
        id=logbook_id,
        projectID__owner=request.user
    )

    if request.method == 'POST':
        # update logbook fields
        # TODO cleanup before update

        logbook.subject = strip_text_or_none(request.POST.get('subject'))
        logbook.entry = strip_text_or_none(request.POST.get('entry'))
        logbook.service_location = strip_text_or_none(request.POST.get('service_location'))
        logbook.author = strip_text_or_none(request.POST.get('author'))
        logbook.category = strip_text_or_none(request.POST.get('category'))
        logbook.severity = strip_text_or_none(request.POST.get('severity'))
        logbook.save()

        messages.success(request, 'Logbook updated successfully')
        return redirect('core:render_project_logbooks', project_id=logbook.projectID.projectID)

    else:
        messages.error(request, 'Error in updating logbook')
        return redirect('core:render_project_logbooks', project_id=logbook.projectID.projectID)

# ---------------------- #
# Export views
# ---------------------- #

@login_required
def export_logbooks(request, project_id, export_scope):
    def csv_generator():
        # pseudo buffer for streaming with encoding
        class Echo:
            def write(self, value):
                return value

        # verify user owns the project
        project = get_object_or_404(Project, projectID=project_id, owner=request.user)

        # data rows
        # get all logbook records
        if export_scope == 'all':
            logbook_records = Logbook.objects.filter(projectID=project).order_by('id')
        elif export_scope == 'flagged':
            # get only flagged records
            logbook_records = Logbook.objects.filter(projectID=project).exclude(category__isnull=True).order_by('category')
        else:
            messages.error(request, 'Incorrect export scope')
            return redirect('core:render_project_logbooks', project_id=project_id)

        writer = csv.writer(Echo())

        # UTF-8 BOM for Excel compatibility
        yield '\ufeff'

        # header
        yield writer.writerow(['ID', 'Service Location', 'Entry Date', 'Subject', 'Entry',
                                'Author', 'Private', 'Keywords Found', 'Category', 'Severity'])

        for obj in logbook_records.iterator(chunk_size=200):
            try:
                obj_keywords_found_str = ', '.join(obj.keywords_found)
            except TypeError:
                obj_keywords_found_str = None

            yield writer.writerow([obj.id, obj.service_location, obj.entry_date,
                obj.subject, obj.entry, obj.author, obj.private,
                obj_keywords_found_str, obj.category, obj.severity])

    response = StreamingHttpResponse(
        csv_generator(),
        content_type='text/csv; charset=utf-8',
    )

    response['Content-Disposition'] = 'attachment; filename="logbook_export.csv"'
    return response


# ---------------------- #
# Sorting views
# ---------------------- #

@login_required
def advanced_search(request):

    # Get search parameters from the request
    project_id = request.GET.get('project_id')
    project_id = int(project_id)

    search_by = request.GET.get('search_by')
    search_term = request.GET.get('search_term')
    sort_by = request.GET.get('sort_by')
    sort_order = request.GET.get('sort_order')

    # Validate required parameters
    #TODO should redirect to error page
    if not project_id:
        return HttpResponse("Internal Error - Project ID is required.")

    # Construct the base queryset
    # Verify user owns the project
    project = get_object_or_404(Project, projectID=project_id, owner=request.user)

    # Get logbooks for this project
    logbooks = Logbook.objects.filter(projectID=project).order_by('-entry_date')

    # Filter based on search term
    if search_term:
        search_term = search_term.strip()
        if search_by == 'service_location':
            logbooks = logbooks.filter(service_location__icontains=search_term)
        elif search_by == 'subject':
            logbooks = logbooks.filter(subject__icontains=search_term)
        elif search_by == 'entry':
            logbooks = logbooks.filter(entry__icontains=search_term)
        elif search_by == 'author':
            logbooks = logbooks.filter(author__icontains=search_term)
        elif search_by == 'category':
            logbooks = logbooks.filter(category__icontains=search_term)
        elif search_by == 'severity':
            logbooks = logbooks.filter(severity__icontains=search_term)
        elif search_by == 'keywords_found':
            logbooks = logbooks.filter(keywords_found__icontains=search_term)

    logbooks_annotated = logbooks.annotate(
        num_keywords_found = Count('keywords_found'),
    )

    if sort_by and sort_order:
        if sort_order == 'descending':
            sort_by = f'-{sort_by}'
        logbooks_annotated = logbooks_annotated.order_by(sort_by)

    # Pagination
    # Get page size from request or use default
    page_size = request.GET.get('page_size', 25)
    try:
        page_size = int(page_size)
        # Limit page size to reasonable values
        if page_size not in [10, 25, 50, 100]:
            page_size = 25
    except (ValueError, TypeError):
        page_size = 25

    paginator = Paginator(logbooks_annotated, page_size)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)


    search_quote = f"{ len(logbooks_annotated) } Results for: {search_by} - {search_term} sorted by {sort_by} in {sort_order} order" if search_term else ""

    context = {
        'current_project_id': project_id,
        'project': project,
        'page_obj': page_obj,
        'logbook_count': paginator.count,
        'page_size': page_size,
        'searched_by': search_by,
        'searched_term': search_term,
        'sorted_by': sort_by,
        'sorted_order': sort_order,
        'search_quote': search_quote,
        'is_search_result': True,
    }

    return render(request, 'core/project_logbook.html', context)
