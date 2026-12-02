def preparar(lab, preset):
    lab.reset(preset)
    lab.call("/config", "POST", {"scheduler_enabled": False})


def executar(lab):
    return lab.call("/run", "POST", {})


def abrir_feed(ui):
    ui.driver.get(ui.base_url + "/area-cooperado/feed-alertas")
