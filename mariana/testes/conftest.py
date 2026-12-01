"""Navegador de Mariana; mantém a infraestrutura de Luca intacta."""
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.service import Service as EdgeService


@pytest.fixture(scope="session")
def browser(request, download_dir):
    edge = request.config.getoption("--browser") == "edge"
    options = webdriver.EdgeOptions() if edge else webdriver.ChromeOptions()
    if request.config.getoption("--headless"):
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1600,1100")
    options.add_argument("--lang=pt-BR")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.set_capability("goog:loggingPrefs", {"browser": "ALL"})
    options.add_experimental_option("prefs", {
        "download.default_directory": str(download_dir),
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "plugins.always_open_pdf_externally": True,
        "profile.default_content_setting_values.automatic_downloads": 1,
    })
    executable = request.config.getoption("--driver-path")
    service_type = EdgeService if edge else ChromeService
    kwargs = {"options": options}
    if executable:
        kwargs["service"] = service_type(executable_path=executable)
    driver = (webdriver.Edge if edge else webdriver.Chrome)(**kwargs)
    driver.set_page_load_timeout(30)
    driver.set_script_timeout(20)
    try:
        yield driver
    finally:
        driver.quit()
