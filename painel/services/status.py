from datetime import date

def parcela_esta_atrasada(parcela, hoje):
    """RN1: 'Aberta' com vencimento passado e sem pagamento."""
    vencida = date.fromisoformat(parcela["vencimento"]) < hoje
    return parcela["status"] == "Aberta" and vencida and not parcela["pagamento"]


def derivar_status_conta(conta):
    """RN2: a conta é 'Atrasada' se ao menos uma parcela estiver 'Atrasada'."""
    if any(p["status"] == "Atrasada" for p in conta["parcelas"]):
        return "Atrasada"
    return conta["status"]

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