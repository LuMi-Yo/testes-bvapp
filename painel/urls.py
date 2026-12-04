from django.urls import path

from .views import contas

app_name = "painel"

urlpatterns = [
    path("contas/", contas.listar_contas, name="contas"),
    path("rotina/varredura/", contas.rotina_varredura, name="rotina_varredura"),
]