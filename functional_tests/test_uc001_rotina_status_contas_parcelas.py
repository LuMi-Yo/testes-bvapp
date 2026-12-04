'''
UC001 - Atualização Automática de Status de Parcelas e Contas

Objetivo: Garantir a transição correta e automática do status de parcelas e contas para "Atrasada" quando o vencimento é ultrapassado sem pagamento.

Requisito Base:
[RF050301] - Status de parcelas e contas

Ator:
- Sistema (Rotina de Backend)

Autor: Luís Miguel Carvalho da Rocha
'''

from selenium.webdriver.common.by import By

from .base import BaseFunctionalTest, fake
from .factories import conta_com_parcelas

class UC001RotinaStatusTest(BaseFunctionalTest):

# 🟢 [FP] - FLUXO PRINCIPAL
    def test_fp_parcela_vencida_sem_pagamento_vira_atrasada_e_conta_tambem(self):
        vencida = fake.date_between(start_date="-365d", end_date="-1d")
        no_prazo = fake.date_between(start_date="+1d", end_date="+365d")
        conta = conta_com_parcelas([vencida, no_prazo])
        
        self.seed([conta])
        cid = conta["id"]
# ---------------------------------------------------------------
# 1. O sistema executa a varredura diária de verificação de vencimentos.

        self.browser.get(f"{self.live_server_url}/contas/")
        self.browser.find_element(By.ID, "btn-executar-varredura").click()

# 2. O sistema identifica as parcelas com status "Aberta" cujo vencimento já passou e não possuem pagamento.

        p1 = self.browser.find_element(By.ID, f"parcela-{cid}-1-status").text
        self.assertEqual(p1, "Atrasada")

# 3. O sistema atualiza o status dessa parcela automaticamente para "Atrasada". [RN1]

        p2 = self.browser.find_element(By.ID, f"parcela-{cid}-2-status").text
        self.assertEqual(p2, "Aberta")

# 4. O sistema atualiza o status da conta correspondente para "Atrasada". [RN2]

        status_conta = self.browser.find_element(By.ID, f"conta-{cid}-status").text
        self.assertEqual(status_conta, "Atrasada")


# 🟣 REGRAS DE NEGÓCIO
# ---------------------------------------------------------------
# [RN1] - STATUS DE PARCELAS:
# Os status permitidos para parcelas são estritamente: Aberta, Atrasada, Paga e Cancelada. "Aberta" é o padrão ao ser criada (vencimento ainda não passou), e "Atrasada" ocorre quando o vencimento passou sem pagamento.

# [RN2] - STATUS DE CONTAS (DERIVADO):
# O status da conta é derivado exclusivamente do status de suas parcelas. Para ser "Atrasada", pelo menos uma de suas parcelas deve possuir o status "Atrasada". 

# [RN3] - RESPONSABILIDADE DE ATRIBUIÇÃO (SISTEMA):
# Os status "Aberta" e "Atrasada" são atribuídos EXCLUSIVAMENTE de forma automática por rotina diária do sistema.