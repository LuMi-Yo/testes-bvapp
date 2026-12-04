"""
UC002 - Alteração Manual de Status de Parcelas e Contas

Objetivo: Permitir que o tesoureiro realize baixas (pagamentos) ou cancelamentos de parcelas de forma manual, garantindo as regras de bloqueio e irreversibilidade.

Requisito Base:
[RF050301] - Status de parcelas e contas

Ator:
- Tesoureiro
- Sistema

Autor: Luís Miguel Carvalho da Rocha
"""

from selenium.webdriver.common.by import By

from .base import BaseFunctionalTest, fake
from .factories import conta_com_parcelas


# 🟢 [FP] - FLUXO PRINCIPAL
# ---------------------------------------------------------------
class UC002AlteracaoStatusTest(BaseFunctionalTest):

    def test_fp_tesoureiro_paga_parcela_e_conta_vira_parcial(self):

        futuras = [
            fake.date_between(start_date="+1d", end_date="+365d") for _ in range(2)
        ]
        conta = conta_com_parcelas(futuras)
        self.seed([conta])
        cid = conta["id"]

        # 1. O tesoureiro acessa o sistema e seleciona uma conta.

        self.browser.get(f"{self.live_server_url}/contas/")

        # 2. O tesoureiro solicita a alteração do status de uma parcela para "Paga" ou "Cancelada".

        self.browser.find_element(By.ID, f"btn-pagar-{cid}-1").click()

        # 3. O sistema exibe uma tela de confirmação, detalhando a parcela selecionada, o status atual e o novo status a ser atribuído com a mensagem "Deseja confirmar a alteração?".

        self.assertEqual(self.texto("confirm-status-atual"), "Aberta")
        self.assertEqual(self.texto("confirm-novo-status"), "Paga")
        self.assertEqual(
            self.texto("confirm-mensagem"), "Deseja confirmar a alteração?"
        )

        # 4. O tesoureiro confirma a ação.

        self.browser.find_element(By.ID, "btn-confirmar").click()

        # 5. O sistema valida se a conta/parcela não se encontra previamente cancelada. [RN4]

        # 6. O sistema valida se não é uma tentativa de reverter uma parcela "Paga". [RN5]
        # 7. O sistema atualiza o status da parcela conforme a ação do tesoureiro. [RN1]
        # 8. O sistema avalia o status das demais parcelas e deriva automaticamente o novo status da Conta. [RN2]
        
        self.assertEqual(self.texto(f"parcela-{cid}-1-status"), "Paga")
        self.assertEqual(self.texto(f"parcela-{cid}-2-status"), "Aberta")
        self.assertEqual(self.texto(f"conta-{cid}-status"), "Parcial")
        
        # 9. O sistema exibe mensagem de sucesso e conclui a operação.

        self.assertIn("sucesso", self.texto("popup-mensagem"))

# 🟡 FLUXOS ALTERNATIVOS
# ---------------------------------------------------------------
# [FA1] - TENTATIVA DE ALTERAÇÃO DE CONTA CANCELADA
    def test_fa1_conta_cancelada_nao_pode_ter_parcela_alterada(self):
        futuras = [
            fake.date_between(start_date="+1d", end_date="+365d") for _ in range(2)
        ]
        conta = conta_com_parcelas(futuras)
        conta["status"] = "Cancelada"
        self.seed([conta])
        cid = conta["id"]
        
# 1. No passo 3 do [FP], se o sistema identificar que a conta se encontra com status "Cancelada":


        self.browser.get(f"{self.live_server_url}/contas/")
        self.browser.find_element(By.ID, f"btn-pagar-{cid}-1").click()

# 2. O sistema bloqueia a edição.
# 3. O sistema exibe uma mensagem informando o cancelamento da conta: "O status da conta selecionada não pode ser alterado".

        self.assertEqual(
            self.texto("popup-mensagem"),
            "O status da conta selecionada não pode ser alterado",
        )
        self.assertEqual(self.browser.find_elements(By.ID, "tela-confirmacao"), [])

# 4. O processo é encerrado sem salvar alterações.

        self.assertEqual(self.texto(f"parcela-{cid}-1-status"), "Aberta")
        self.assertEqual(self.texto(f"parcela-{cid}-2-status"), "Aberta")
        self.assertEqual(self.texto(f"conta-{cid}-status"), "Cancelada")


# [FA2] - TENTATIVA DE REVERSÃO DE PARCELA PAGA
    def test_fa2_parcela_paga_nao_pode_ser_alterada(self):
        
        futuras = [fake.date_between(start_date="+1d", end_date="+365d")
                    for _ in range(2)]
        conta = conta_com_parcelas(futuras)
        conta["parcelas"][0]["status"] = "Paga"
        conta["parcelas"][0]["pagamento"] = fake.date_between(
            start_date="-30d", end_date="today").isoformat()
        conta["status"] = "Parcial"
        self.seed([conta])
        cid = conta["id"]
        
# 1. No passo 3 do [FP], se o sistema identificar que a parcela selecionada possui status "Paga":

        self.browser.get(f"{self.live_server_url}/contas/")
        self.browser.find_element(By.ID, f"btn-cancelar-parcela-{cid}-1").click()
        
# 2. O sistema bloqueia a edição.
# 3. O sistema exibe uma mensagem informando que a parcela já está paga. [RN5]

        self.assertEqual(self.texto("popup-mensagem"),
                        "O status da parcela selecionada não pode ser alterado: a parcela já está paga.")
        

        self.assertEqual(self.browser.find_elements(By.ID, "tela-confirmacao"), [])
        self.assertEqual(self.texto(f"parcela-{cid}-1-status"), "Paga")
        self.assertEqual(self.texto(f"conta-{cid}-status"), "Parcial")
        
# [FA3] - CANCELAR ALTERAÇÃO DE STATUS
    def test_fa3_cancelar_alteracao_retorna_sem_salvar(self):
        futuras = [
            fake.date_between(start_date="+1d", end_date="+365d") for _ in range(2)
        ]
        conta = conta_com_parcelas(futuras)
        self.seed([conta])
        cid = conta["id"]

# 1. No passo 3 do [FP], o tesoureiro decide cancelar a alteração e clica no botão "Cancelar"

        self.browser.get(f"{self.live_server_url}/contas/")
        self.browser.find_element(By.ID, f"btn-pagar-{cid}-1").click()
        self.assertEqual(self.texto("confirm-status-atual"), "Aberta")
        self.assertEqual(self.texto("confirm-novo-status"), "Paga")
        self.browser.find_element(By.ID, "btn-cancelar").click()
            
# 2. O sistema interrompe a operação e retorna à tela anterior sem salvar as alterações.

        self.assertEqual(self.browser.find_elements(By.ID, "tela-confirmacao"), [])
        self.assertEqual(self.texto(f"parcela-{cid}-1-status"), "Aberta")
        self.assertEqual(self.texto(f"parcela-{cid}-2-status"), "Aberta")
        self.assertEqual(self.texto(f"conta-{cid}-status"), "Aberta")


# 🟣 REGRAS DE NEGÓCIO
# ---------------------------------------------------------------
# [RN1] - STATUS DE PARCELAS (ATRIBUIÇÃO MANUAL):
# Os status "Paga" e "Cancelada" são de atribuição exclusiva pelo tesoureiro (ou validação sistêmica de recebimento).

# [RN2] - STATUS DE CONTAS (DERIVADO):
# O status da conta deriva do status de suas parcelas:
# - Aberta: Nenhuma parcela foi paga e nenhuma está atrasada.
# - Parcial: Ao menos uma parcela está paga e as demais estão "Abertas".
# - Paga: Todas as parcelas estão pagas.
# - Cancelada: Cancelada pelo tesoureiro.

# [RN3] - RESPONSABILIDADE DE ATRIBUIÇÃO (TESOUREIRO):
# "Paga" e "Cancelada" são atribuídas EXCLUSIVAMENTE de forma manual pelo tesoureiro (ou por integração automática de recebimento em contas a receber).

# [RN4] - IRREVERSIBILIDADE DO CANCELAMENTO:
# O status "Cancelada" é permanente e irreversível, disparando o fluxo alternativo [FA1] em caso de tentativa de alteração.

# [RN5] - FLUXO DE PAGAMENTO DE PARCELAS:
# Uma parcela atrasada que é paga transita diretamente para o status "Paga". Uma parcela paga não pode, sob nenhuma hipótese, retornar para o status "Aberta" ou "Atrasada". O sistema deve bloquar a ação e exibir um popup com a mensagem: "O status da parcela selecionada não pode ser alterado: a parcela já está paga."
