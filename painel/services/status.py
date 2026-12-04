from datetime import date

def parcela_esta_atrasada(parcela, hoje):
    """RN1: 'Aberta' com vencimento passado e sem pagamento."""
    vencida = date.fromisoformat(parcela["vencimento"]) < hoje
    return parcela["status"] == "Aberta" and vencida and not parcela["pagamento"]


def derivar_status_conta(conta):
    """RN2 (UC001 e UC002): status da conta derivado do status das parcelas."""
    if conta["status"] == "Cancelada":
        return "Cancelada"
    if not conta["parcelas"]:
        return conta["status"]

    restantes = [p["status"] for p in conta["parcelas"]
                if p["status"] != "Cancelada"]
    if not restantes:
        return "Cancelada"
    if "Atrasada" in restantes:
        return "Atrasada"
    if all(s == "Paga" for s in restantes):
        return "Paga"
    if "Paga" in restantes:
        return "Parcial"
    return "Aberta"

def executar_varredura(contas, hoje=None):
    """UC001: marca parcelas vencidas e sem pagamento como 'Atrasada' (RN1)
    e propaga para a conta (RN2)."""
    hoje = hoje or date.today()
    for conta in contas:
        for p in conta["parcelas"]:
            if parcela_esta_atrasada(p, hoje):
                p["status"] = "Atrasada"
        conta["status"] = derivar_status_conta(conta)
    return contas

def buscar_parcela(contas, conta_id, numero):
    for conta in contas:
        if conta["id"] == conta_id:
            for parcela in conta["parcelas"]:
                if parcela["numero"] == numero:
                    return conta, parcela
    raise LookupError("Parcela não encontrada")

class AlteracaoBloqueada(Exception):
    """Alteração não permitida. A mensagem é exibida ao tesoureiro."""

def validar_alteracao(conta, parcela):
    """Bloqueia alteraÃ§Ãµes em contas canceladas e parcelas pagas."""
    if conta["status"] == "Cancelada":
        raise AlteracaoBloqueada(
            "O status da conta selecionada não pode ser alterado"
        )
    """Regras que impedem a alteração manual (FA2/RN5)."""
    if parcela["status"] == "Paga":
        raise AlteracaoBloqueada(
            "O status da parcela selecionada não pode ser alterado: a parcela já está paga.")


def alterar_status_parcela(contas, conta_id, numero, novo_status):
    """UC002: altera a parcela (RN1) e rederiva a conta (RN2)."""
    conta, parcela = buscar_parcela(contas, conta_id, numero)
    validar_alteracao(conta, parcela)
    parcela["status"] = novo_status
    conta["status"] = derivar_status_conta(conta)
    return conta, parcela
