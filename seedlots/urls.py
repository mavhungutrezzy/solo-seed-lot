from django.urls import path

from .views import (
    SeedCalendarView,
    SeedLotCreateView,
    SeedLotDeleteView,
    SeedLotDetailView,
    SeedLotListView,
    SeedLotUpdateView,
    seedlot_printable,
)

app_name = "seedlots"

urlpatterns = [
    path("", SeedLotListView.as_view(), name="seedlot_list"),
    path("create/", SeedLotCreateView.as_view(), name="seedlot_create"),
    path("calendar/", SeedCalendarView.as_view(), name="seed_calendar"),
    path("<int:pk>/", SeedLotDetailView.as_view(), name="seedlot_detail"),
    path("<int:pk>/edit/", SeedLotUpdateView.as_view(), name="seedlot_update"),
    path("<int:pk>/delete/", SeedLotDeleteView.as_view(), name="seedlot_delete"),
    path("<int:pk>/print/", seedlot_printable, name="seedlot_printable"),
]
