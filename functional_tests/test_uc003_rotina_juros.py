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
from .factories import conta_com_juros


class UC003JurosPorAtrasoTest(BaseFunctionalTest):
    def test_fp_rotina_aplica_juros_simples_e_compostos_apos_carencia(self):
        hoje = date.today()
        contas = [
            conta_com_juros(
                301, "Conta juros simples", hoje - timedelta(days=3), "simples", 2
            ),
            conta_com_juros(
                302, "Conta juros compostos", hoje - timedelta(days=3), "composto", 2
            ),
            conta_com_juros(
                303, "Conta em carencia", hoje - timedelta(days=2), "simples", 2
            ),
            conta_com_juros(
                304,
                "Conta futura",
                hoje + timedelta(days=1),
                "composto",
                0,
                status="Aberta",
            ),
        ]
        self.seed(contas)

        # Duas execucoes distinguem juros simples e compostos.
        self.browser.get(f"{self.live_server_url}/contas/")
        self.browser.find_element(By.ID, "btn-aplicar-juros").click()
        self.browser.find_element(By.ID, "btn-aplicar-juros").click()

        # Carencia e vencimento futuro impedem a cobranca de juros.
        self.assertEqual(self.texto("parcela-303-1-valor-atualizado"), "100.00")
        self.assertEqual(self.texto("parcela-304-1-valor-atualizado"), "100.00")

        # Simples usa o valor original; composto usa o valor atualizado.
        self.assertEqual(self.texto("parcela-301-1-valor-original"), "100.00")
        self.assertEqual(self.texto("parcela-301-1-valor-atualizado"), "102.00")
        self.assertEqual(self.texto("parcela-302-1-valor-original"), "100.00")
        self.assertEqual(self.texto("parcela-302-1-valor-atualizado"), "102.01")
        for conta_id in (301, 302, 303, 304):
            self.assertEqual(self.texto(f"parcela-{conta_id}-1-valor-original"), "100.00")
