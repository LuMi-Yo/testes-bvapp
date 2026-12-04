from datetime import date


def executar_varredura(contas, hoje=None):
    """UC001: marca parcelas vencidas e sem pagamento como 'Atrasada' (RN1)
    e propaga para a conta (RN2)."""
    hoje = hoje or date.today()
    for conta in contas:
        for p in conta["parcelas"]:
            vencida = date.fromisoformat(p["vencimento"]) < hoje
            if p["status"] == "Aberta" and vencida and not p["pagamento"]:
                p["status"] = "Atrasada"
        if any(p["status"] == "Atrasada" for p in conta["parcelas"]):
            conta["status"] = "Atrasada"
    return contas