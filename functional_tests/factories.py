from .base import fake


def conta_com_parcelas(vencimentos):
    """Monta uma conta com uma parcela 'Aberta' para cada data informada."""
    return {
        "id": fake.random_int(min=1, max=9999),
        "descricao": fake.company(),
        "status": "Aberta",
        "parcelas": [
            {
                "numero": i + 1,
                "vencimento": venc.isoformat(),
                "valor": fake.pyfloat(min_value=50, max_value=5000, right_digits=2),
                "pagamento": None,
                "status": "Aberta",
            }
            for i, venc in enumerate(vencimentos)
        ],
    }


def conta_com_juros(
    conta_id,
    descricao,
    vencimento,
    tipo_juros,
    carencia_dias,
    status="Atrasada",
    taxa_juros=1.0,
    valor=100.0,
):
    """Cria cenario UC003 com configuracao de juros explicita."""
    return {
        "id": conta_id,
        "descricao": descricao,
        "status": status,
        "taxa_juros": taxa_juros,
        "tipo_juros": tipo_juros,
        "carencia_dias": carencia_dias,
        "parcelas": [
            {
                "numero": 1,
                "vencimento": vencimento.isoformat(),
                "valor": valor,
                "valor_atualizado": valor,
                "pagamento": None,
                "status": "Atrasada" if status == "Atrasada" else "Aberta",
            }
        ],
    }
