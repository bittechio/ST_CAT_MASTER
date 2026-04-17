from django.urls import path
from . import views

app_name = "core"

# master patterns
urlpatterns = [
    path("", views.render_index, name="render_index"),
    path("login/", views.login_user, name="login_user"),
    path("logout/", views.logout_user, name="logout_user"),
]


urls_project = [
    path("home/", views.render_index, name="render_index"),
    path('advanced-search/', views.advanced_search, name='advanced_search'),
    path("project/create/", views.upload_new_project, name="upload_new_project"),
    path("project/<int:project_id>/delete/", views.delete_project, name="delete_project"),
    path("project/<int:project_id>/logbooks/", views.render_project_logbooks, name="render_project_logbooks"),
    path("project/<int:project_id>/logbooks/download/<str:export_scope>/", views.export_logbooks, name="export_logbooks"),
    path("project/<int:project_id>/logbooks/<int:logbook_id>/", views.render_update_logbook_form, name="render_update_logbook_form"),
    path("logbook/<int:logbook_id>/edit/", views.edit_logbook, name="edit_logbook"),
]

urls_rules = [
    path("rules/", views.render_rules_page, name="render_rules_page"),
    path("rules/add/", views.add_new_rule, name="add_new_rule"),
    path("rules/delete/<int:rule_id>/", views.delete_rule, name="delete_rule"),
    path("rules/apply/<int:project_id>/", views.apply_rules, name="apply_rules"),
    path("rule/update/<int:rule_id>/", views.render_update_rule_form, name="render_update_rule_form"),
    path("rule/update/process/", views.update_rule, name="update_rule"),
]


urlpatterns += urls_project
urlpatterns += urls_rules
urlpatterns += urls_rules
