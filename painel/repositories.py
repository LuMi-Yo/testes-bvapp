import json

from django.conf import settings


class ContasRepository:
    """Persistência em JSON. Lê o caminho a cada chamada para que
    os testes possam trocar o arquivo."""

    def listar(self):
        with open(settings.CONTAS_JSON_PATH, encoding="utf-8") as f:
            return json.load(f)

    def salvar_todas(self, contas):
        with open(settings.CONTAS_JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(contas, f, ensure_ascii=False, indent=2)