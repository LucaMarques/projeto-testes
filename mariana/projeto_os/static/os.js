const form=document.querySelector('#form-ordem'), body=document.querySelector('#ordens tbody');
const msg=document.querySelector('#mensagem');
const filtros=()=>new URLSearchParams(Object.fromEntries(
  ['busca','status','servico_id','prestador_id','data_abertura_inicio','data_prevista_fim']
  .map(id=>[id,document.getElementById(id).value]).filter(([,value])=>value)));
const aviso=(texto,ok=false)=>{msg.textContent=texto;msg.classList.toggle('ok',ok)};
async function consultar(){const response=await fetch('/api/ordens?'+filtros());const rows=await response.json();body.replaceChildren();
  if(!response.ok){aviso(rows.error);return}
  for(const row of rows){const tr=document.createElement('tr');
    for(const key of ['id','descricao','servico_id','prestador_id','custo','status']){const td=document.createElement('td');td.textContent=row[key];tr.append(td)}
    const actions=document.createElement('td');for(const [label,action] of [['Editar','edit'],['Excluir','delete']]){const button=document.createElement('button');button.textContent=label;button.onclick=()=>action==='edit'?editar(row):excluir(row.id);actions.append(button)}tr.append(actions);body.append(tr)}
  aviso(rows.length+' ordem(ns) encontrada(s).',true);
  const stats=await (await fetch('/api/ordens/indicadores')).json();
  document.getElementById('indicadores').textContent=Object.entries(stats).map(([name,count])=>`${name}: ${count}`).join(' · ')}
function editar(row){for(const key of ['id','descricao','servico_id','prestador_id','custo','data_abertura','data_prevista'])form.elements[key].value=row[key];form.scrollIntoView();}
async function excluir(id){if(!confirm('Excluir '+id+'?'))return;const response=await fetch('/api/ordens/'+encodeURIComponent(id),{method:'DELETE'});const data=await response.json();aviso(response.ok?'OS excluída.':data.error,response.ok);if(response.ok)consultar()}
form.addEventListener('submit',async event=>{event.preventDefault();const data=Object.fromEntries(new FormData(form));const id=data.id;delete data.id;const response=await fetch(id?'/api/ordens/'+encodeURIComponent(id):'/api/ordens',{method:id?'PUT':'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});const result=await response.json();aviso(response.ok?'OS salva.':result.error,response.ok);if(response.ok){form.reset();consultar()}});
document.querySelector('#consultar').onclick=consultar;
document.querySelector('#exportar').onclick=()=>{location.href='/api/ordens/exportar/csv?'+filtros()};
document.querySelector('#exportar-pdf').onclick=()=>{location.href='/api/ordens/exportar/pdf?'+filtros()};
consultar();
