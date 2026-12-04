from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from ..repositories import ContasRepository
from ..services.juros import aplicar_juros_diarios
from ..services.status import (
    AlteracaoBloqueada,
    alterar_status_parcela,
    buscar_parcela,
    executar_varredura,
    validar_alteracao,
)


def listar_contas(request):
    contas = ContasRepository().listar()
    return render(request, "painel/contas.html", {"contas": contas})


@require_POST
def rotina_varredura(request):
    repo = ContasRepository()
    repo.salvar_todas(executar_varredura(repo.listar()))
    return redirect("painel:contas")


@require_POST
def rotina_juros(request):
    repo = ContasRepository()
    repo.salvar_todas(aplicar_juros_diarios(repo.listar()))
    messages.success(request, "Rotina diária de juros executada com sucesso.")
    return redirect("painel:contas")


def alterar_status(request, conta_id, numero):
    repo = ContasRepository()
    contas = repo.listar()
    try:
        conta, parcela = buscar_parcela(contas, conta_id, numero)
    except LookupError:
        raise Http404("Parcela não encontrada")
    try:
        validar_alteracao(conta, parcela)
    except AlteracaoBloqueada as erro:
        messages.error(request, str(erro))
        return redirect("painel:contas")

    novo_status = request.POST.get("novo_status") or request.GET.get("novo_status")

    if request.method == "POST":
        alterar_status_parcela(contas, conta_id, numero, novo_status)
        repo.salvar_todas(contas)
        messages.success(request, "Status da parcela alterado com sucesso.")
        return redirect("painel:contas")

    return render(
        request,
        "painel/confirmar_alteracao.html",
        {
            "conta": conta,
            "parcela": parcela,
            "novo_status": novo_status,
        },
    )
