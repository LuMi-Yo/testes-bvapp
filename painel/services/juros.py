from datetime import date
from decimal import Decimal, ROUND_HALF_UP


CENTAVO = Decimal("0.01")


def aplicar_juros_diarios(contas, hoje=None):
    """Atualiza parcelas atrasadas conforme a configuração de juros da conta."""
    hoje = hoje or date.today()

    for conta in contas:
        if not all(
            chave in conta for chave in ("taxa_juros", "tipo_juros", "carencia_dias")
        ):
            continue

        taxa = Decimal(str(conta["taxa_juros"])) / Decimal("100")
        tipo = conta["tipo_juros"].lower()
        carencia = int(conta["carencia_dias"])
        if tipo not in ("simples", "composto"):
            continue

        for parcela in conta["parcelas"]:
            if parcela["status"] != "Atrasada" or parcela["pagamento"]:
                continue

            dias_atraso = (hoje - date.fromisoformat(parcela["vencimento"])).days
            if dias_atraso <= carencia:
                continue

            valor_original = Decimal(str(parcela["valor"]))
            valor_atualizado = Decimal(
                str(parcela.get("valor_atualizado", parcela["valor"]))
            )
            if tipo == "simples":
                valor_atualizado += valor_original * taxa
            else:
                valor_atualizado *= Decimal("1") + taxa

            parcela["valor_atualizado"] = float(
                valor_atualizado.quantize(CENTAVO, rounding=ROUND_HALF_UP)
            )

    return contas
