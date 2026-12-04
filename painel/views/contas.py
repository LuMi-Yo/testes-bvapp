from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from ..repositories import ContasRepository
from ..services.status import executar_varredura


def listar_contas(request):
    contas = ContasRepository().listar()
    return render(request, "painel/contas.html", {"contas": contas})


@require_POST
def rotina_varredura(request):
    repo = ContasRepository()
    repo.salvar_todas(executar_varredura(repo.listar()))
    return redirect("painel:contas")