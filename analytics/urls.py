from django.urls import path
from . import views

app_name = 'analytics'

# master patterns
urlpatterns = [
    path("<int:project_id>/analytics/", views.render_project_analytics, name="render_project_analytics"),
]
