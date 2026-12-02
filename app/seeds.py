"""Independent, deterministic data packs. All names and identifiers are fictitious."""
from copy import deepcopy

PERMISSIONS = [
    "SERVICO_LISTAR", "SERVICO_VISUALIZAR", "SERVICO_ADICIONAR", "SERVICO_EDITAR", "SERVICO_EXCLUIR",
    "OS_LISTAR", "OS_VISUALIZAR", "OS_ADICIONAR", "OS_EDITAR", "OS_EXCLUIR",
    "ATIVO_VISUALIZAR", "CONTA_VISUALIZAR", "ALERTA_VISUALIZAR",
]
PRESETS = {
    "demonstracao": "Demonstração integrada",
    "vazio": "Base vazia (dados de apoio mantidos)",
    "luca_cadastro": "Luca · cadastro, edição e remoção",
    "luca_ordenacao": "Luca · R01–R05 / ordenação",
    "luca_filtros": "Luca · F01–F07 / busca e filtros",
    "luca_datas": "Luca · D01–D05 / limites de datas",
    "luca_detalhes": "Luca · V01 e relações / próxima execução",
    "luca_exportacao": "Luca · E01–E07 / exportação da lista",
    "luca_individual": "Luca · 901–903 / PDF individual",
    "mariana_consulta": "Mariana · 12 OS e registros de controle",
    "mariana_detalhes": "Mariana · contas, pagamentos, ativos e status",
    "mariana_indicadores": "Mariana · 11 OS em cada status",
    "ryan_rotina": "Ryan · cálculo, janela e agendador",
    "ryan_calculo": "Ryan · última OS executada / 23 e 25 de novembro",
    "ryan_duplicidade": "Ryan · dois serviços no mesmo período",
    "ryan_feed": "Ryan · notificações, leitura e destinos",
    "thatyane_manter": "Thatyane · UC001 / manter tipos de serviço",
    "thatyane_consulta": "Thatyane · UC002 / 25 tipos, busca e exportação",
    "thatyane_detalhes": "Thatyane · UC003–UC004 / detalhes, PDF e status",
}


def service(id, nome, **values):
    return dict(id=id, nome=nome, descricao="Conferir proteção", tipo_servico_id="T01",
                periodicidade=7, status="Ativo", data_inicio="2026-11-01",
                data_ultima_realizacao=None, created_at="2026-10-20T12:00:00+00:00",
                usuario_solicitante_id="G01", ativos=[], deletado=False) | values


def order(id, servico_id="S01", **values):
    return dict(id=id, servico_id=servico_id, descricao="Limpeza programada dos painéis do bloco A",
                prestador_id="P01", usuario_solicitante_id="G01", custo="150.00",
                data_abertura="2026-11-02", data_prevista="2026-11-05", data_conclusao=None,
                created_at="2026-11-01T12:00:00+00:00", status="Aberta", deletado=False) | values


def seed(name):
    if name not in PRESETS:
        raise ValueError("Massa de dados desconhecida.")
    users = {id: dict(id=id, nome=nome, email=id.lower()+"@exemplo.test", ativo=True,
                     perfis=perfis, permissoes=PERMISSIONS.copy())
             for id, nome, perfis in [("G01", "Gestora Ana", ["Gestor Técnico"]),
                                      ("G02", "Gestor Bruno", ["Gestor Técnico"]),
                                      ("U01", "Solicitante Carlos", ["Cooperado"]),
                                      ("U02", "Técnica Diana", ["Técnico"])]}
    assets = {id: dict(id=id, nome=nome, tipo=tipo, numero_serie=serie, status=status,
                      data_entrada_operacao=data, deletado=False)
              for id, nome, tipo, serie, status, data in [
                  ("A01", "Motor", "Painel", "PAINEL-001", "Ativo", "2026-10-10"),
                  ("A02", "Bancada", "Painel", "PAINEL-002", "Inativo", None),
                  ("A03", "Inversor", "Inversor", "INVERSOR-001", "Ativo", "2026-10-15"),
                  ("A04", "Ativo de outro serviço", "Painel", "OUTRO-001", "Ativo", None),
                  ("AT01", "Bomba do bloco A", "Bomba", "BOMBA-001", "Ativo", None),
                  ("AT02", "Gerador do bloco B", "Gerador", "GERADOR-001", "Ativo", None)]}
    data = dict(preset=name, clock="2026-11-01T12:00:00+00:00", users=users, ativos=assets,
                tipos={"T01": dict(id="T01", nome="Preventiva", descricao="Manutenção preventiva periódica", ativo=True, deletado=False, created_at="2026-10-20T12:00:00+00:00"),
                       "T02": dict(id="T02", nome="Corretiva", descricao="Manutenção corretiva emergencial", ativo=True, deletado=False, created_at="2026-10-20T12:00:00+00:00"),
                       "T03": dict(id="T03", nome="Tipo inativo", descricao="Tipo desativado para novos vínculos", ativo=False, deletado=False, created_at="2026-10-20T12:00:00+00:00"),
                       "T04": dict(id="T04", nome="Tipo removido", descricao="Tipo removido logicamente", ativo=True, deletado=True, created_at="2026-10-20T12:00:00+00:00")},
                prestadores={"P01": dict(id="P01", nome="Solar Manutenção", documento="00.000.000/0001-00",
                                        telefone="(83) 0000-0000", deletado=False)},
                servicos={}, ordens={}, contas={}, pagamentos={}, alertas={}, historico=[], auditoria=[], execucoes=[],
                config=dict(scheduler_enabled=False, interval_seconds=10, window_days=7, dedupe_days=7,
                            include_overdue=True, block_open_orders=False, delay_ms=180), faults={})
    services, orders = [], []
    if name == "vazio":
        return data
    if name in ("luca_cadastro", "demonstracao"):
        services = [service("S01", "Revisão de painéis", ativos=["A01", "A02", "A03"]),
                    service("OCUPADO", "Nome ocupado"), service("EXCLUIDO", "Nome reutilizável", deletado=True)]
        for i, status in enumerate(["Aberta", "Cancelada", "Aberta"], 1):
            services.append(service(f"B{i}", f"Serviço com vínculo {i}"))
            orders.append(order(f"VINCULO{i}", f"B{i}", status=status, deletado=i == 3))
    if name == "luca_ordenacao":
        for i, nome, tipo, period, status, day, created in [
            (1, "Delta", "T02", 30, "Ativo", 1, 4), (2, "Alfa", "T01", 0, "Inativo", 4, 1),
            (3, "Charlie", "T01", 7, "Ativo", 2, 2), (4, "Bravo", "T02", 14, "Inativo", 3, 3)]:
            services.append(service(f"R0{i}", nome, tipo_servico_id=tipo, periodicidade=period, status=status,
                                    ativos=["A01"] if i != 2 else [], data_inicio=f"2026-11-0{day}",
                                    created_at=f"2026-10-0{created}T12:00:00+00:00"))
        services.append(service("R05", "Removido", deletado=True))
    if name == "luca_filtros":
        for i, nome in enumerate(["Revisão motor", "REVISÃO bomba", "Revisão painel", "Revisão bancada",
                                   "Revisão filtro", "Limpeza motor", "Revisão eixo"], 1):
            services.append(service(f"F0{i}", nome, tipo_servico_id="T02" if i == 2 else "T01",
                                    status="Inativo" if i == 3 else "Ativo", periodicidade=14 if i == 5 else 7,
                                    ativos=["A02" if i == 4 else "A01"], data_inicio=f"2026-11-0{i}",
                                    data_ultima_realizacao=None if i % 2 else f"2026-11-0{i}"))
    if name == "luca_datas":
        for i, start, last in [(1,"2026-11-01","2026-11-04"),(2,"2026-11-03","2026-11-01"),
                                (3,"2026-11-05","2026-11-05"),(4,"2026-11-06",None),(5,"2026-10-31","2026-11-06")]:
            services.append(service(f"D0{i}", f"Serviço de datas {i}", data_inicio=start,
                                    data_ultima_realizacao=last, created_at="2026-10-01T10:00:00+00:00"))
    if name in ("luca_detalhes", "luca_individual"):
        one, two, removed = ("V01", "V02", "V03") if name == "luca_detalhes" else ("901", "902", "903")
        data["ativos"]["A03"]["deletado"] = True
        services = [service(one, "Revisão motor", ativos=["A01", "A02", "A03"] if one == "V01" else ["A01", "A03"],
                            data_ultima_realizacao="2026-11-05"), service(two, "Serviço pontual", periodicidade=0),
                    service(removed, "Removido", deletado=True),
                    service("P01", "Sem última realização"), service("P02", "Inativo", status="Inativo", data_ultima_realizacao="2026-11-05"),
                    service("P03", "Pontual", periodicidade=0)]
        prefix = "O1" if one == "V01" else "O9"
        orders = [order(prefix+"1", one, data_abertura="2026-11-03", data_prevista="2026-11-08"),
                  order(prefix+"2", one, status="Cancelada", data_abertura="2026-11-04", data_prevista="2026-11-10"),
                  order(prefix+"3", one, deletado=True), order(prefix+"4", two)]
        if name == "luca_detalhes":
            orders[-1]["servico_id"] = "P03"
    if name == "luca_exportacao":
        data["clock"] = "2026-11-05T14:30:45+00:00"
        for i, nome, descricao, ativo in [(1,"Delta","Revisar motor",["A01"]), (2,"Alfa","Revisar bancada",["A02"]),
                                          (3,"Charlie","Conferir conjunto",[]), (4,"Bravo","Conferir apoio",["A01"])]:
            services.append(service(f"E0{i}", nome, descricao=descricao, ativos=ativo, data_inicio=f"2026-11-0{i}",
                                    data_ultima_realizacao="2026-11-05" if i == 2 else None))
        services += [service("E05","Inativo",status="Inativo"), service("E06","Outro período",periodicidade=14),
                     service("E07","Removido",deletado=True)]
    if name.startswith("mariana") or name == "demonstracao":
        services = [service("S01", "Limpeza de painéis", periodicidade=0, ativos=["A01","A02","A03"]),
                    service("S02", "Inspeção recorrente", periodicidade=30)] + services
        if name == "mariana_consulta":
            orders = [order("OS_REFERENCIA" if i == 0 else f"OS{i:03}") for i in range(12)]
            orders += [order("OS_CONTROLE", "S02", status="Concluída"), order("OS_REMOVIDA", deletado=True)]
        elif name == "mariana_indicadores":
            orders = [order(f"{prefix}{i:02}", status=status) for prefix,status in
                      [("AB","Aberta"),("AN","Em andamento"),("CO","Concluída"),("AT","Atrasada")]
                      for i in range(1,12)] + [order("REMOVIDA",deletado=True)]
        else:
            orders += [order("OS_REFERENCIA"), order("OS_CONTA"), order("OS_SEM_PAGAMENTOS"),
                       order("OS_RECORRENTE","S02"), order("OS_ANDAMENTO",status="Em andamento"),
                       order("OS_CONCLUIDA",status="Concluída"), order("OS_CANCELADA",status="Cancelada")]
            for id, os in [("C01","OS_CONTA"),("C02","OS_SEM_PAGAMENTOS")]:
                data["contas"][id] = dict(id=id, ordem_id=os, nome="Manutenção solar", descricao="Serviço contratado",
                    valor_total="150.00", status="Pendente", tipo="Despesa", data_lancamento="2026-11-01",
                    recorrente=False, intervalo=None, deletado=False)
            for i in [3,2,1,4]:
                data["pagamentos"][f"PG{i}"] = dict(id=f"PG{i}", conta_id="C01", parcela=i, valor="50.00",
                    vencimento="2026-11-05" if i < 3 else "2026-11-10", status="Pago" if i==1 else "Pendente",
                    data_pagamento="2026-11-04" if i==1 else None, comprovante_aprovado=i==1, deletado=i==4)
    if name.startswith("ryan"):
        data["clock"] = "2026-11-18T12:00:00+00:00"
        data["config"]["scheduler_enabled"] = name != "ryan_feed"
        for i, day, period, last in [(1,23,30,"2026-10-24"),(2,26,15,"2026-11-11"),
                                     (3,25,7,"2026-11-18"),(4,18,7,"2026-11-11"),(5,17,7,"2026-11-10")]:
            services.append(service(f"S0{i}", "Revisão da bomba" if i==1 else f"Revisão do gerador {i}",
                                    periodicidade=period, data_ultima_realizacao=last, usuario_solicitante_id="U01",
                                    ativos=["AT01" if i==1 else "AT02"]))
            orders.append(order(f"EXECUTADA{i}", f"S0{i}", status="Concluída", data_abertura="2026-10-01",
                                data_prevista=last, data_conclusao=last))
        orders.append(order("ANTIGA", "S01", status="Concluída", data_conclusao="2026-10-01",data_abertura="2026-10-01"))
        if name == "ryan_calculo":
            services = services[:2]
            services[1]["data_ultima_realizacao"] = "2026-11-10"
            orders = [o for o in orders if o["servico_id"] in ["S01", "S02"]]
            next(o for o in orders if o["id"] == "EXECUTADA2")["data_conclusao"] = "2026-11-10"
        if name == "ryan_duplicidade":
            services = services[:2]
            services[1]["data_ultima_realizacao"] = "2026-11-08"
            orders = [o for o in orders if o["servico_id"] in ["S01","S02"]]
            next(o for o in orders if o["id"] == "EXECUTADA2")["data_conclusao"] = "2026-11-08"
        if name == "ryan_feed":
            services = services[:3]
            services[1]["data_ultima_realizacao"] = "2026-11-09"
            orders = [o for o in orders if o["servico_id"] in ["S01", "S02", "S03"]]
            next(o for o in orders if o["id"] == "EXECUTADA2")["data_conclusao"] = "2026-11-09"
            orders.append(order("OS02", "S02"))
            for i in [1,2]:
                data["alertas"][f"A0{i}"] = dict(id=f"A0{i}", servico_id=f"S0{i}",
                    titulo=services[i-1]["nome"], ativos=[data["ativos"]["AT01" if i==1 else "AT02"]],
                    periodicidade=services[i-1]["periodicidade"], previsao=f"2026-11-{22+i}",
                    created_at="2026-11-18T12:00:00+00:00", status="ativo", severidade="alerta",
                    destino_tipo="servico" if i==1 else "ordem", destino_id="S01" if i==1 else "OS02",
                    destinatarios=["G01","G02"], leituras={"G01":"2026-11-18T12:00:00+00:00"} if i==2 else {})
    if name == "thatyane_manter":
        data["tipos"]["T02"]["nome"] = "Manutenção Corretiva"
        data["tipos"]["T_LIVRE"] = dict(id="T_LIVRE", nome="Tipo Livre", descricao="Sem serviços vinculados",
                                        ativo=True, deletado=False, created_at=data["clock"])
        services = [service("S01", "Revisão de painéis", tipo_servico_id="T01", ativos=["A01"])]
    if name == "thatyane_consulta":
        tipos = {}
        for i in range(1, 13):
            tid = "11111111-2222-4333-8444-555555555555" if i == 1 else f"TP-{i:02d}"
            nome = "Inspeção Especializada 12" if i == 12 else f"Preventiva {chr(77 - i)} {i:02d}"
            desc = "Cobertura Preventiva em subestações" if i == 12 else f"Rotina {chr(64 + i)} de inspeção em inversores"
            tipos[tid] = dict(id=tid, nome=nome, descricao=desc, ativo=(i != 11), deletado=False, created_at=data["clock"])
        for j in range(1, 14):
            tipos[f"TC-{j:02d}"] = dict(id=f"TC-{j:02d}", nome=f"Corretiva {chr(64 + j)} {j:02d}",
                                        descricao=f"Atendimento emergencial {20 - j:02d}", ativo=True, deletado=False, created_at=data["clock"])
        tipos["TP-DEL"] = dict(id="TP-DEL", nome="Preventiva Excluída", descricao="Registro excluído logicamente",
                               ativo=True, deletado=True, created_at=data["clock"])
        data["tipos"] = tipos
    if name == "thatyane_detalhes":
        u1 = "22222222-3333-4444-8555-666666666666"
        u2 = "99999999-8888-4777-8666-555555555555"
        u3 = "33333333-4444-4555-8666-777777777777"
        u_del = "44444444-5555-4666-8777-888888888888"
        data["tipos"] = {
            u1: dict(id=u1, nome="Inspeção Fotovoltaica", descricao="Análise detalhada de módulos e strings", ativo=True, deletado=False, created_at=data["clock"]),
            u2: dict(id=u2, nome="Manutenção de Inversor", descricao="Diagnóstico de inversores centrais", ativo=True, deletado=False, created_at=data["clock"]),
            u3: dict(id=u3, nome="Monitoramento Remoto", descricao="Acompanhamento de telemetria dos inversores", ativo=True, deletado=False, created_at=data["clock"]),
            u_del: dict(id=u_del, nome="Tipo Excluído", descricao="Não deve ser visualizado nem exportado", ativo=True, deletado=True, created_at=data["clock"]),
        }
        services = [
            service("S-REC", "Limpeza de Arranjo Solar", tipo_servico_id=u1, periodicidade=15),
            service("S-PONT", "Calibração Pontual", tipo_servico_id=u1, periodicidade=0),
            service("S-DEL", "Serviço Removido", tipo_servico_id=u1, periodicidade=30, deletado=True),
            service("S-OUTRO", "Serviço de Outro Tipo", tipo_servico_id=u2, periodicidade=10),
        ]
    data["servicos"] = {s["id"]: s for s in services}
    data["ordens"] = {o["id"]: o for o in orders}
    return deepcopy(data)
