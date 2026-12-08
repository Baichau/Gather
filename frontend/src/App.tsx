import { useEffect, useMemo, useState } from 'react'

declare global { interface Window { Telegram?: { WebApp?: any } } }
const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const dict:any = {
 ru:{discover:'События рядом',create:'Создать',profile:'Профиль',all:'Все',sports:'Спорт',languages:'Языки',games:'Игры',creative:'Творчество',professional:'Встречи',join:'Записаться',spots:'мест осталось',new:'Новое событие',title:'Название',description:'Описание',date:'Дата и время',venue:'Место встречи',address:'Адрес',capacity:'Количество мест',publish:'Опубликовать',empty:'Пока нет событий. Создайте первое!',location:'Использовать моё местоположение',city:'Город'},
 be:{discover:'Падзеі побач',create:'Стварыць',profile:'Профіль',all:'Усе',sports:'Спорт',languages:'Мовы',games:'Гульні',creative:'Творчасць',professional:'Сустрэчы',join:'Далучыцца',spots:'месцаў засталося',new:'Новая падзея',title:'Назва',description:'Апісанне',date:'Дата і час',venue:'Месца сустрэчы',address:'Адрас',capacity:'Колькасць месцаў',publish:'Апублікаваць',empty:'Падзей пакуль няма. Стварыце першую!',location:'Выкарыстаць маё месцазнаходжанне',city:'Горад'},
 en:{discover:'Activities near you',create:'Create',profile:'Profile',all:'All',sports:'Sports',languages:'Languages',games:'Games',creative:'Creative',professional:'Meetups',join:'Join activity',spots:'spots left',new:'New activity',title:'Title',description:'Description',date:'Date and time',venue:'Meeting place',address:'Address',capacity:'Capacity',publish:'Publish activity',empty:'No activities yet. Host the first one!',location:'Use my location',city:'City'}
}
const categories=['all','sports','languages','games','creative','professional']
function chooseLang(){const l=window.Telegram?.WebApp?.initDataUnsafe?.user?.language_code || navigator.language || 'ru';return l.startsWith('be')?'be':l.startsWith('en')?'en':'ru'}
export default function App(){
 const tg=window.Telegram?.WebApp
 const [lang,setLang]=useState(chooseLang()),[tab,setTab]=useState('discover'),[cat,setCat]=useState('all')
 const [events,setEvents]=useState<any[]>([]),[error,setError]=useState(''),[busy,setBusy]=useState(false)
 const [city,setCity]=useState('Gomel'),[coords,setCoords]=useState<{lat:number,lon:number}|null>(null)
 const [form,setForm]=useState<any>({title:'',description:'',category:'languages',starts_at:'',venue_name:'',address:'',capacity:10,city:'Gomel',country:'Belarus'})
 const t=dict[lang]
 const headers=useMemo(()=>({Authorization:tg?.initData?`tma ${tg.initData}`:'', 'Content-Type':'application/json'}),[tg?.initData])
 async function load(){try{const p=new URLSearchParams({city});if(cat!=='all')p.set('category',cat);if(coords){p.set('lat',String(coords.lat));p.set('lon',String(coords.lon))}const r=await fetch(`${API}/api/v1/events?${p}`,{headers});if(!r.ok)throw new Error(await r.text());setEvents(await r.json());setError('')}catch(e:any){setError(e.message.includes('401')?'Open Gather inside Telegram to sign in':e.message)}}
 useEffect(()=>{tg?.ready();tg?.expand();load()},[cat,city,coords])
 async function action(path:string,body?:any){setBusy(true);try{const r=await fetch(`${API}${path}`,{method:body?'POST':'POST',headers,body:body?JSON.stringify(body):undefined});const data=await r.json();if(!r.ok)throw new Error(data.detail||'Request failed');await load();return data}catch(e:any){setError(e.message)}finally{setBusy(false)}}
 function locate(){if(tg?.LocationManager){tg.LocationManager.init(()=>tg.LocationManager.getLocation((v:any)=>{if(v)setCoords({lat:v.latitude,lon:v.longitude});else setError('Location permission was not granted. You can still search by city.')}))}else if(navigator.geolocation){navigator.geolocation.getCurrentPosition(p=>setCoords({lat:p.coords.latitude,lon:p.coords.longitude}),()=>setError('Location unavailable; use city search.'))}}
 async function publish(e:any){e.preventDefault();const payload={...form,starts_at:new Date(form.starts_at).toISOString()};const out=await action('/api/v1/events',payload);if(out){setTab('discover');setCat('all');setForm({...form,title:'',description:''})}}
 return <main>
  <header><div><div className="brand">gather<span>.</span></div><small>📍 {city}, Belarus</small></div><select value={lang} onChange={e=>setLang(e.target.value)} aria-label="Language"><option value="ru">RU</option><option value="be">BE</option><option value="en">EN</option></select></header>
  <div className="cityrow"><input value={city} onChange={e=>setCity(e.target.value)} aria-label={t.city}/><button className="light" onClick={locate}>⌖ {t.location}</button></div>
  <nav>{(['discover','create','profile'] as const).map(x=><button className={tab===x?'active':''} onClick={()=>setTab(x)}>{t[x]}</button>)}</nav>
  {error&&<div className="notice">{error}</div>}
  {tab==='discover'&&<><h1>{t.discover}</h1><div className="filters">{categories.map(c=><button className={cat===c?'selected':''} onClick={()=>setCat(c)}>{t[c]}</button>)}</div>
   {events.length===0?<div className="empty">{t.empty}</div>:events.map(ev=><article className="event"><div className="eventtop"><span className="category">{t[ev.category]||ev.category}</span><span>{new Date(ev.starts_at).toLocaleString(lang)}</span></div><h2>{ev.title}</h2><p>{ev.description}</p><div className="muted">📍 {ev.venue_name}, {ev.address}</div><div className="eventfoot"><span>{ev.city}</span><button disabled={busy} onClick={()=>action(`/api/v1/events/${ev.id}/join`)}>{t.join}</button></div></article>)}
  </>}
  {tab==='create'&&<><h1>{t.new}</h1><form onSubmit={publish}>
   <label>{t.title}<input required minLength={4} maxLength={120} value={form.title} onChange={e=>setForm({...form,title:e.target.value})}/></label>
   <label>Category<select value={form.category} onChange={e=>setForm({...form,category:e.target.value})}>{categories.slice(1).map(c=><option value={c}>{t[c]}</option>)}</select></label>
   <label>{t.description}<textarea value={form.description} onChange={e=>setForm({...form,description:e.target.value})}/></label>
   <label>{t.date}<input required type="datetime-local" value={form.starts_at} onChange={e=>setForm({...form,starts_at:e.target.value})}/></label>
   <label>{t.venue}<input required value={form.venue_name} onChange={e=>setForm({...form,venue_name:e.target.value})}/></label>
   <label>{t.address}<input required value={form.address} onChange={e=>setForm({...form,address:e.target.value})}/></label>
   <label>{t.capacity}<input type="number" min="2" max="200" value={form.capacity} onChange={e=>setForm({...form,capacity:Number(e.target.value)})}/></label>
   <button className="primary" disabled={busy}>{busy?'…':t.publish}</button>
  </form></>}
  {tab==='profile'&&<><h1>{t.profile}</h1><p className="muted">Telegram identity · {lang.toUpperCase()}</p><button className="light" onClick={()=>setTab('discover')}>← {t.discover}</button></>}
  <footer>Gather · Gomel <span>Meet people. Do things.</span></footer>
 </main>
}
