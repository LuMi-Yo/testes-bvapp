from django.urls import path

from .views import contas

app_name = "painel"

urlpatterns = [
    path("contas/", contas.listar_contas, name="contas"),
    path("rotina/varredura/", contas.rotina_varredura, name="rotina_varredura"),
    path("contas/<int:conta_id>/parcelas/<int:numero>/alterar/", contas.alterar_status, name="alterar_status"),
]