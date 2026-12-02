/* Browser-facing UI. Stable IDs/data-testid attributes are provided for future Selenium tests. */
const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const date = value => value ? value.slice(0,10).split('-').reverse().join('/') : 'Não informado';
const money = value => Number(value).toLocaleString('pt-BR', {style:'currency',currency:'BRL'});
const apiRoot = module => '/api/v1/' + (module === 'servicos' ? 'servicos' : module === 'tipos' ? 'tipos_servico' : 'ordens_servico');
const state = {session:null, options:null, module:'servicos', params:new URLSearchParams(), detail:null, confirm:null,
  alerts:[], alertSignature:'', lab:null, renderVersion:0, listVersion:0, alertBusy:false};
const statusRoutes = {'abertas':'Aberta','em-andamento':'Em andamento','concluidas':'Concluída','atrasadas':'Atrasada'};
const statusNames = {'Aberta':'Abertas','Em andamento':'Em andamento','Concluída':'Concluídas','Atrasada':'Atrasadas'};
const faultOperations = ['servicos.listar','servicos.criar','servicos.editar','servicos.status','servicos.excluir','servicos.detalhe',
  'servicos.ativos','servicos.ordens','servicos.exportar','servicos.exportar_individual','tipos.listar','tipos.criar','tipos.editar',
  'tipos.status','tipos.excluir','tipos.detalhe','tipos.exportar','tipos.exportar_individual','ordens.listar','ordens.criar',
  'ordens.editar','ordens.status','ordens.excluir','ordens.detalhe','ordens.ativos','ordens.conta','ordens.indicadores',
  'ordens.exportar','ordens.exportar_individual','alertas.listar','alertas.leitura','rotina','envio'];

async function api(url, method='GET', data) {
  const response = await fetch(url, {method, headers:method==='GET'?{}:{'Content-Type':'application/json'},
    body:data === undefined ? undefined : JSON.stringify(data)});
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || 'Não foi possível concluir a operação.');
  return payload;
}
function notify(message, error=false) {
  const box = $('#notice'); box.textContent=message; box.dataset.error=String(error); box.hidden=false;
  const dialog=$('#details[open]');
  if(dialog) {
    let inline=$('.dialog-notice',dialog);
    if(!inline) {inline=document.createElement('p');inline.className='dialog-notice';inline.setAttribute('role','status');dialog.prepend(inline);}
    inline.textContent=message;inline.classList.toggle('inline-error',error);
  }
}
function badge(status) { return `<span class="badge ${['Inativo','Cancelada','Concluída'].includes(status)?'gray':status==='Atrasada'?'red':''}">${esc(status)}</span>`; }
function field(name, label, value='', type='text', extra='') {
  return `<div class="field"><label for="${name}">${label}</label><input id="${name}" name="${name}" type="${type}" value="${esc(value)}" ${extra}></div>`;
}
function select(name,label,values,value='',empty='Selecione') {
  return `<div class="field"><label for="${name}">${label}</label><select id="${name}" name="${name}">${empty===null?'':`<option value="">${empty}</option>`}${values.map(v=>{
    const [key,text] = Array.isArray(v)?v:[v,v]; return `<option value="${esc(key)}" ${String(key)===String(value)?'selected':''}>${esc(text)}</option>`;
  }).join('')}</select></div>`;
}
const dl = fields => `<dl>${Object.entries(fields).map(([k,v])=>`<dt>${esc(k)}</dt><dd>${esc(v ?? 'Não informado')}</dd>`).join('')}</dl>`;
function urlParams() { history.replaceState({},'',location.pathname+(state.params.size?'?'+state.params.toString():'')); }
function can(permission) { return state.session?.user?.permissoes.includes(permission); }
async function refreshSession() {
  state.session=await api('/api/session');
  $('#identity').textContent=state.session.user ? state.session.user.nome : 'Sem sessão';
  $('#logout').hidden=!state.session.user;
  $('#bell').hidden=!state.session.user;
}
async function navigate(path) {
  history.pushState({},'',path);
  for(const dialog of $$('dialog[open]')) dialog.close();
  $('#notifications').hidden=true; $('#bell').setAttribute('aria-expanded','false');
  $('#notice').hidden=true;
  await render();
}
async function render() {
  const version=++state.renderVersion;
  state.listVersion++;
  await refreshSession();
  if(version!==state.renderVersion) return;
  state.params=new URLSearchParams(location.search);
  state.detail=null;
  const path=location.pathname;
  $$('nav a').forEach(a=>a.classList.toggle('active',path.startsWith(a.getAttribute('href'))));
  if(path==='/laboratorio') return renderLab();
  if(!state.session.user || path==='/login') return renderLogin();
  if(path==='/area-cooperado/feed-alertas') {
    state.module='alertas';
    $('#main').innerHTML='<h1>Alertas de manutenção</h1><p class="subtitle">Acompanhe as próximas manutenções e suas notificações.</p><div id="feed" aria-live="polite"><p class="loading">Carregando alertas…</p></div>';
    state.alertSignature='';
    await refreshAlerts(true);
    return;
  }
  state.module=path.startsWith('/ordens-servico')?'ordens':path.startsWith('/tipos-servico')?'tipos':'servicos';
  try { state.options=await api('/api/options'); } catch(error) { $('#main').innerHTML=`<p class="error">${esc(error.message)}</p>`; return; }
  if(version!==state.renderVersion) return;
  renderListShell();
  await loadList();
  if(state.module==='ordens') await loadStats();
  if(state.params.get('detalhe')) await openDetail(state.module,state.params.get('detalhe'));
}
function renderLogin() {
  $('#main').innerHTML=`<section class="card login"><span class="pill">Ambiente de testes</span><h1 style="margin-top:20px">Acessar o BVapp</h1><p class="subtitle">Selecione uma identidade fictícia para iniciar a sessão.</p><form id="login-form">${select('user_id','Usuário',state.session.users.filter(u=>u.ativo).map(u=>[u.id,`${u.nome} · ${u.id} · ${u.perfis.join(', ')}`]),'G01',null)}<button class="primary" type="submit">Entrar</button></form><p class="help">Não utiliza contas ou credenciais de produção.</p></section>`;
}
function listParams() {
  const params=new URLSearchParams(state.params);
  params.delete('detalhe');
  const forced=statusRoutes[location.pathname.split('/')[2]];
  if(state.module==='ordens'&&forced) params.set('status',forced);
  if(!params.has('page')) params.set('page','1');
  if(!params.has('page_size')) params.set('page_size','10');
  return params;
}
function renderListShell() {
  const services=state.module==='servicos', types=state.module==='tipos';
  const forced=statusRoutes[location.pathname.split('/')[2]];
  const title=services?'Serviços':types?'Tipos de Serviço':forced?`Ordens de Serviço · ${statusNames[forced]}`:'Ordens de Serviço';
  const subtitle=services?'Cadastre e acompanhe os serviços de manutenção.':types?'Gerencie as categorias utilizadas nos serviços de manutenção.':'Organize a execução e acompanhe cada ordem de serviço.';
  const values=state.params;
  const options=state.options;
  const filterSelect=(name,label,items)=>select(name,label,items,values.get(name),'Todos');
  const filters=types?'':services?
    filterSelect('tipo_servico_id','Tipo de serviço',options.tipos.filter(t=>!t.deletado).map(t=>[t.id,t.nome]))+
    filterSelect('status','Status',['Ativo','Inativo'])+
    filterSelect('ativo_id','Ativo',options.ativos.filter(a=>!a.deletado).map(a=>[a.id,a.nome]))+
    field('periodicidade','Periodicidade em dias',values.get('periodicidade'),'number','min="0" step="1"'):
    filterSelect('status','Status',Object.keys(options.transitions))+
    filterSelect('servico_id','Serviço',options.servicos.map(s=>[s.id,s.nome]))+
    filterSelect('prestador_id','Prestador',options.prestadores.filter(p=>!p.deletado).map(p=>[p.id,p.nome]))+
    filterSelect('ativo_id','Ativo',options.ativos.filter(a=>!a.deletado).map(a=>[a.id,a.nome]));
  const dates=types?[]:services?[['data_inicio','Início'],['data_ultima_realizacao','Última realização']]:[['data_abertura','Abertura'],['data_prevista','Previsão']];
  const placeholder=services?'Buscar por nome':types?'Buscar por nome ou descrição':'Buscar pelo ID da OS';
  $('#main').innerHTML=`<div class="page-heading"><div><h1>${title}</h1><p class="subtitle">${subtitle}</p></div><button class="primary" data-action="create" data-testid="adicionar">+ Adicionar</button></div>
    ${state.module==='ordens'?'<section id="stats" class="stats" aria-label="Gestão rápida"><p class="loading">Carregando indicadores…</p></section>':''}
    <section class="card table-card"><form id="search-form" class="querybar"><label for="busca" class="hidden">Pesquisar</label><input id="busca" name="busca" placeholder="${placeholder}" value="${esc(values.get('busca'))}"><button type="submit">Pesquisar</button><button type="button" data-action="clear-search">Limpar pesquisa</button><span class="spacer"></span>${types?'':'<button type="button" data-action="toggle-filters">Filtrar</button>'}<button type="button" data-action="reload">Atualizar</button><button type="button" data-action="export">Exportar</button></form>
    <form id="filter-form" class="filter-grid" hidden>${filters}${dates.map(([key,label])=>field(key+'_inicio',label+' · de',values.get(key+'_inicio'),'date')+field(key+'_fim',label+' · até',values.get(key+'_fim'),'date')).join('')}<div class="actions"><button class="primary" type="submit">Aplicar filtros</button><button type="button" data-action="clear-filters">Limpar</button></div></form>
    <div id="list-content" aria-live="polite"></div></section>`;
  if(forced) { $('#status').value=forced; $('#status').disabled=true; }
}
async function loadList() {
  const container=$('#list-content'); if(!container) return;
  const version=++state.listVersion, module=state.module;
  container.innerHTML='<p class="loading" role="status">Carregando registros…</p>';
  try {
    const result=await api(apiRoot(module)+'/paginacao?'+listParams());
    if(version!==state.listVersion || !container.isConnected) return;
    renderRows(result,module,container);
  } catch(error) {
    if(version===state.listVersion&&container.isConnected) container.innerHTML=`<p class="error" role="alert">${esc(error.message)}</p>`;
  }
}
function renderRows(result,module,container) {
  const services=module==='servicos', types=module==='tipos', params=listParams();
  const sort=params.get('order_by')||(services||types?'nome':'id'), direction=params.get('order_dir')||'asc';
  const header=(label,key)=>`<th ${key===sort?`aria-sort="${direction==='asc'?'ascending':'descending'}"`:''}>${key?`<button data-action="sort" data-key="${key}">${label} ${key===sort?(direction==='asc'?'↑':'↓'):'↕'}</button>`:label}</th>`;
  const columns=types?[['Nome','nome'],['Descrição','descricao'],['Status',null]]:services?[['Nome','nome'],['Tipo de serviço','tipo_servico'],['Periodicidade','periodicidade'],['Ativos',null],['Status','status'],['Data de início','data_inicio']]:[['ID','id'],['Serviço',null],['Prestador',null],['Custo',null],['Prevista','data_prevista'],['Status',null]];
  const rows=result.items.map(row=>{
    const cells=types?`<td><strong>${esc(row.nome)}</strong></td><td>${esc(row.descricao)}</td><td>${badge(row.status)}</td>`:
      services?`<td><strong>${esc(row.nome)}</strong><br><small>${esc(row.id)}</small></td><td>${esc(row.tipo_servico)}</td><td>${row.periodicidade} dias</td><td>${esc(row.ativos_detalhes.map(a=>a.nome).join(', ')||'—')}</td><td>${badge(row.status)}</td><td>${date(row.data_inicio)}</td>`:
      `<td><strong>${esc(row.id)}</strong></td><td>${esc(row.servico_nome)}</td><td>${esc(row.prestador.nome)}</td><td>${money(row.custo)}</td><td>${date(row.data_prevista)}</td><td><select class="status-control" aria-label="Status de ${esc(row.id)}" data-status-id="${esc(row.id)}" data-current="${esc(row.status)}">${Object.keys(state.options.transitions).map(s=>`<option ${s===row.status?'selected':''}>${esc(s)}</option>`).join('')}</select></td>`;
    const statusBtn=services?`<button data-action="service-status" data-id="${esc(row.id)}" data-status="${row.status==='Ativo'?'Inativo':'Ativo'}">${row.status==='Ativo'?'Inativar':'Ativar'}</button>`:
      types?`<button data-action="type-status" data-id="${esc(row.id)}" data-nome="${esc(row.nome)}" data-ativo="${!row.ativo}">${row.ativo?'Inativar':'Ativar'}</button>`:'';
    return `<tr data-record-id="${esc(row.id)}" data-testid="linha-${esc(row.id)}">${cells}<td><div class="row-actions"><button data-action="detail" data-id="${esc(row.id)}">Visualizar</button><button data-action="edit" data-id="${esc(row.id)}">Editar</button>${statusBtn}<button class="danger" data-action="delete" data-id="${esc(row.id)}">Remover</button></div></td></tr>`;
  }).join('');
  const pages=Math.max(1,Math.ceil(result.total/result.page_size));
  const emptyText=types?'Nenhum tipo de serviço encontrado.':services?'Nenhum serviço encontrado.':'Nenhuma Ordem de Serviço encontrada.';
  const pageSizes=types?[10,20,30,40]:[2,10,20,50,100];
  container.innerHTML=`<table data-testid="tabela-registros"><thead><tr>${columns.map(([label,key])=>header(label,key)).join('')}<th>Ações</th></tr></thead><tbody>${rows}</tbody></table>${rows?'':`<p class="empty">${emptyText}</p>`}<div class="pagination"><span data-testid="total-registros">${result.total} registros</span><label for="page-size">Por página</label><select id="page-size">${pageSizes.map(n=>`<option ${n===result.page_size?'selected':''}>${n}</option>`).join('')}</select><button data-action="page" data-page="${result.page-1}" ${result.page<=1?'disabled':''}>Anterior</button><span>Página ${result.page} de ${pages}</span><button data-action="page" data-page="${result.page+1}" ${result.page>=pages?'disabled':''}>Próxima</button></div>`;
}
async function loadStats() {
  const box=$('#stats'); if(!box) return;
  try {
    const counts=await api('/api/v1/ordens_servico/indicadores');
    if(!box.isConnected) return;
    box.innerHTML=Object.entries(statusRoutes).map(([slug,status])=>`<article class="stat" data-testid="indicador-${slug}"><span>${statusNames[status]}</span><strong>${counts[status]}</strong><a href="/ordens-servico/${slug}">Ver listagem →</a></article>`).join('');
  } catch(error) { if(box.isConnected) box.innerHTML=`<p class="error" role="alert">Não foi possível carregar os indicadores. ${esc(error.message)}</p>`; }
}
async function openEditor(id=null) {
  const module=state.module, services=module==='servicos', types=module==='tipos';
  state.options=await api('/api/options');
  const row=id?await api(apiRoot(module)+'/'+encodeURIComponent(id)):{};
  const o=state.options;
  let fields;
  if(types) {
    fields=field('nome','Nome*',row.nome)+field('descricao','Descrição*',row.descricao);
  } else if(services) {
    fields=field('nome','Nome',row.nome)+field('descricao','Descrição',row.descricao)+
      select('tipo_servico_id','Tipo de serviço',o.tipos.filter(t=>(t.ativo&&!t.deletado)||t.id===row.tipo_servico_id).map(t=>[t.id,t.nome]),row.tipo_servico_id)+
      (id?select('status','Status',['Ativo','Inativo'],row.status,null):'')+
      select('recorrencia','Recorrência',[['pontual','Pontual'],['recorrente','Recorrente']],row.periodicidade?'recorrente':'pontual',null)+
      field('quantidade','Quantidade',row.periodicidade||0,'number','min="0" step="1"')+
      select('unidade','Unidade',[['1','Dias'],['7','Semanas'],['30','Meses'],['360','Anos']],'1',null)+
      field('data_inicio','Data de início',row.data_inicio,'date')+field('data_ultima_realizacao','Última realização',row.data_ultima_realizacao,'date')+
      `<div class="wide field"><label>Ativos relacionados</label><div class="checks">${o.ativos.filter(a=>!a.deletado).map(a=>`<label><input type="checkbox" name="ativos" value="${esc(a.id)}" ${(row.ativos||[]).includes(a.id)?'checked':''}> ${esc(a.nome)} (${esc(a.id)})</label>`).join('')}</div></div>`;
  } else {
    fields=`<div class="wide">${field('descricao','Descrição da Ordem de Serviço',row.descricao)}</div>`+
      select('servico_id','Serviço',o.servicos.map(s=>[s.id,s.nome]),row.servico_id)+
      select('prestador_id','Prestador responsável',o.prestadores.filter(p=>!p.deletado).map(p=>[p.id,p.nome]),row.prestador_id)+
      field('custo','Custo (R$)',row.custo,'number','step="0.01"')+field('data_abertura','Data de abertura',row.data_abertura,'date')+
      field('data_prevista','Data prevista de conclusão',row.data_prevista,'date')+field('data_conclusao','Data de conclusão',row.data_conclusao,'date');
  }
  const entityLabel=services?'serviço':types?'Tipo de Serviço':'Ordem de Serviço';
  $('#editor-content').innerHTML=`<form id="record-form" novalidate data-id="${esc(id||'')}" data-module="${module}" data-status="${esc(row.status||'')}"><h2>${id?'Editar':'Adicionar'} ${entityLabel}</h2><div class="grid">${fields}</div><p class="inline-error" role="alert"></p><footer><button type="button" data-action="close-editor">Cancelar</button><button type="submit" class="primary" data-testid="salvar">Salvar</button></footer></form>`;
  $('#editor').showModal();
  if(services) $('#tipo_servico_id', $('#editor')).dataset.original=row.tipo_servico_id||'';
  // Avoid duplicate IDs with the list's filter fields; names remain the API field names.
  for(const input of $$('input[id],select[id],textarea[id]',$('#editor'))) {
    const label=$(`label[for="${input.id}"]`,$('#editor'));
    input.id='form-'+input.id;if(label)label.htmlFor=input.id;
  }
}
async function saveForm(form, statusConfirmed=false) {
  const raw=new FormData(form), payload=Object.fromEntries(raw), module=form.dataset.module, id=form.dataset.id;
  const services=module==='servicos', types=module==='tipos';
  if(services&&id&&payload.status!==form.dataset.status&&!statusConfirmed) {
    confirmation(`Salvar alterações e mudar o serviço ${id} para ${payload.status}?`,()=>saveForm(form,true));
    return;
  }
  if(services) {
    payload.ativos=raw.getAll('ativos');
    payload.periodicidade=payload.recorrencia==='pontual'?0:Number(payload.quantidade)*Number(payload.unidade);
    if(payload.recorrencia==='recorrente'&&payload.quantidade==='') payload.periodicidade=null;
    delete payload.quantidade; delete payload.unidade;
    const select=$('[name=tipo_servico_id]',form);
    if(id&&payload.tipo_servico_id===select.dataset.original) delete payload.tipo_servico_id;
  }
  const button=$('[type=submit]',form); button.disabled=true;
  try {
    await api(apiRoot(module)+'/'+encodeURIComponent(id),id?'PUT':'POST',payload);
    $('#editor').close();
    const msg=services?'Serviço salvo com sucesso!':types?(id?'Tipo de serviço atualizado com sucesso!':'Tipo de serviço criado com sucesso!'):(id?'Ordem de Serviço atualizada com sucesso!':'Ordem de Serviço cadastrada com sucesso!');
    notify(msg);
    await loadList(); if(module==='ordens') await loadStats();
  } catch(error) { $('.inline-error',form).textContent=error.message; }
  finally { button.disabled=false; }
}
function confirmation(text, callback) {
  state.confirm=callback; $('#confirm-text').textContent=text;
  $('.inline-error',$('#confirmation')).textContent=''; $('#confirmation').showModal();
}
async function openDetail(module,id,fromService=false) {
  state.detail={module,id,fromService,tab:'details',version:0};
  const root=$('#detail-content');
  const types=module==='tipos';
  const title=types?'Tipo de Serviço':`${module==='servicos'?'Serviço':'Ordem de Serviço'} · ${esc(id)}`;
  const tabs=types?'':`<div class="tabs"><button class="active" data-action="tab" data-tab="details">Detalhes</button><button data-action="tab" data-tab="assets">Ativos associados</button>${fromService?'':`<button data-action="tab" data-tab="${module==='servicos'?'orders':'account'}">${module==='servicos'?'Histórico de Ordens de Serviço':'Conta associada'}</button>`}</div>`;
  root.innerHTML=`<button class="close" data-action="close-detail">Fechar</button><h2>${title}</h2>${tabs}<div id="detail-body"></div>${fromService?'':'<footer><button class="primary" data-action="export-individual">Exportar PDF</button></footer>'}`;
  if(!$('#details').open) $('#details').showModal();
  await detailTab('details');
}
async function detailTab(tab) {
  const current=state.detail; if(!current) return;
  const version=++current.version; current.tab=tab;
  $$('.tabs button').forEach(b=>b.classList.toggle('active',b.dataset.tab===tab));
  const box=$('#detail-body'); box.innerHTML='<p class="loading">Carregando dados…</p>';
  const base=current.fromService?'/api/v1/servicos/ordem-servico/'+encodeURIComponent(current.id):apiRoot(current.module)+'/'+encodeURIComponent(current.id);
  const suffix={details:'',assets:'/ativos',orders:'/ordens-servico',account:'/conta'}[tab];
  try {
    const row=await api(base+suffix);
    if(current!==state.detail||version!==current.version) return;
    if(tab==='details') {
      box.innerHTML=current.module==='tipos'?dl({'Nome':row.nome,'Descrição':row.descricao}):
        current.module==='servicos'?dl({'Identificador':row.id,'Nome':row.nome,'Tipo':row.tipo_servico,'Descrição':row.descricao,
        'Periodicidade':row.periodicidade+' dias','Status':row.status,'Data de início':date(row.data_inicio),'Última realização':date(row.data_ultima_realizacao),
        'Próxima execução':row.proxima_execucao?date(row.proxima_execucao):'Não se aplica','Criação (UTC)':row.created_at}):
        dl({'Identificador':row.id,'Status':row.status,'Serviço':row.servico_nome,'Descrição':row.descricao,'Custo':money(row.custo),
          'Periodicidade':row.periodicidade?row.periodicidade+' dias':'Pontual','Prestador':row.prestador.nome,'CPF/CNPJ':row.prestador.documento,
          'Telefone':row.prestador.telefone,'Solicitante':row.solicitante.nome,'E-mail':row.solicitante.email,'Abertura':date(row.data_abertura),
          'Prevista':date(row.data_prevista),'Conclusão':row.data_conclusao?date(row.data_conclusao):'Não informada'});
    } else if(tab==='assets') {
      const groups={}; row.forEach(a=>(groups[a.tipo]??=[]).push(a));
      box.innerHTML=row.length?Object.entries(groups).map(([type,items])=>`<details class="asset-group"><summary>${esc(type)} · ${items.length}</summary>${items.map(a=>dl({'ID':a.id,'Nome':a.nome,'Número de série':a.numero_serie,'Status':a.status,'Entrada em operação':date(a.data_entrada_operacao)})).join('')}</details>`).join(''):'<p class="empty">Nenhum ativo associado.</p>';
    } else if(tab==='orders') {
      box.innerHTML=row.length?`<table><thead><tr><th>ID</th><th>Status</th><th>Prevista</th><th></th></tr></thead><tbody>${row.map(o=>`<tr><td>${esc(o.id)}</td><td>${badge(o.status)}</td><td>${date(o.data_prevista)}</td><td><button data-action="linked-order" data-id="${esc(o.id)}">Visualizar</button></td></tr>`).join('')}</tbody></table>`:'<p class="empty">Nenhuma Ordem de Serviço vinculada.</p>';
    } else if(!row) box.innerHTML='<p class="empty">Nenhuma conta associada.</p>';
    else {
      box.innerHTML=dl({'Nome':row.nome,'Descrição':row.descricao,'Valor total':money(row.valor_total),'Status':row.status,'Tipo':row.tipo,
        'Lançamento':date(row.data_lancamento),'Parcelas pagas':row.parcelas_pagas+' / '+row.parcelas_total,
        'Recorrência':row.recorrente?row.intervalo+' dias':'Não recorrente'})+'<h3>Pagamentos</h3>'+
        (row.pagamentos.length?`<table><thead><tr><th>Parcela</th><th>Valor</th><th>Vencimento</th><th>Situação</th><th>Pagamento</th><th>Comprovante</th></tr></thead><tbody>${row.pagamentos.map(p=>`<tr><td>${p.parcela}</td><td>${money(p.valor)}</td><td>${date(p.vencimento)}</td><td>${esc(p.status)}</td><td>${date(p.data_pagamento)}</td><td>${p.comprovante_aprovado?'Aprovado':'Não disponível'}</td></tr>`).join('')}</tbody></table>`:'<p class="empty">Nenhum pagamento encontrado.</p>');
    }
  } catch(error) { if(current===state.detail&&version===current.version) box.innerHTML=`<p class="error" role="alert">${esc(error.message)}</p>`; }
}
async function download(url) {
  $('#busy').showModal();
  try {
    const response=await fetch(url);
    if(!response.ok) {const body=await response.json();throw new Error(body.error);}
    const blob=await response.blob(), link=document.createElement('a');
    const disposition=response.headers.get('Content-Disposition')||'';
    const filename=disposition.match(/filename\*=UTF-8''([^;]+)/i)?.[1] || disposition.match(/filename="?([^";]+)"?/i)?.[1] || 'exportacao.pdf';
    const objectURL=URL.createObjectURL(blob); link.href=objectURL;link.download=decodeURIComponent(filename); document.body.appendChild(link);link.click();link.remove();
    setTimeout(()=>URL.revokeObjectURL(objectURL),30000);
    notify('Arquivo gerado com sucesso!');
  } catch(error) {notify(error.message,true);}
  finally {$('#busy').close();}
}
function alertContent(a, compact=false) {
  return `<article class="${compact?'':'card alert-card'} ${a.lido?'read':''}" data-alert-id="${esc(a.id)}"><div><h${compact?3:2}>${esc(a.titulo)}</h${compact?3:2}><p>Ativos: ${esc(a.ativos.map(asset=>asset.nome).join(', ')||'Nenhum ativo associado')}<br>Previsão da manutenção: <strong>${date(a.previsao)}</strong> · ${a.periodicidade} dias<br><small>Notificação: ${date(a.created_at)} · ${esc(a.created_at.slice(11,19))} UTC · ${esc(a.id)}</small></p>${badge(a.lido?'Visualizado':'Não lido')} ${badge(a.status)}<p><a href="${a.destino_tipo==='servico'?'/servicos':'/ordens-servico'}?detalhe=${encodeURIComponent(a.destino_id)}">Abrir ${a.destino_tipo==='servico'?'serviço':'OS'} ${esc(a.destino_id)} →</a></p></div>${a.lido?'':`<div><button data-action="read-alert" data-id="${esc(a.id)}">Marcar lido</button></div>`}</article>`;
}
async function refreshAlerts(force=false) {
  if(state.alertBusy||!state.session?.user||!can('ALERTA_VISUALIZAR')) {
    if(force&&$('#feed')) $('#feed').innerHTML='<p class="error">Sem permissão para consultar alertas.</p>';
    return;
  }
  state.alertBusy=true;
  const sessionId=state.session.user.id;
  try {
    const rows=await api('/api/v1/alertas');
    if(state.session?.user?.id!==sessionId) return;
    state.alerts=rows; $('#unread').textContent=rows.filter(a=>!a.lido).length;
    const signature=JSON.stringify(rows);
    if(force||signature!==state.alertSignature) {
      if($('#feed')) $('#feed').innerHTML=rows.length?rows.map(a=>alertContent(a)).join(''):'<p class="card empty">Nenhum alerta disponível.</p>';
      $('#notifications').innerHTML='<h2>Notificações</h2>'+(rows.length?rows.map(a=>alertContent(a,true)).join(''):'<p>Nenhum alerta disponível.</p>')+'<a href="/area-cooperado/feed-alertas">Ver todos os alertas →</a>';
      state.alertSignature=signature;
    }
  } catch(error) {
    state.alertSignature='';
    if($('#feed')) $('#feed').innerHTML=`<p class="error">${esc(error.message)}</p>`;
    $('#notifications').innerHTML=`<p class="error">${esc(error.message)}</p>`;
  } finally {state.alertBusy=false;}
}

async function markAlertRead(id) {
  try {
    await api('/api/v1/alertas/'+encodeURIComponent(id)+'/leitura','PATCH',{});
  } catch(error) {
    notify(`Não foi possível marcar o alerta como visualizado. ${error.message}`,true);
    return;
  }
  await refreshAlerts(true);
  notify('Alerta marcado como visualizado.');
}

async function renderLab() {
  state.module='lab';
  const info=await api('/api/lab'); state.lab=info;
  const d=info.state, c=d.config;
  $('#main').innerHTML=`<h1>Preparação do ambiente</h1><p class="subtitle">Restaure dados, configure identidades e prepare condições de execução. As alterações afetam todas as sessões deste processo.</p>
  <div class="lab-layout">
    <section class="card"><h2>Massas de dados</h2><form id="reset-form">${select('preset','Preparação',Object.entries(info.presets),d.preset,null)}<button type="submit" class="primary">Restaurar massa</button></form><p class="help">Substitui os dados em memória e limpa histórico, auditoria e falhas. Reiniciar a aplicação também restaura a demonstração. Faça a preparação antes de cada cenário.</p></section>
    <section class="card"><h2>Relógio e rotina automática</h2><form id="config-form"><div class="grid">${field('clock','Data e hora UTC',d.clock.slice(0,19),'datetime-local','step="1"')}${field('interval_seconds','Intervalo real (segundos)',c.interval_seconds,'number','min="1" max="3600"')}${field('window_days','Janela de proximidade (dias)',c.window_days,'number','min="0" max="365"')}${field('dedupe_days','Janela de duplicidade (dias)',c.dedupe_days,'number','min="1" max="365"')}${field('delay_ms','Atraso das respostas (ms)',c.delay_ms,'number','min="0" max="5000"')}<div class="checks wide">${[['scheduler_enabled','Agendador ligado'],['include_overdue','Incluir vencidos'],['block_open_orders','OS não finalizada bloqueia alerta']].map(([key,label])=>`<label><input type="checkbox" name="${key}" ${c[key]?'checked':''}> ${label}</label>`).join('')}</div></div><footer><button class="primary" type="submit">Salvar configuração</button><button type="button" data-action="run-job">Executar uma verificação</button></footer></form><p class="help">O relógio de negócio fica fixo; o agendador usa segundos reais. O botão manual não substitui a execução automática do RF017. Configurações são provisórias, conforme documentação.</p></section>
    <section class="card"><h2>Usuários e permissões</h2><form id="permissions-form">${select('lab-user','Usuário',Object.values(d.users).map(u=>[u.id,u.nome+' · '+u.id]),'G01',null)}<div id="permission-checkboxes" class="checks"></div><label style="margin-top:16px"><input type="checkbox" id="technical-profile"> Perfil Gestor Técnico</label><footer><button type="submit" class="primary">Aplicar permissões</button></footer></form><p class="help">Use “Sair” e entre com outra identidade para verificar autenticação e destinatários. As permissões são verificadas também pelo servidor.</p></section>
    <section class="card"><h2>Falhas controladas</h2><form id="fault-form">${select('operation','Próxima operação',faultOperations,'servicos.listar',null)}${field('count','Quantidade de falhas',1,'number','min="1"')}<button class="primary" type="submit">Preparar falha</button></form><p class="help">A falha acontece antes da gravação ou do download. Falhas de rotina e envio revertem a execução e ficam no histórico de execuções. Uma restauração limpa as falhas pendentes.</p><pre id="fault-summary">${esc(JSON.stringify(d.faults,null,2))}</pre></section>
    <section class="card lab-wide"><div class="page-heading"><h2>Estado, histórico e auditoria</h2><button data-action="refresh-evidence">Atualizar evidências</button></div><p class="help">A execução automática tem horário real observado e relógio de negócio. Consultar este painel não dispara a rotina.</p><div id="evidence">${evidenceMarkup(d)}</div></section>
    <section class="card lab-wide"><h2>Requisição técnica</h2><p class="help">Para as alternativas que exigem envio parcial, parâmetros inválidos ou IDs inexistentes. Usa a sessão atual e passa pelas mesmas permissões e validações da interface. Não executa uma suíte de testes.</p><form id="request-form"><div class="grid">${select('request-method','Método',['GET','POST','PUT','PATCH','DELETE'],'GET',null)}${field('request-path','Caminho da API','/api/v1/servicos/')}<div class="wide field"><label for="request-body">Corpo JSON (exceto GET)</label><textarea id="request-body" class="code" rows="5">{}</textarea></div></div><button type="submit">Enviar requisição</button></form><pre id="request-result" class="code" aria-live="polite">Nenhuma requisição enviada.</pre></section>
    <section class="card lab-wide"><h2>Preparação avançada em JSON</h2><p class="help">Edite o estado para preparar alternativas: registros removidos, datas, ausência de relações, alertas e contas. Preserve a estrutura dos registros. Salvar substitui a massa inteira de forma atômica. Desligue o agendador antes de editar para evitar substituir alterações concorrentes.</p><form id="state-form"><label for="state-json">Estado completo da massa</label><textarea id="state-json" class="code lab-code" spellcheck="false">${esc(JSON.stringify(d,null,2))}</textarea><footer><button type="button" data-action="load-state">Carregar estado atual</button><button class="primary" type="submit">Aplicar massa JSON</button></footer></form></section>
  </div>`;
  fillPermissions('G01');
}
function evidenceMarkup(d) {
  return ['execucoes','historico','auditoria'].map(key=>`<details ${key==='execucoes'?'open':''}><summary>${{execucoes:'Execuções do agendador',historico:'Histórico de envios',auditoria:'Auditoria de serviços'}[key]} · ${d[key].length}</summary><pre class="code" data-testid="${key}">${esc(JSON.stringify(d[key],null,2))}</pre></details>`).join('');
}
function fillPermissions(id) {
  const u=state.lab.state.users[id];
  $('#permission-checkboxes').innerHTML=state.lab.permissions.map(p=>`<label><input name="permissoes" type="checkbox" value="${p}" ${u.permissoes.includes(p)?'checked':''}> ${p}</label>`).join('');
  $('#technical-profile').checked=u.perfis.includes('Gestor Técnico');
}

document.addEventListener('click', async event=>{
  const anchor=event.target.closest('a');
  // Downloads (including same-origin blobs) must retain the browser's default action.
  if(anchor&&!anchor.hasAttribute('download')&&['http:','https:'].includes(anchor.protocol)&&anchor.origin===location.origin&&!event.ctrlKey&&!event.metaKey&&!event.shiftKey) {
    event.preventDefault();
    try {await navigate(anchor.pathname+anchor.search);} catch(error) {notify(error.message,true);}
    return;
  }
  const button=event.target.closest('[data-action]'); if(!button) return;
  const action=button.dataset.action, id=button.dataset.id;
  try {
    if(action==='logout') {await api('/api/session','DELETE',{});state.alertSignature='';state.alerts=[];$('#unread').textContent='0';await navigate('/login');}
    else if(action==='bell') {$('#notifications').hidden=!$('#notifications').hidden;$('#bell').setAttribute('aria-expanded',String(!$('#notifications').hidden));await refreshAlerts(true);}
    else if(action==='create'||action==='edit') await openEditor(id);
    else if(action==='close-editor') $('#editor').close();
    else if(action==='close-detail') {$('#details').close();state.detail=null;}
    else if(action==='detail') await openDetail(state.module,id);
    else if(action==='linked-order') await openDetail('ordens',id,true);
    else if(action==='tab') await detailTab(button.dataset.tab);
    else if(action==='reload') {await loadList();if(state.module==='ordens')await loadStats();}
    else if(action==='toggle-filters') $('#filter-form').hidden=!$('#filter-form').hidden;
    else if(action==='sort') {
      const key=button.dataset.key, previous=state.params.get('order_by')||(state.module==='servicos'?'nome':'id');
      state.params.set('order_by',key);state.params.set('order_dir',key===previous&&(state.params.get('order_dir')||'asc')==='asc'?'desc':'asc');
      state.params.set('page','1');urlParams();await loadList();
    } else if(action==='page') {state.params.set('page',button.dataset.page);urlParams();await loadList();}
    else if(action==='clear-search') {$('#busca').value='';state.params.delete('busca');state.params.set('page','1');urlParams();await loadList();}
    else if(action==='clear-filters') {
      for(const input of $$('input,select',$('#filter-form'))) {input.value='';state.params.delete(input.name);}
      if(state.module==='servicos') {$('#busca').value='';state.params.delete('busca');}
      const forced=statusRoutes[location.pathname.split('/')[2]];if(forced)$('#status').value=forced;
      state.params.set('page','1');urlParams();await loadList();
    } else if(action==='delete') {
      const module=state.module;
      const label=module==='servicos'?'serviço':module==='tipos'?'tipo de serviço':'Ordem de Serviço';
      const successMsg=module==='servicos'?'Serviço removido com sucesso!':module==='tipos'?'Tipo de serviço removido com sucesso!':'Ordem de Serviço removida com sucesso!';
      confirmation(`Remover ${label} ${id}?`,async()=>{
        await api(apiRoot(module)+'/'+encodeURIComponent(id),'DELETE',{});
        notify(successMsg);
        await loadList();if(module==='ordens')await loadStats();
      });
    } else if(action==='service-status') {
      const target=button.dataset.status;
      confirmation(`Alterar o serviço ${id} para ${target}?`,async()=>{
        await api(apiRoot('servicos')+'/'+encodeURIComponent(id)+'/status','PATCH',{status:target});notify('Status atualizado com sucesso!');await loadList();
      });
    } else if(action==='type-status') {
      const ativo=button.dataset.ativo==='true', novoEstado=ativo?'Ativo':'Inativo', nome=button.dataset.nome||id;
      confirmation(`Alterar o status do tipo "${nome}" para ${novoEstado}?`,async()=>{
        await api(apiRoot('tipos')+'/'+encodeURIComponent(id)+'/status','PATCH',{ativo});notify('Status do tipo de serviço atualizado com sucesso!');await loadList();
      });
    } else if(action==='cancel-confirm') {$('#confirmation').close();state.confirm=null;}
    else if(action==='export') $('#export-dialog').showModal();
    else if(action==='close-export') $('#export-dialog').close();
    else if(action==='export-individual') await download(apiRoot(state.detail.module)+'/'+encodeURIComponent(state.detail.id)+'/export');
    else if(action==='read-alert') await markAlertRead(id);
    else if(action==='run-job') {await api('/api/lab/run','POST',{});await renderLab();notify('Verificação registrada. Consulte o resultado nas evidências.');}
    else if(action==='refresh-evidence') {const info=await api('/api/lab');$('#evidence').innerHTML=evidenceMarkup(info.state);$('#fault-summary').textContent=JSON.stringify(info.state.faults,null,2);}
    else if(action==='load-state') {const info=await api('/api/lab');$('#state-json').value=JSON.stringify(info.state,null,2);}
  } catch(error) {notify(error.message,true);}
});
document.addEventListener('change',async event=>{
  const input=event.target;
  try {
    if(input.id==='page-size') {state.params.set('page_size',input.value);state.params.set('page','1');urlParams();await loadList();}
    else if(input.id==='lab-user') fillPermissions(input.value);
    else if(input.dataset.statusId) {
      const target=input.value, id=input.dataset.statusId; input.value=input.dataset.current;
      confirmation(`Alterar a Ordem de Serviço ${id} para ${target}?`,async()=>{
        await api(apiRoot('ordens')+'/'+encodeURIComponent(id)+'/status','PATCH',{status:target});
        notify('Status da ordem de serviço atualizado com sucesso!');await loadList();await loadStats();
        if(state.detail?.module==='ordens'&&state.detail.id===id)await detailTab(state.detail.tab);
      });
    }
  } catch(error) {notify(error.message,true);}
});
document.addEventListener('submit',async event=>{
  event.preventDefault();const form=event.target, values=Object.fromEntries(new FormData(form));
  try {
    if(form.id==='login-form') {await api('/api/session','POST',values);state.alertSignature='';await navigate('/servicos');}
    else if(form.id==='record-form') await saveForm(form);
    else if(form.id==='search-form') {const term=values.busca.trim(); if(term) state.params.set('busca',term); else state.params.delete('busca'); state.params.set('page','1');urlParams();await loadList();}
    else if(form.id==='filter-form') {
      for(const [key,value] of Object.entries(values)) {if(value)state.params.set(key,value);else state.params.delete(key);}
      state.params.set('page','1');urlParams();await loadList();
    } else if(form.id==='confirmation-form') {
      const callback=state.confirm;if(!callback)return;
      $('#confirm-submit').disabled=true;
      try {await callback();$('#confirmation').close();state.confirm=null;}
      catch(error){$('.inline-error',form).textContent=error.message;}
      finally{$('#confirm-submit').disabled=false;}
    } else if(form.id==='export-form') {$('#export-dialog').close();await download(apiRoot(state.module)+'/exportar/'+values.format+'?'+listParams());}
    else if(form.id==='reset-form') {
      confirmation('Restaurar a massa selecionada e substituir os dados em memória?',async()=>{
        await api('/api/lab/reset','POST',values);await renderLab();notify('Massa restaurada.');
      });
    } else if(form.id==='config-form') {
      for(const key of ['scheduler_enabled','include_overdue','block_open_orders']) values[key]=$(`[name=${key}]`,form).checked;
      values.clock+='Z';await api('/api/lab/config','POST',values);notify('Configuração aplicada.');
    } else if(form.id==='fault-form') {await api('/api/lab/fault','POST',values);$('#fault-summary').textContent=JSON.stringify((await api('/api/lab')).state.faults,null,2);notify('Falha preparada.');}
    else if(form.id==='permissions-form') {
      const id=$('#lab-user').value, profiles=state.lab.state.users[id].perfis.filter(p=>p!=='Gestor Técnico');
      if($('#technical-profile').checked)profiles.push('Gestor Técnico');
      const permissions=new FormData(form).getAll('permissoes');
      await api('/api/lab/users/'+id,'PUT',{permissoes:permissions,perfis:profiles});
      state.lab.state.users[id].permissoes=permissions;state.lab.state.users[id].perfis=profiles;
      await refreshSession();notify('Permissões aplicadas.');
    } else if(form.id==='request-form') {
      const path=$('#request-path').value, method=$('#request-method').value;
      if(!path.startsWith('/api/v1/'))throw new Error('Use um caminho iniciado por /api/v1/.');
      const data=method==='GET'?undefined:JSON.parse($('#request-body').value);
      $('#request-result').textContent='Aguardando resposta…';
      const response=await fetch(path,{method,headers:method==='GET'?{}:{'Content-Type':'application/json'},body:data===undefined?undefined:JSON.stringify(data)});
      const type=response.headers.get('Content-Type')||'';
      const result=type.includes('application/json')?JSON.stringify(await response.json(),null,2):`Arquivo ${type} · ${(await response.blob()).size} bytes`;
      $('#request-result').textContent=`HTTP ${response.status}\n${result}`;
    } else if(form.id==='state-form') {
      const prepared=JSON.parse($('#state-json').value);
      confirmation('Substituir o estado em memória pela massa JSON?',async()=>{await api('/api/lab/state','PUT',prepared);await renderLab();notify('Massa JSON aplicada.');});
    }
  } catch(error) {notify(error.message,true);}
});
$('#busy').addEventListener('cancel',event=>event.preventDefault());
$('#details').addEventListener('close',()=>{state.detail=null;});
window.addEventListener('popstate',()=>render().catch(error=>notify(error.message,true)));
setInterval(()=>{
  if(document.hidden||location.pathname==='/laboratorio') return;
  if($('#feed')||!$('#notifications').hidden) refreshAlerts();
},2000);
render().catch(error=>notify(error.message,true));
