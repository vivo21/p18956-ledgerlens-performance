from django.urls import path

from . import api


urlpatterns = [
    path("health", api.health, name="health"),
    path("workspaces/<str:slug>/summary", api.summary, name="workspace-summary"),
    path("workspaces/<str:slug>/invoices", api.invoices, name="workspace-invoices"),
]
