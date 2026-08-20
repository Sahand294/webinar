from django.urls import path, include
from . import views
urlpatterns = [
    path("Subscription/<int:id>/", views.CreateSubscription,name="subscription"),
    path("Stop_Subscription/<int:id>/", views.StopSubscription,name="stop_subscription"),
    path("p/", views.CreatePricing,name="price"),
    path("cancel/", views.cancel_subscription,name="payment_subscription_cancel"),
    path("succes/", views.success_subscription,name="payment_subscription_success"),
    path("stripe_complete_details/", views.become_host,name="stripe_connect_refresh")
]