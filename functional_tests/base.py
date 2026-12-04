import json
import os
import tempfile
from pathlib import Path

from django.test import LiveServerTestCase, override_settings
from faker import Faker
from selenium import webdriver
from selenium.webdriver.firefox.options import Options

from selenium.webdriver.common.by import By

fake = Faker("pt_BR")
Faker.seed(1234)  # mesma sequência a cada execução: falhas são reproduzíveis

SNAP_FIREFOX = "/snap/firefox/current/usr/lib/firefox/firefox"


class BaseFunctionalTest(LiveServerTestCase):
    """Classe base: cada teste ganha um JSON temporário e um navegador novo."""

    def setUp(self):
        # JSON temporário: o teste nunca mexe no data/contas.json real
        self.arquivo = Path(tempfile.mkdtemp()) / "contas.json"
        self.arquivo.write_text("[]", encoding="utf-8")

        override = override_settings(CONTAS_JSON_PATH=self.arquivo)
        override.enable()
        self.addCleanup(override.disable)

        # Navegador (o if cobre o Firefox instalado via snap no Ubuntu)
        options = Options()
        if os.path.exists(SNAP_FIREFOX):
            options.binary_location = SNAP_FIREFOX
        # options.add_argument("-headless")  # descomente para esconder a janela
        self.browser = webdriver.Firefox(options=options)
        self.browser.implicitly_wait(3)
        self.addCleanup(self.browser.quit)

    def seed(self, contas):
        """Grava o cenário inicial no JSON (o 'Dado que' do teste)."""
        self.arquivo.write_text(json.dumps(contas), encoding="utf-8")
        
    def texto(self, element_id):
        """Texto do elemento com esse id (atalho para os asserts)."""
        return self.browser.find_element(By.ID, element_id).text