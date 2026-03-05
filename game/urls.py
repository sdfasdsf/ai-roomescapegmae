from django.urls import path
from . import views

app_name = "game"

urlpatterns = [
path("room/<int:room_id>/", views.room_view, name="room"),
path("", views.start_view, name="start"),
path("clear/", views.clear_view, name="clear"),  # ✅ 추가


]
