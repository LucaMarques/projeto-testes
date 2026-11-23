"""Preparation and UI operations. Expectations belong to the scenarios, not this module."""
import csv
import json
from pathlib import Path
from urllib.request import Request, urlopen

from pypdf import PdfReader
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


class Lab:
    """Only preparation/evidence calls: never substitutes a tested business action."""
    def __init__(self, base_url):
        self.base_url = base_url

    def call(self, path, method="GET", data=None):
        request = Request(self.base_url+"/api/lab"+path, method=method,
                          data=json.dumps(data).encode() if data is not None else None,
                          headers={"Content-Type":"application/json"})
        with urlopen(request, timeout=20) as response:
            return json.load(response)

    def reset(self, preset):
        self.call("/reset", "POST", {"preset":preset})

    def state(self):
        return self.call("")["state"]

    def replace(self, data):
        self.call("/state", "PUT", data)

    def prepare(self, mutate):
        data = self.state()
        mutate(data)
        self.replace(data)

    def fault(self, operation):
        self.call("/fault", "POST", {"operation":operation,"count":1})

    def clock(self, value):
        self.call("/config", "POST", {"clock":value})


class ServicesPage:
    def __init__(self, driver, base_url, downloads):
        self.driver, self.base_url, self.downloads = driver, base_url, downloads
        self.wait = WebDriverWait(driver, 12, poll_frequency=0.1)

    def wait_visible(self, selector):
        return self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, selector)))

    def click(self, selector):
        element = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
        element.click()

    def fill(self, selector, value):
        element = self.wait_visible(selector)
        if element.get_attribute("type") == "date":
            # HTML date controls vary by OS/locale. Set only the input value and dispatch
            # input/change; the save/filter action is still a real WebDriver click.
            self.driver.execute_script("arguments[0].value=arguments[1];arguments[0].dispatchEvent(new Event('input',{bubbles:true}));arguments[0].dispatchEvent(new Event('change',{bubbles:true}));", element, value or "")
        else:
            element.clear()
            if value is not None and str(value):
                element.send_keys(str(value))

    def select(self, selector, value):
        select = Select(self.wait_visible(selector))
        for option in select.options:
            if option.get_attribute("value") == str(value):
                select.select_by_visible_text(option.text)
                return
        raise AssertionError(f"Opção {value!r} ausente em {selector}")

    def gone(self, selector):
        self.wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, selector)))

    def text(self, selector):
        return self.wait_visible(selector).text

    def open(self, query=""):
        self.driver.get(self.base_url+"/servicos"+query)
        self.wait_list()

    def wait_list(self):
        self.wait_visible("#list-content table")
        self.gone("#list-content .loading")

    def list_action(self, action, error=False):
        old = self.driver.find_element(By.CSS_SELECTOR, "#list-content table")
        action()
        self.wait.until(EC.staleness_of(old))
        if error:
            self.wait_visible("#list-content .error")
        else:
            self.wait_list()

    def ids(self):
        self.wait_list()
        return [row.get_attribute("data-record-id") for row in self.driver.find_elements(By.CSS_SELECTOR,"#list-content tbody tr")]

    def row(self, id):
        return self.wait_visible(f'#list-content tr[data-record-id="{id}"]')

    def row_action(self, id, action):
        self.click(f'#list-content tr[data-record-id="{id}"] [data-action="{action}"]')

    def page_size(self, size):
        self.list_action(lambda:self.select("#page-size",size))

    def next_page(self):
        self.list_action(lambda:self.click('.pagination button[data-action="page"]:last-child'))

    def all_ids(self):
        result = self.ids()
        while self.driver.find_element(By.CSS_SELECTOR,'.pagination button:last-child').is_enabled():
            self.next_page()
            result.extend(self.ids())
        return result

    def search(self, value, error=False):
        self.fill("#busca",value)
        self.list_action(lambda:self.click('#search-form button[type=submit]'),error)

    def filters(self, error=False, **values):
        if not self.driver.find_element(By.ID,"filter-form").is_displayed():
            self.click('[data-action="toggle-filters"]')
        for name,value in values.items():
            element=self.driver.find_element(By.CSS_SELECTOR,f'#filter-form [name="{name}"]')
            if element.tag_name=="select":
                self.select(f'#filter-form [name="{name}"]',value)
            else:
                self.fill(f'#filter-form [name="{name}"]',value)
        self.list_action(lambda:self.click('#filter-form button[type=submit]'),error)

    def clear_filters(self):
        self.list_action(lambda:self.click('[data-action="clear-filters"]'))

    def sort(self, key, direction):
        selector=f'th button[data-key="{key}"]'
        target="ascending" if direction=="asc" else "descending"
        for _ in range(2):
            header=self.driver.find_element(By.CSS_SELECTOR,selector).find_element(By.XPATH,"..")
            if header.get_attribute("aria-sort")==target:
                return
            self.list_action(lambda:self.click(selector))
        assert self.driver.find_element(By.CSS_SELECTOR,selector).find_element(By.XPATH,"..").get_attribute("aria-sort")==target

    def edit(self, id=None):
        self.click('[data-action="create"]') if id is None else self.row_action(id,"edit")
        self.wait_visible("#record-form")

    def form(self, **fields):
        for name,value in fields.items():
            if name=="ativos":
                for checkbox in self.driver.find_elements(By.CSS_SELECTOR,'#record-form input[name="ativos"]'):
                    if checkbox.is_selected() != (checkbox.get_attribute("value") in value):
                        checkbox.click()
            else:
                selector=f'#record-form [name="{name}"]'
                element=self.driver.find_element(By.CSS_SELECTOR,selector)
                self.select(selector,value) if element.tag_name=="select" else self.fill(selector,value)

    def valid_form(self, **overrides):
        values=dict(nome="  Inspeção do motor  ", descricao="  Conferir proteção  ", tipo_servico_id="T01",
                    recorrencia="recorrente",quantidade=1,unidade="7",ativos=["A01"],data_inicio="2026-11-01",data_ultima_realizacao="")
        self.form(**(values|overrides))

    def save(self, error=False):
        self.click('#record-form button[type=submit]')
        if error:
            self.wait.until(lambda d: d.find_element(By.CSS_SELECTOR,"#record-form .inline-error").text)
        else:
            self.gone("#editor[open]")
            self.wait_list()

    def confirm(self, error=False):
        self.wait_visible("#confirmation")
        self.click("#confirm-submit")
        if error:
            self.wait.until(lambda d: d.find_element(By.CSS_SELECTOR,"#confirmation .inline-error").text)
        else:
            self.gone("#confirmation[open]")
            self.wait_list()

    def detail(self, id):
        self.row_action(id,"detail")
        self.wait_detail()

    def wait_detail(self):
        self.wait_visible("#details[open]")
        self.gone("#detail-body .loading")
        self.wait.until(lambda d: d.find_element(By.ID,"detail-body").text.strip())

    def detail_tab(self, tab):
        self.click(f'#details [data-tab="{tab}"]')
        self.wait_detail()

    def details(self):
        self.wait_visible("#detail-body dl")
        labels=self.driver.find_elements(By.CSS_SELECTOR,"#detail-body dt")
        values=self.driver.find_elements(By.CSS_SELECTOR,"#detail-body dd")
        return dict(zip([e.text for e in labels],[e.text for e in values]))

    def expand_assets(self):
        self.wait_detail()
        for group in self.driver.find_elements(By.CSS_SELECTOR,"#detail-body details"):
            if not group.get_attribute("open"):
                group.find_element(By.TAG_NAME,"summary").click()

    def request(self, path, method="GET", payload=None):
        """Technical steps explicitly present in the scenarios; uses browser cookies."""
        result=self.driver.execute_async_script("""
            const [path,method,payload,done]=arguments;
            fetch(path,{method,headers:method==='GET'?{}:{'Content-Type':'application/json'},
                body:method==='GET'?undefined:JSON.stringify(payload)})
              .then(async r=>done({status:r.status,type:r.headers.get('Content-Type'),body:await r.text()}))
              .catch(e=>done({error:String(e)}));
        """,path,method,payload)
        assert "error" not in result, result
        if "application/json" in (result["type"] or ""):
            result["json"]=json.loads(result["body"])
        return result

    def download(self, format="pdf", individual=False, error=False):
        before={p.name for p in self.downloads.iterdir()}
        # Clear only this test's previous notice, so success/error cannot be stale.
        self.driver.execute_script("document.querySelector('#notice').hidden=true")
        if individual:
            self.click('[data-action="export-individual"]')
        else:
            self.click('[data-action="export"]')
            self.select("#export-format",format)
            self.click('#export-form button[type=submit]')
        if error:
            self.wait_visible('#notice[data-error="true"]')
            self.gone("#busy[open]")
            # Response has completed; no blob/anchor is created for an error.
            assert {p.name for p in self.downloads.iterdir()}==before
            return None
        self.wait_visible('#notice[data-error="false"]')
        self.gone("#busy[open]")
        def complete(_):
            new=[p for p in self.downloads.iterdir() if p.name not in before]
            if any(p.suffix in (".crdownload",".tmp") for p in new):
                return False
            return next((p for p in new if p.suffix=="."+format and p.stat().st_size>0),False)
        try:
            return self.wait.until(complete)
        except TimeoutException as error:
            original = self.driver.current_window_handle
            try:
                self.driver.switch_to.new_window("tab")
                scheme = "edge" if self.driver.capabilities["browserName"] == "MicrosoftEdge" else "chrome"
                self.driver.get(scheme+"://downloads/")
                downloads = self.driver.execute_script("return document.querySelector('downloads-manager')?.shadowRoot?.querySelector('#downloadsList')?.items || []")
                logs = self.driver.get_log("browser")
            finally:
                self.driver.close()
                self.driver.switch_to.window(original)
            raise AssertionError(f"Download não concluído em {self.downloads}. Navegador: {downloads}. Console: {logs}") from error


def pdf_text(path):
    assert Path(path).read_bytes().startswith(b"%PDF-")
    return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)


def csv_rows(path):
    with Path(path).open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream,delimiter=";"))


def business_state(data):
    return {key:data[key] for key in ("servicos","ordens","auditoria")}


def assert_no_internal_error(text):
    assert not any(term in text.lower() for term in ("traceback","exception","sqlalchemy","file \""))
