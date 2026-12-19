const shows=[['Северный свет','Электроника','18 июня','20:00',1900],['Тихий океан','Инди-поп','19 июня','19:30',2300],['Линии джаза','Джаз-квартет','20 июня','18:00',1600]];
let architecture='layered',fare='regular';
let show=1,seat=null,tickets=[],issued=readDemo({next:1,items:[]});
const row=n=>Math.ceil(n/8),place=n=>(n-1)%8+1,where=n=>`Ряд ${row(n)} · Место ${place(n)}`;
const price=()=>fare==='student'?Math.round(shows[show-1][4]*.8):shows[show-1][4]+(seat<=16?500:0);
const route=()=>architecture==='hex'?'/api/hex/tickets':'/api/tickets';
function paint(){
 const [name,genre,day,start,cost]=shows[show-1];
 const booked=tickets.filter(t=>t.show_id===show).map(t=>t.seat);
 const hall=Array.from({length:6},(_,r)=>`<div class="seats"><small>${r+1}</small>${Array.from({length:8},(_,k)=>{
  const n=8*r+k+1,busy=booked.includes(n);
  return btn('seat:'+n,seat===n?icon('check',16):String(k+1),busy?'busy':seat===n?'picked':n<=16?'front':'',`aria-label="${where(n)}" aria-pressed="${n===seat}" ${busy?'disabled':''}`)
 }).join('')}<small>${r+1}</small></div>`).join('');
 root.innerHTML=intro('ticket','Летняя программа · 2027',btn('tickets',icon('ticket')+'Билеты · '+tickets.length,'secondary'))+`
 <div class="showbar">${shows.map(([title,,d],i)=>btn('show:'+(i+1),'<b>'+d+'</b> '+title,i===show-1?'active':'')).join('')}</div>
 <section class="poster p${show}"><div class="music" aria-hidden="true">${Array.from({length:27},(_,i)=>`<i style="--i:${i}"></i>`).join('')}</div><div class="eyebrow">${genre} / Большой зал</div><h1>${name}</h1><p>${day} 2027 · ${start} &nbsp; / &nbsp; 16+</p></section>
 <div class="layout"><div class="card plan"><div class="pair"><h2>Выберите место</h2><small class="dim">${48-booked.length} из 48 свободно</small></div><div class="stage">СЦЕНА</div>${hall}
 <div class="legend"><span>${rub(cost)}</span><span>${rub(cost+500)}</span><span>Занято</span></div></div>
 <aside class="card bill"><div class="eyebrow">Входной билет</div><h2>${name}</h2><p>${day} · ${start} · Большой зал</p><div class="line"></div><h3>${seat?where(seat):'Место не выбрано'}</h3>
 <div class="option-box">
 <label>Как обработать покупку<select id="architecture"><option value="layered">Слоистая архитектура</option><option value="hex" ${architecture==='hex'?'selected':''}>Гексагональная архитектура</option></select></label>
 <code>POST ${route()}</code>
 <label>Тариф<select id="fare"><option value="regular">Обычный</option><option value="student" ${fare==='student'?'selected':''}>Студенческий · −20%</option></select></label>
 ${fare==='student'?'<small>Скидка доступна с третьего ряда.</small>':''}</div>
 <div class="pair"><span>Итого</span><strong>${seat?(fare==='student'&&seat<=16?'Недоступно':rub(price())):'—'}</strong></div>
 ${btn('buy','Оформить билет '+icon('right'),'primary wide',seat?'':'disabled')}<small class="dim">Учебная бронь без оплаты</small></aside></div>`;
}
function list(){
 panel('Мои билеты',`<div class="gap">${tickets.map(t=>`<article class="card"><small>№ ${t.id} · ${esc(t.day)}</small><h3>${esc(t.title)}</h3><p>${where(t.seat)} · ${t.fare==='student'?'Студенческий':'Обычный'}</p><div class="pair"><b>${rub(t.amount)}</b>${btn('cancel:'+t.id,'Отменить','secondary')}</div></article>`).join('')||'<p>Ваши билеты появятся здесь.</p>'}${tickets.length?btn('export','Скачать продажи CSV','secondary'):''}</div>`)
}
async function refresh(){
 tickets=await call('GET','/api/tickets',null,()=>{issued=readDemo(issued);return issued.items});
 if(tickets.some(t=>t.show_id===show&&t.seat===seat))seat=null;
 paint()
}
async function action(a,v){
 if(a==='show'){show=+v;seat=null;await refresh()}
 if(a==='seat'){seat=seat===+v?null:+v;paint()}
 if(a==='tickets'){await refresh();list()}
 if(a==='buy'&&seat){
  const payload={show_id:show,seat,fare},amount=price();
  try{
   const created=await call('POST',route(),payload,()=>{
    if(payload.fare==='student'&&payload.seat<=16)throw Error('Студенческий тариф действует с третьего ряда');
    const db=readDemo(issued);
    if(db.items.some(t=>t.show_id===show&&t.seat===seat))throw Error('Это место уже занято');
    const ticket={...payload,amount,id:db.next++,day:'2027-06-'+(show+17),title:shows[show-1][0]};
    db.items.unshift(ticket);persist(db);return ticket
   });
   seat=null;await refresh();
   panel('Билет оформлен',`<div class="gap"><small>POST ${route()} · 201</small><h3>${shows[created.show_id-1][0]} · № ${created.id}</h3><p>${where(created.seat)} · ${rub(created.amount)}</p>${btn('tickets','Открыть билеты','primary')}</div>`)
  }catch(e){await refresh();throw e}
 }
 if(a==='cancel'){panel('Отменить билет № '+Number(v)+'?',jump('confirm:'+v,'Освободить место')+btn('exit','Оставить билет'))}
 if(a==='confirm'){
  await call('DELETE','/api/tickets/'+v,null,()=>{const db=readDemo(issued);db.items=db.items.filter(t=>t.id!==+v);persist(db);return {cancelled:+v}});
  await refresh();list()
 }
 if(a==='export')download('tickets.csv','source,external_id,day,category,amount\n'+tickets.map(t=>['seats',t.id,t.day,'Билеты',t.amount].join(',')).join('\n'))
}
async function main(){await refresh();window.addEventListener('storage',e=>{if(!live&&e.key===storeKey)refresh()})}
document.addEventListener('change',e=>{
 if(e.target.id==='architecture'){architecture=e.target.value;paint()}
 if(e.target.id==='fare'){fare=e.target.value;paint()}
});
boot()
