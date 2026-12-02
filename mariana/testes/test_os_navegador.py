"""UC001/UC002: interação real com a interface independente de Mariana."""
import tempfile
import unittest
from pathlib import Path
from threading import Thread

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support.ui import Select
from werkzeug.serving import make_server

from mariana.projeto_os.app import create_app


class NavegadorOSTest(unittest.TestCase):
    def test_detalhes_ativos_conta_e_status_na_interface(self):
        with tempfile.TemporaryDirectory() as folder:
            app = create_app(Path(folder) / "ordens.json")
            payload = {"descricao": "Limpeza programada dos paineis", "servico_id": "S01",
                       "prestador_id": "P01", "custo": "150", "data_abertura": "2026-11-02",
                       "data_prevista": "2026-11-05"}
            self.assertEqual(app.test_client().post("/api/ordens", json=payload).status_code, 201)
            server = make_server("127.0.0.1", 0, app)
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            options = webdriver.ChromeOptions()
            options.add_argument("--headless=new")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            cached = Path(__file__).resolve().parents[2] / ".cache" / "selenium" / "chromedriver" / "win64" / "158.0.8127.88" / "chromedriver.exe"
            driver = None
            try:
                driver = webdriver.Chrome(service=ChromeService(str(cached)) if cached.exists() else None,
                                          options=options)
                driver.get(f"http://127.0.0.1:{server.server_port}/")
                wait = WebDriverWait(driver, 10)
                wait.until(lambda d: "OS-0001" in d.find_element(By.CSS_SELECTOR, "#ordens tbody").text)
                driver.find_element(By.XPATH, "//tr[td[contains(., 'OS-0001')]]//button[.='Detalhes']").click()
                wait.until(lambda d: "PAINEL-001" in d.find_element(By.ID, "detalhes").text)
                self.assertIn("Nenhuma conta associada", driver.find_element(By.ID, "detalhes").text)
                Select(driver.find_element(By.ID, "status-os")).select_by_visible_text("Em andamento")
                driver.find_element(By.ID, "alterar-status").click()
                wait.until(lambda d: "Em andamento" in d.find_element(By.CSS_SELECTOR, "#ordens tbody").text)
            finally:
                if driver:
                    driver.quit()
                server.shutdown()
                thread.join(timeout=5)

    def test_cadastrar_consultar_e_filtrar_na_interface(self):
        with tempfile.TemporaryDirectory() as folder:
            server = make_server("127.0.0.1", 0, create_app(Path(folder) / "ordens.json"))
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            options = webdriver.ChromeOptions()
            options.add_argument("--headless=new")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--window-size=1280,900")
            options.add_experimental_option("prefs", {"download.default_directory": folder,
                                                        "download.prompt_for_download": False,
                                                        "plugins.always_open_pdf_externally": True})
            driver = None
            try:
                cached = Path(__file__).resolve().parents[2] / ".cache" / "selenium" / "chromedriver" / "win64" / "158.0.8127.88" / "chromedriver.exe"
                driver = webdriver.Chrome(service=ChromeService(str(cached)) if cached.exists() else None,
                                          options=options)
                driver.get(f"http://127.0.0.1:{server.server_port}/")
                driver.find_element(By.NAME, "descricao").send_keys("Limpeza programada dos paineis")
                driver.find_element(By.NAME, "custo").send_keys("150")
                for name, value in (("data_abertura", "2026-11-02"), ("data_prevista", "2026-11-05")):
                    driver.execute_script("arguments[0].value=arguments[1]", driver.find_element(By.NAME, name), value)
                driver.find_element(By.CSS_SELECTOR, '#form-ordem button[type="submit"]').click()
                wait = WebDriverWait(driver, 10)
                wait.until(lambda d: "OS-0001" in d.find_element(By.CSS_SELECTOR, "#ordens tbody").text)
                driver.find_element(By.ID, "busca").send_keys("OS-0001")
                driver.find_element(By.ID, "consultar").click()
                self.assertIn("OS-0001", driver.find_element(By.CSS_SELECTOR, "#ordens tbody").text)
                Select(driver.find_element(By.ID, "status")).select_by_visible_text("Aberta")
                driver.find_element(By.ID, "consultar").click()
                wait.until(lambda d: "OS-0001" in d.find_element(By.CSS_SELECTOR, "#ordens tbody").text)
                driver.find_element(By.ID, "exportar-pdf").click()
                pdf = Path(folder) / "ordens_servico.pdf"
                wait.until(lambda d: pdf.exists())
                self.assertTrue(pdf.read_bytes().startswith(b"%PDF"))
                driver.find_element(By.XPATH, "//tr[td[contains(., 'OS-0001')]]//button[.='Editar']").click()
                field = driver.find_element(By.NAME, "descricao")
                field.clear()
                field.send_keys("Limpeza revisada dos paineis")
                driver.find_element(By.CSS_SELECTOR, '#form-ordem button[type="submit"]').click()
                wait.until(lambda d: "Limpeza revisada" in d.find_element(By.CSS_SELECTOR, "#ordens tbody").text)
                driver.find_element(By.XPATH, "//tr[td[contains(., 'OS-0001')]]//button[.='Excluir']").click()
                driver.switch_to.alert.accept()
                wait.until(lambda d: "OS-0001" not in d.find_element(By.CSS_SELECTOR, "#ordens tbody").text)
            finally:
                if driver:
                    driver.quit()
                server.shutdown()
                thread.join(timeout=5)
