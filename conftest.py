"""Selenium infrastructure: isolated app, independent fixtures and a visible browser."""
import hashlib
import json
import logging
import os
import re
from uuid import uuid4
from pathlib import Path
from threading import Thread

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.service import Service as EdgeService
from werkzeug.serving import make_server

from functional_tests.support import Lab, ServicesPage

ROOT = Path(__file__).resolve().parent


def pytest_addoption(parser):
    parser.addoption("--browser", choices=("chrome", "edge"), default="chrome")
    parser.addoption("--headless", action="store_true", help="Opcional; por padrão abre o navegador visível.")
    parser.addoption("--base-url", help="Usa uma instância EXISTENTE; os dados dela serão restaurados pelos testes.")
    parser.addoption("--driver-path", help="ChromeDriver/EdgeDriver local; omitir para usar Selenium Manager.")


@pytest.fixture(scope="session")
def base_url(request):
    external = request.config.getoption("--base-url")
    if external:
        yield external.rstrip("/")
        return
    from app import create_app
    application = create_app()
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    server = make_server("127.0.0.1", 0, application, threaded=True)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    store = application.extensions["lab_store"]
    store.start_scheduler()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        store.stop.set()
        store.thread.join(timeout=5)
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


@pytest.fixture(scope="session")
def download_dir():
    path = ROOT / "test-results" / "downloads"
    path.mkdir(parents=True, exist_ok=True)
    return path


@pytest.fixture(scope="session")
def browser(request, download_dir):
    os.environ.setdefault("SE_CACHE_PATH", str(ROOT / ".cache" / "selenium"))
    os.environ.setdefault("SE_AVOID_STATS", "true")
    edge = request.config.getoption("--browser") == "edge"
    options = webdriver.EdgeOptions() if edge else webdriver.ChromeOptions()
    if not edge and os.environ.get("BVAPP_CHROME_BINARY"):
        options.binary_location = os.environ["BVAPP_CHROME_BINARY"]
    if request.config.getoption("--headless"):
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1600,1100")
    options.add_argument("--lang=pt-BR")
    options.set_capability("goog:loggingPrefs", {"browser":"ALL"})
    options.add_experimental_option("prefs", {
        "download.default_directory": str(download_dir), "download.prompt_for_download": False,
        "download.directory_upgrade": True, "plugins.always_open_pdf_externally": True,
        "profile.default_content_setting_values.automatic_downloads": 1,
    })
    executable = request.config.getoption("--driver-path")
    service = (EdgeService if edge else ChromeService)(executable_path=executable) if executable else None
    kwargs = {"options": options}
    if service:
        kwargs["service"] = service
    driver = (webdriver.Edge if edge else webdriver.Chrome)(**kwargs)
    driver.set_page_load_timeout(30)
    driver.set_script_timeout(20)
    try:
        yield driver
    finally:
        driver.quit()


@pytest.fixture
def lab(base_url):
    return Lab(base_url)


@pytest.fixture
def ui(browser, base_url, download_dir, lab, request):
    # Each test chooses its own named pack. This reset also clears previous injected faults.
    lab.reset("vazio")
    case_downloads = download_dir / ("case-"+uuid4().hex)
    case_downloads.mkdir()
    browser.execute_cdp_cmd("Browser.setDownloadBehavior", {"behavior":"allow", "downloadPath":str(case_downloads)})
    page = ServicesPage(browser, base_url, case_downloads)
    request.node.ui = page
    browser.get(base_url + "/login")
    page.wait_visible("#login-form")
    page.select("#user_id", "G01")
    page.click("#login-form button[type=submit]")
    page.wait_list()
    yield page


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.failed and hasattr(item, "ui"):
        name = re.sub(r"[^A-Za-z0-9_.-]", "_", item.name[:75])
        suffix = hashlib.sha256(item.nodeid.encode()).hexdigest()[:8]
        folder = ROOT / "test-results" / "failures" / (name+"-"+suffix)
        folder.mkdir(parents=True, exist_ok=True)
        try:
            item.ui.driver.save_screenshot(str(folder / "screenshot.png"))
            (folder / "page.html").write_text(item.ui.driver.page_source, encoding="utf-8")
            (folder / "context.json").write_text(json.dumps({"test":item.nodeid,"url":item.ui.driver.current_url}, indent=2), encoding="utf-8")
        except Exception:
            logging.exception("Não foi possível salvar todas as evidências da falha")
