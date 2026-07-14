from django.urls import path, include
from . import views
urlpatterns = [
    path("Subscription/<int:id>/", views.CreateSubscription,name="subscription"),
    path("p/", views.CreatePricing,name="price")
]