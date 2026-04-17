# general imports
import re
import operator

# plotly related
import plotly.express as px
import plotly.graph_objects as go
import plotly.offline as pyo

# modals related
from core.models import Project, Logbook, CustomRule
from django.db.models import Count, F, Q, Value, Case, When, TextField, CharField
from django.db.models.functions import Coalesce


def render_overview_row(project_id):
    """
        Get logbook counts grouped by category for a specific project.
        Null categories are labeled as "Normal".
    """

    stats = (
        Logbook.objects
        .filter(projectID_id=project_id)
        .annotate(
            category_display=Case(
                When(Q(category__isnull=True) | Q(category=''), then=Value('Normal')),
                default=F('category'),
                output_field=TextField()
            )
        )
        .values('category_display', 'severity')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    stats = list(stats)
    total_count = sum(v['count'] for v in stats)

    # add to stats category for which there are no matches
    # in the Logbook data with count as 0
    categories_in_stats = [i['category_display'] for i in stats]
    all_categories = list(CustomRule.objects.values('category', 'severity').distinct())

    for d_cat in all_categories:
        if d_cat['category'] not in categories_in_stats:
            stats.append({'category_display': d_cat['category'], 'severity': d_cat['severity'], 'count': 0})

    stats_for_template = []
    for i in stats:
        if i["severity"] == "High":
            i["severity_css_class"] ="severity_high"
        elif i["severity"] == "Medium":
            i["severity_css_class"] ="severity_medium"
        elif i["severity"] == "Low":
            i["severity_css_class"] ="severity_low"
        elif i["severity"] == "Positive":
            i["severity_css_class"] = "severity_positive"
        else:
            i["severity_css_class"] = "severity_normal"

        stats_for_template.append(i)

    return stats_for_template, total_count


if __name__ == "__main__":
    pass
