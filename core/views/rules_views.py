import re
import csv
from datetime import datetime

# django related imports
from django.shortcuts import render, redirect, get_object_or_404, HttpResponse, HttpResponseRedirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction

# modals related
from core.models import Project, Logbook, CustomRule


@login_required
def render_rules_page(request):
    current_rules = CustomRule.objects.all()
    context = {
        'current_rules': current_rules
    }

    return render(request, 'core/rules_management.html', context=context)


@login_required
def add_new_rule(request):
    category = request.POST['category']
    severity = request.POST['severity']
    phrases = request.POST['phrases']

    # category
    if len(category.strip()) > 0:
        category = category.strip().upper()
    else:
        category = None

    # severity
    if len(severity.strip()) > 0:
        severity = severity.strip().upper()
    else:
        severity = None

    # phrases
    phrases = phrases.split(',')
    phrases = [i.strip().lower() for i in phrases if i]

    new_object = CustomRule(
        category = category,
        severity = severity,
        phrases = phrases,
    )

    try:
        new_object.save()
    except Exception as e:
        messages.error(request, f'Error - {e}')
        return redirect('core:render_rules_page')
    else:
        messages.success(request, 'Added a new rule')
        return redirect('core:render_rules_page')


@login_required
def delete_rule(request, rule_id):
    try:
        rule_to_delete = CustomRule.objects.filter(id=rule_id)
        rule_to_delete.delete()
    except Exception as e:
        return HttpResponse(status=204)
    else:
        return HttpResponse(status=200)


@login_required
def render_update_rule_form(request, rule_id):
    existing_rule = CustomRule.objects.get(id=rule_id)
    context = {
        "ex_rule": existing_rule
    }
    return render(request, "core/partials/update_rule_form.html", context=context)


@login_required
def update_rule(request):
    # get form values
    rule_id = int(request.POST["rule_id"])
    category = request.POST["category"]
    severity = request.POST["severity"]
    phrases = request.POST["phrases"]

    category = category.strip()
    severity = severity.strip()
    phrases = [i.strip() for i in phrases.split(",") if i]

    try:
        rule_to_update = CustomRule.objects.get(id=rule_id)
        rule_to_update.category = category
        rule_to_update.severity = severity
        rule_to_update.phrases = phrases
        rule_to_update.save()
    except Exception as e:
        messages.success(request, e)
        return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))
    else:
        messages.success(request, f'{category} updated')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))


@login_required
@transaction.atomic
def apply_rules(request, project_id):
    # Verify user owns the project
    project = get_object_or_404(Project, projectID=project_id, owner=request.user)

    # Set all the logbook entries for this project to NUll
    updated_count = Logbook.objects.filter(projectID=project).update(
        keywords_found=None,
        category=None,
        severity=None
    )

    # Get all custom rules
    custom_rules = CustomRule.objects.all()

    # Compile regex patterns for each rule
    compiled_rules = []
    for rule in custom_rules:
        patterns = []
        for phrase in rule.phrases:
            pattern = r'\b' + re.escape(phrase) + r'\b'
            patterns.append(re.compile(pattern, re.IGNORECASE))

        compiled_rules.append({
            'rule': rule,
            'patterns': patterns
        })

    # Get all logbooks for this project
    logbooks = Logbook.objects.filter(projectID=project)

    logbooks_to_update = []

    for logbook in logbooks:
        if not logbook.entry:
            continue

        all_matched_keywords = []
        matched_categories = []
        matched_severities = []

        # Check ALL rules (not just first match)
        for compiled_rule in compiled_rules:
            for pattern in compiled_rule['patterns']:
                match = pattern.search(logbook.entry)
                if match:
                    all_matched_keywords.append(match.group(0))
                    matched_categories.append(compiled_rule['rule'].category)
                    if compiled_rule['rule'].severity:
                        matched_severities.append(compiled_rule['rule'].severity)

        # Update logbook if matches found
        if all_matched_keywords:
            logbook.keywords_found = list(set(all_matched_keywords))
            # Use the first matched category/severity or comma-separated list
            logbook.category = matched_categories[0] if matched_categories else None
            logbook.severity = matched_severities[0] if matched_severities else None
            logbooks_to_update.append(logbook)

    # Bulk update
    if logbooks_to_update:
        Logbook.objects.bulk_update(
            logbooks_to_update,
            ['keywords_found', 'category', 'severity']
        )

    return redirect('core:render_project_logbooks', project_id=project_id)
