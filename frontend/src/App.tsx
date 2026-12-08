import { FormEvent, useEffect, useMemo, useState } from 'react'

declare global {
  interface Window {
    Telegram?: { WebApp?: any }
  }
}

type Tab = 'discover' | 'create' | 'profile'
type EventItem = {
  id: number
  title: string
  description: string
  category: string
  starts_at: string
  venue_name: string
  address: string
  city: string
  capacity: number
  joined_count: number
  organizer_id: number
  status: string
}

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const categories = [
  ['all', 'Все', 'All'],
  ['sports', 'Спорт', 'Sports'],
  ['languages', 'Языки', 'Languages'],
  ['games', 'Игры', 'Games'],
  ['creative', 'Творчество', 'Creative'],
  ['professional', 'Встречи', 'Meetups'],
] as const

const copy = {
  ru: {
    discover: 'Откройте что-то новое',
    subtitle: 'Интересные встречи в Гомеле',
    search: 'Поиск событий',
    city: 'Город',
    location: 'Рядом со мной',
    new: 'Создать событие',
    profile: 'Профиль',
    explore: 'Смотреть события',
    join: 'Записаться',
    leave: 'Отменить участие',
    joined: 'Вы записаны',
    waiting: 'Лист ожидания',
    cancel: 'Отменить',
    organizer: 'Организатор',
    spots: 'мест',
    free: 'Свободно',
    participants: 'участников',
    empty: 'Событий пока нет',
    emptyText: 'Попробуйте другую категорию или создайте первое событие.',
    title: 'Название события',
    category: 'Категория',
    description: 'Описание',
    date: 'Дата и время',
    venue: 'Место встречи',
    address: 'Адрес',
    capacity: 'Количество участников',
    publish: 'Опубликовать событие',
    details: 'Подробнее',
    close: 'Закрыть',
    history: 'История участия',
    hosted: 'Организовал',
    attended: 'Посетил',
    noHistory: 'У вас пока нет участия',
    myEvents: 'Мои события',
    noMyEvents: 'Создайте первое событие',
    privacy: 'Gather не публикует точное местоположение.',
  },
  be: {
    discover: 'Адкрыйце штосьці новае',
    subtitle: 'Цікавыя сустрэчы ў Гомелі',
    search: 'Пошук падзей',
    city: 'Горад',
    location: 'Каля мяне',
    new: 'Стварыць падзею',
    profile: 'Профіль',
    explore: 'Глядзець падзеі',
    join: 'Запісацца',
    leave: 'Адмяніць удзел',
    joined: 'Вы запісаныя',
    waiting: 'Спіс чакання',
    cancel: 'Адмяніць',
    organizer: 'Арганізатар',
    spots: 'месцаў',
    free: 'Свабодна',
    participants: 'удзельнікаў',
    empty: 'Падзей пакуль няма',
    emptyText: 'Паспрабуйце іншую катэгорыю або стварыце першую падзею.',
    title: 'Назва падзеі',
    category: 'Катэгорыя',
    description: 'Апісанне',
    date: 'Дата і час',
    venue: 'Месца сустрэчы',
    address: 'Адрас',
    capacity: 'Колькасць удзельнікаў',
    publish: 'Апублікаваць падзею',
    details: 'Падрабязней',
    close: 'Закрыць',
    history: 'Гісторыя ўдзелаў',
    hosted: 'Арганізаваў',
    attended: 'Наведаў',
    noHistory: 'У вас пакуль няма ўдзелаў',
    myEvents: 'Мае падзеі',
    noMyEvents: 'Стварыце першую падзею',
    privacy: 'Gather не публікуе дакладнае месцазнаходжанне.',
  },
  en: {
    discover: 'Discover something new',
    subtitle: 'Good gatherings around Gomel',
    search: 'Search activities',
    city: 'City',
    location: 'Near me',
    new: 'Create activity',
    profile: 'Profile',
    explore: 'Explore activities',
    join: 'Join activity',
    leave: 'Leave activity',
    joined: 'You joined',
    waiting: 'Waiting list',
    cancel: 'Cancel',
    organizer: 'Organizer',
    spots: 'spots',
    free: 'Available',
    participants: 'participants',
    empty: 'No activities yet',
    emptyText: 'Try another category or host the first one.',
    title: 'Activity title',
    category: 'Category',
    description: 'Description',
    date: 'Date and time',
    venue: 'Meeting place',
    address: 'Address',
    capacity: 'Number of participants',
    publish: 'Publish activity',
    details: 'View details',
    close: 'Close',
    history: 'Participation history',
    hosted: 'Hosted',
    attended: 'Attended',
    noHistory: 'No participation history yet',
    myEvents: 'My activities',
    noMyEvents: 'Create your first activity',
    privacy: 'Gather never publishes your exact location.',
  },
} as const

function chooseLang() {
  const telegramLanguage = window.Telegram?.WebApp?.initDataUnsafe?.user?.language_code
  const language = telegramLanguage || navigator.language || 'ru'
  return language.startsWith('be') ? 'be' : language.startsWith('en') ? 'en' : 'ru'
}

function formatDate(value: string, lang: 'ru' | 'be' | 'en') {
  const locale = lang === 'be' ? 'be-BY' : lang === 'ru' ? 'ru-RU' : 'en-US'
  return new Intl.DateTimeFormat(locale, {
    weekday: 'short',
    day: 'numeric',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(value))
}

function categoryName(category: string, lang: 'ru' | 'be' | 'en') {
  const item = categories.find(([key]) => key === category)
  if (!item) return category
  return lang === 'ru' ? item[1] : lang === 'be' ? item[1] : item[2]
}

export default function App() {
  const tg = window.Telegram?.WebApp
  const [lang, setLang] = useState<'ru' | 'be' | 'en'>(chooseLang())
  const [tab, setTab] = useState<Tab>('discover')
  const [category, setCategory] = useState('all')
  const [search, setSearch] = useState('')
  const [city, setCity] = useState('Gomel')
  const [events, setEvents] = useState<EventItem[]>([])
  const [profile, setProfile] = useState<any>(null)
  const [selected, setSelected] = useState<any>(null)
  const [loading, setLoading] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [coords, setCoords] = useState<{ lat: number; lon: number } | null>(null)
  const [form, setForm] = useState({
    title: '',
    description: '',
    category: 'games',
    starts_at: '',
    venue_name: '',
    address: '',
    capacity: 10,
    city: 'Gomel',
    country: 'Belarus',
  })

  const t = copy[lang]
  const headers = useMemo(() => ({
    Authorization: tg?.initData ? `tma ${tg.initData}` : '',
    'Content-Type': 'application/json',
  }), [tg?.initData])

  async function loadEvents() {
    setLoading(true)
    setError('')
    try {
      const params = new URLSearchParams({ city })
      if (category !== 'all') params.set('category', category)
      if (search.trim()) params.set('search', search.trim())
      if (coords) {
        params.set('lat', String(coords.lat))
        params.set('lon', String(coords.lon))
        params.set('radius_km', '100')
      }
      const response = await fetch(`${API}/api/v1/events?${params}`, { headers })
      if (!response.ok) throw new Error(await response.text())
      setEvents(await response.json())
    } catch (caught: any) {
      setError(caught.message?.includes('401') ? 'Open Gather inside Telegram to sign in' : 'Could not load activities')
    } finally {
      setLoading(false)
    }
  }

  async function loadProfile() {
    try {
      const response = await fetch(`${API}/api/v1/me`, { headers })
      if (response.ok) setProfile(await response.json())
    } catch {
      setProfile(null)
    }
  }

  useEffect(() => {
    tg?.ready()
    tg?.expand()
  }, [])

  useEffect(() => {
    const timer = window.setTimeout(loadEvents, search ? 250 : 0)
    loadProfile()
    return () => window.clearTimeout(timer)
  }, [category, city, coords, search])

  async function request(path: string, method = 'POST', body?: any) {
    setBusy(true)
    setError('')
    setSuccess('')
    try {
      const response = await fetch(`${API}${path}`, {
        method,
        headers,
        body: body ? JSON.stringify(body) : undefined,
      })
      const text = await response.text()
      const data = text ? JSON.parse(text) : {}
      if (!response.ok) throw new Error(data.detail || 'Request failed')
      await loadEvents()
      await loadProfile()
      if (selected) await openEvent(selected.id)
      return data
    } catch (caught: any) {
      setError(caught.message || 'Request failed')
      return null
    } finally {
      setBusy(false)
    }
  }

  async function openEvent(id: number) {
    try {
      const response = await fetch(`${API}/api/v1/events/${id}`, { headers })
      if (!response.ok) throw new Error('Could not open activity')
      setSelected(await response.json())
    } catch (caught: any) {
      setError(caught.message)
    }
  }

  function locate() {
    if (tg?.LocationManager) {
      tg.LocationManager.init(() => {
        tg.LocationManager.getLocation((location: any) => {
          if (location) setCoords({ lat: location.latitude, lon: location.longitude })
          else setError(t.privacy)
        })
      })
    } else if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        position => setCoords({ lat: position.coords.latitude, lon: position.coords.longitude }),
        () => setError(t.privacy),
      )
    }
  }

  async function publish(event: FormEvent) {
    event.preventDefault()
    const payload = { ...form, starts_at: new Date(form.starts_at).toISOString() }
    const result = await request('/api/v1/events', 'POST', payload)
    if (result) {
      setSuccess(lang === 'ru' ? 'Событие опубликовано' : lang === 'be' ? 'Падзея апублікавана' : 'Activity published')
      setTab('discover')
      setCategory('all')
      setForm({ ...form, title: '', description: '', starts_at: '', venue_name: '', address: '' })
    }
  }

  async function cancelEvent(id: number) {
    if (!window.confirm(lang === 'en' ? 'Cancel this activity?' : lang === 'be' ? 'Адмяніць гэту падзею?' : 'Отменить это событие?')) return
    const result = await request(`/api/v1/events/${id}/cancel`)
    if (result) {
      setSelected(null)
      setSuccess(lang === 'en' ? 'Activity cancelled' : lang === 'be' ? 'Падзея адменена' : 'Событие отменено')
    }
  }

  const hostedEvents = events.filter(event => profile?.id === event.organizer_id)

  return (
    <div className="app-shell">
      <header className="topbar">
        <button className="brand" onClick={() => setTab('discover')} aria-label="Gather home">
          gather<span>.</span>
        </button>
        <div className="top-actions">
          <select value={lang} onChange={event => setLang(event.target.value as 'ru' | 'be' | 'en')} aria-label="Language">
            <option value="ru">RU</option>
            <option value="be">BE</option>
            <option value="en">EN</option>
          </select>
          <button className="avatar" onClick={() => setTab('profile')} aria-label={t.profile}>
            {(profile?.first_name?.[0] || 'G').toUpperCase()}
          </button>
        </div>
      </header>

      {tab === 'discover' && (
        <main className="main-content">
          <section className="hero">
            <div>
              <p className="eyebrow">GOMEL · BELARUS</p>
              <h1>{t.discover}</h1>
              <p>{t.subtitle}</p>
            </div>
            <button className="primary hero-button" onClick={() => setTab('create')}>+ {t.new}</button>
          </section>

          <section className="search-row" aria-label="Event search">
            <label className="search-box">
              <span aria-hidden="true">⌕</span>
              <input value={search} onChange={event => setSearch(event.target.value)} placeholder={t.search} />
            </label>
            <label className="city-box">
              <span aria-hidden="true">⌖</span>
              <input value={city} onChange={event => setCity(event.target.value)} aria-label={t.city} />
            </label>
            <button className="location-button" onClick={locate} title={t.location}>⌖</button>
          </section>

          <nav className="category-row" aria-label="Categories">
            {categories.map(([key, russian, english]) => (
              <button
                key={key}
                className={category === key ? 'selected' : ''}
                onClick={() => setCategory(key)}
              >
                {lang === 'ru' ? russian : lang === 'be' ? (key === 'all' ? 'Усе' : russian) : english}
              </button>
            ))}
          </nav>

          {error && <div className="notice error-notice" role="alert">{error}</div>}
          {success && <div className="notice success-notice" role="status">{success}</div>}

          {loading ? (
            <div className="event-grid">
              {[1, 2, 3].map(item => <div className="event-card skeleton" key={item}><div /><div /><div /></div>)}
            </div>
          ) : events.length === 0 ? (
            <div className="empty-state">
              <div className="empty-mark">g.</div>
              <h2>{t.empty}</h2>
              <p>{t.emptyText}</p>
              <button className="primary" onClick={() => setTab('create')}>+ {t.new}</button>
            </div>
          ) : (
            <div className="event-grid">
              {events.map(event => {
                const participation = profile?.participations?.find((item: any) => item.event_id === event.id)
                const isOrganizer = profile?.id === event.organizer_id
                const remaining = Math.max(0, event.capacity - (event.joined_count || 0))
                return (
                  <article className="event-card" key={event.id} onClick={() => openEvent(event.id)}>
                    <div className={`event-cover cover-${event.category}`}>
                      <span className="category-pill">{categoryName(event.category, lang)}</span>
                      <span className="date-block">
                        <strong>{new Date(event.starts_at).getDate()}</strong>
                        <small>{new Intl.DateTimeFormat(lang === 'en' ? 'en-US' : lang === 'be' ? 'be-BY' : 'ru-RU', { month: 'short' }).format(new Date(event.starts_at))}</small>
                      </span>
                    </div>
                    <div className="event-body">
                      <p className="event-time">{formatDate(event.starts_at, lang)}</p>
                      <h2>{event.title}</h2>
                      <p className="event-description">{event.description}</p>
                      <p className="venue">⌖ {event.venue_name}</p>
                      <div className="event-footer">
                        <span>{remaining} {t.free}</span>
                        {isOrganizer ? (
                          <button className="secondary" onClick={clickEvent => { clickEvent.stopPropagation(); cancelEvent(event.id) }}>{t.cancel}</button>
                        ) : participation?.status === 'joined' ? (
                          <button className="secondary" onClick={clickEvent => { clickEvent.stopPropagation(); request(`/api/v1/events/${event.id}/leave`) }}>{t.leave}</button>
                        ) : participation?.status === 'waiting' ? (
                          <button className="secondary" onClick={clickEvent => { clickEvent.stopPropagation(); openEvent(event.id) }}>{t.waiting}</button>
                        ) : (
                          <button className="join-button" onClick={clickEvent => { clickEvent.stopPropagation(); request(`/api/v1/events/${event.id}/join`) }} disabled={busy}>{remaining === 0 ? t.waiting : t.join}</button>
                        )}
                      </div>
                    </div>
                  </article>
                )
              })}
            </div>
          )}
        </main>
      )}

      {tab === 'create' && (
        <main className="main-content form-page">
          <div className="page-heading">
            <button className="back-button" onClick={() => setTab('discover')}>←</button>
            <div>
              <p className="eyebrow">GATHER HOSTS</p>
              <h1>{t.new}</h1>
            </div>
          </div>
          {error && <div className="notice error-notice" role="alert">{error}</div>}
          <form className="activity-form" onSubmit={publish}>
            <div className="form-section">
              <label>{t.title}<input required minLength={4} maxLength={120} value={form.title} onChange={event => setForm({ ...form, title: event.target.value })} /></label>
              <label>{t.category}<select value={form.category} onChange={event => setForm({ ...form, category: event.target.value })}>{categories.slice(1).map(([key, russian, english]) => <option value={key} key={key}>{lang === 'ru' ? russian : lang === 'be' ? russian : english}</option>)}</select></label>
              <label>{t.description}<textarea required maxLength={2000} value={form.description} onChange={event => setForm({ ...form, description: event.target.value })} /></label>
            </div>
            <div className="form-section">
              <label>{t.date}<input required type="datetime-local" value={form.starts_at} onChange={event => setForm({ ...form, starts_at: event.target.value })} /></label>
              <label>{t.venue}<input required minLength={2} value={form.venue_name} onChange={event => setForm({ ...form, venue_name: event.target.value })} /></label>
              <label>{t.address}<input required minLength={3} value={form.address} onChange={event => setForm({ ...form, address: event.target.value })} /></label>
              <label>{t.capacity}<input required type="number" min={2} max={200} value={form.capacity} onChange={event => setForm({ ...form, capacity: Number(event.target.value) })} /></label>
            </div>
            <button className="primary publish-button" disabled={busy}>{busy ? '…' : t.publish}</button>
          </form>
        </main>
      )}

      {tab === 'profile' && (
        <main className="main-content profile-page">
          <div className="profile-card">
            <div className="profile-avatar">{(profile?.first_name?.[0] || 'G').toUpperCase()}</div>
            <div>
              <p className="eyebrow">GATHER MEMBER</p>
              <h1>{profile?.first_name || 'Gather member'}</h1>
              <p className="muted">@{profile?.username || 'gather'}</p>
            </div>
          </div>
          <div className="stats-grid">
            <div><strong>{profile?.hosted || hostedEvents.length}</strong><span>{t.hosted}</span></div>
            <div><strong>{profile?.attended || 0}</strong><span>{t.attended}</span></div>
          </div>
          <section className="profile-section">
            <h2>{t.myEvents}</h2>
            {hostedEvents.length ? hostedEvents.map(event => <button className="history-row" key={event.id} onClick={() => openEvent(event.id)}><span>{event.title}</span><b>{formatDate(event.starts_at, lang)}</b></button>) : <div className="mini-empty">{t.noMyEvents}</div>}
          </section>
          <section className="profile-section">
            <h2>{t.history}</h2>
            {profile?.participations?.length ? profile.participations.map((participation: any) => <div className="history-row" key={participation.event_id}><span>Event #{participation.event_id}</span><b>{participation.status}{participation.attended ? ' · ✓' : ''}</b></div>) : <div className="mini-empty">{t.noHistory}</div>}
          </section>
          <p className="privacy-note">🔒 {t.privacy}</p>
        </main>
      )}

      {selected && (
        <div className="modal-backdrop" onClick={() => setSelected(null)}>
          <aside className="event-drawer" onClick={event => event.stopPropagation()}>
            <button className="drawer-close" onClick={() => setSelected(null)} aria-label={t.close}>×</button>
            <div className={`drawer-cover cover-${selected.category}`}>
              <span className="category-pill">{categoryName(selected.category, lang)}</span>
            </div>
            <div className="drawer-content">
              <p className="event-time">{formatDate(selected.starts_at, lang)}</p>
              <h1>{selected.title}</h1>
              <p className="drawer-description">{selected.description}</p>
              <div className="detail-list">
                <div><span>⌖</span><p><b>{selected.venue_name}</b><small>{selected.address}</small></p></div>
                <div><span>◎</span><p><b>{selected.joined_count}/{selected.capacity}</b><small>{t.participants}</small></p></div>
                <div><span>G</span><p><b>{selected.organizer.first_name}</b><small>{t.organizer}{selected.organizer_rating ? ` · ★ ${selected.organizer_rating}` : ''}</small></p></div>
              </div>
              {selected.is_organizer ? (
                <button className="danger-button" onClick={() => cancelEvent(selected.id)}>{t.cancel}</button>
              ) : selected.participation_status === 'joined' ? (
                <button className="secondary full-button" onClick={() => request(`/api/v1/events/${selected.id}/leave`)}>{t.leave}</button>
              ) : (
                <button className="join-button full-button" onClick={() => request(`/api/v1/events/${selected.id}/join`)} disabled={busy}>{selected.joined_count >= selected.capacity ? t.waiting : t.join}</button>
              )}
            </div>
          </aside>
        </div>
      )}

      <nav className="bottom-nav" aria-label="Main navigation">
        <button className={tab === 'discover' ? 'active' : ''} onClick={() => setTab('discover')}><span>⌂</span><small>{lang === 'ru' ? 'События' : lang === 'be' ? 'Падзеі' : 'Discover'}</small></button>
        <button className="nav-create" onClick={() => setTab('create')}><span>+</span></button>
        <button className={tab === 'profile' ? 'active' : ''} onClick={() => setTab('profile')}><span>○</span><small>{t.profile}</small></button>
      </nav>
    </div>
  )
}
