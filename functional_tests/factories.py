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