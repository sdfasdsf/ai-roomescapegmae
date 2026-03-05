from django.urls import path
from . import views

urlpatterns = [
    path("narrate/", views.narrate_view),
]
