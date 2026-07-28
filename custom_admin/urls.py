from django.urls import path
from . import views as v

urlpatterns = [
    # home
    path("",                                    v.main_admin,            name="admin_main"),

    # users
    path("users/",                              v.user,                  name="admin_users"),
    path("plans/",                              v.admin_plans,                  name="admin_plans"),
    path("deactivate_plan/<int:plan_id>",                              v.admin_deactivate_plan,                  name="admin_deactivate_plan"),
    path("activate_plan/<int:plan_id>",                              v.admin_activate_plan,                  name="admin_activate_plan"),
    path("update_plan/<int:plan_id>",                              v.admin_update_plan,                  name="admin_update_plan"),
    path("delete_plan/<int:plan_id>",                              v.admin_delete_plan,                  name="admin_delete_plan"),
    path("create_plan/",                              v.admin_create_plan,                  name="admin_create_plan"),
    path("users/create/",                       v.create_user,           name="admin_create_user"),
    path("users/<int:id>/edit/",               v.edit_user,             name="admin_edit_user"),
    path("users/<int:id>/delete/",             v.delete_user,           name="admin_delete_user"),

    # webinars
    path("webinars/",                           v.webinar,               name="admin_webinars"),
    path("webinar/<int:id>/activate/",         v.activate_webinar,      name="admin_active_webinar"),
    path("webinar/<int:id>/deactivate/",       v.deactivate_webinar,    name="admin_deactivate_webinar"),

    # subscriptions
    path("subscriptions/",                      v.admin_sub,             name="admin_subscriptions"),
    # path("subscriptions/<int:id>/activate/",   v.activate_subscription, name="admin_activate_subscription"),
    # path("subscriptions/<int:id>/deactivate/", v.deactivate_subscription,name="admin_deactivate_subscription"),
    #
    # # roles
    # path("roles/",                              v.admin_roles,           name="admin_roles"),
    # path("roles/<int:id>/set-participant/",    v.set_participant,       name="admin_set_participant"),
]