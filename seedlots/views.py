from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView
from django.urls import reverse_lazy

from .forms import SeedLotForm
from .models import SeedLot


class OwnerSeedLotMixin(LoginRequiredMixin):
    """Restrict all data access to the logged-in user."""

    def get_queryset(self):
        return SeedLot.objects.filter(owner=self.request.user)


class SeedLotListView(OwnerSeedLotMixin, ListView):
    model = SeedLot
    context_object_name = "seedlots"
    template_name = "seedlots/seedlot_list.html"

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.GET.get("q", "").strip()
        seed_type = self.request.GET.get("seed_type", "").strip()
        season = self.request.GET.get("season", "").strip()
        storage_location = self.request.GET.get("storage", "").strip()

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(germination_notes__icontains=search)
                | Q(treatment__icontains=search)
            )
        if seed_type:
            queryset = queryset.filter(seed_type=seed_type)
        if season:
            queryset = queryset.filter(season=season)
        if storage_location:
            queryset = queryset.filter(storage_location__icontains=storage_location)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["seed_types"] = SeedLot.SeedType.choices
        context["seasons"] = SeedLot.Season.choices
        context["filters"] = {
            "q": self.request.GET.get("q", ""),
            "seed_type": self.request.GET.get("seed_type", ""),
            "season": self.request.GET.get("season", ""),
            "storage": self.request.GET.get("storage", ""),
        }
        return context


class SeedLotDetailView(OwnerSeedLotMixin, DetailView):
    model = SeedLot
    context_object_name = "seedlot"
    template_name = "seedlots/seedlot_detail.html"


class SeedLotCreateView(LoginRequiredMixin, CreateView):
    form_class = SeedLotForm
    template_name = "seedlots/seedlot_form.html"

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class SeedLotUpdateView(OwnerSeedLotMixin, UpdateView):
    model = SeedLot
    form_class = SeedLotForm
    template_name = "seedlots/seedlot_form.html"


class SeedLotDeleteView(OwnerSeedLotMixin, DeleteView):
    model = SeedLot
    template_name = "seedlots/seedlot_confirm_delete.html"
    success_url = reverse_lazy("seedlots:seedlot_list")


class SeedCalendarView(LoginRequiredMixin, TemplateView):
    template_name = "seedlots/seed_calendar.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_lots = SeedLot.objects.filter(owner=self.request.user)
        context["calendar_groups"] = [
            {
                "key": key,
                "label": label,
                "seedlots": user_lots.filter(season=key),
            }
            for key, label in SeedLot.Season.choices
        ]
        return context


@login_required
def seedlot_printable(request, pk):
    """Simple printable view; can be replaced later by real PDF generation."""
    seedlot = get_object_or_404(SeedLot, pk=pk, owner=request.user)
    return TemplateView.as_view(template_name="seedlots/seedlot_printable.html")(
        request,
        extra_context={"seedlot": seedlot},
    )
