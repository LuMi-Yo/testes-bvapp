'''
UC003 - Juros por atraso

Objetivo: Verificar se a rotina diária identifica parcelas em atraso (de cobranças e contas a pagar) e aplica os juros (simples ou compostos) corretamente.

Requisito Base:
[RF050302] - Juros por atraso

Ator:
- Sistema (Rotina de Backend)

Autor: Luís Miguel Carvalho da Rocha
'''


# 🟢 [FP] - FLUXO PRINCIPAL
# ---------------------------------------------------------------
# 1. A rotina diária é acionada pelo sistema.
# 2. O sistema busca todas as parcelas de contas a pagar e cobranças com status "Atrasada".
# 3. O sistema verifica se os dias de atraso superaram o número de dias de carência configurado. [RN1]
# 4. O sistema calcula os juros do dia, aplicando o tipo de juros (simples ou composto) e a taxa percentual definida.
# 5. O sistema atualiza o "Valor Atualizado" da parcela somando os juros, preservando intacto o "Valor Original". [RN2]
# 6. O sistema disponibiliza ambos os valores (original e atualizado) para exibição. [RN3]

# 🟣 REGRAS DE NEGÓCIO
# ---------------------------------------------------------------
# [RN1] INCIDÊNCIA DOS JUROS:
# Os juros passam a incidir após um número de dias de atraso configurável pelo tesoureiro.

# [RN2] RECÁLCULO E PRESERVAÇÃO:
# A rotina diária recalcula o valor atualizado de cada parcela atrasada, somando os juros do dia. O valor original é sempre preservado.

# [RN3] EXIBIÇÃO DE VALORES:
# O valor original e o valor atualizado são exibidos nas listagens e nos detalhes.

from datetime import date, timedelta
from selenium.webdriver.common.by import By
from .base import BaseFunctionalTest


class UC003JurosPorAtrasoTest(BaseFunctionalTest):
    def test_fp_rotina_aplica_juros_simples_e_compostos_apos_carencia(self):
        hoje = date.today()

        def conta_configurada(conta_id, descricao, status, vencimento, tipo, carencia):
            return {
                "id": conta_id,
                "descricao": descricao,
                "status": status,
                "taxa_juros": 1.0,
                "tipo_juros": tipo,
                "carencia_dias": carencia,
                "parcelas": [{
                    "numero": 1,
                    "vencimento": vencimento.isoformat(),
                    "valor": 100.0,
                    "valor_atualizado": 100.0,
                    "pagamento": None,
                    "status": "Atrasada" if status == "Atrasada" else "Aberta",
                }],
            }

        simples = conta_configurada(
            301, "Conta juros simples", "Atrasada", hoje - timedelta(days=3), "simples", 2
        )
        composto = conta_configurada(
            302, "Conta juros compostos", "Atrasada", hoje - timedelta(days=3), "composto", 2
        )
        em_carencia = conta_configurada(
            303, "Conta em car?ncia", "Atrasada", hoje - timedelta(days=2), "simples", 2
        )
        futura = conta_configurada(
            304, "Conta futura", "Aberta", hoje + timedelta(days=1), "composto", 0
        )
        self.seed([simples, composto, em_carencia, futura])

        self.browser.get(f"{self.live_server_url}/contas/")
        self.browser.find_element(By.ID, "btn-aplicar-juros").click()
        self.browser.find_element(By.ID, "btn-aplicar-juros").click()

        self.assertEqual(self.texto("parcela-301-1-valor-original"), "100.00")
        self.assertEqual(self.texto("parcela-301-1-valor-atualizado"), "102.00")
        self.assertEqual(self.texto("parcela-302-1-valor-original"), "100.00")
        self.assertEqual(self.texto("parcela-302-1-valor-atualizado"), "102.01")
        self.assertEqual(self.texto("parcela-303-1-valor-atualizado"), "100.00")
        self.assertEqual(self.texto("parcela-304-1-valor-atualizado"), "100.00")
        for conta_id in (301, 302, 303, 304):
            self.assertEqual(self.texto(f"parcela-{conta_id}-1-valor-original"), "100.00")
