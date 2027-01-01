import React, { useEffect, useState, useRef } from 'react'
import { Activity, ArrowDown, ArrowUp, BarChart3, Bot, ChevronLeft, ChevronRight, Database, Gamepad2, Globe2, Layers, Search, SlidersHorizontal, Sparkles, TrendingUp, X, Send, ExternalLink, GitCompareArrows, Menu, CalendarDays, House, MessageCircle, Monitor, Tag, RotateCcw, Lightbulb, Check } from 'lucide-react'
import { ResponsiveContainer, BarChart, Bar, AreaChart, Area, ScatterChart, Scatter, ReferenceLine, XAxis, YAxis, CartesianGrid, Tooltip, Legend, PieChart, Pie, Cell, LabelList } from 'recharts'
import { api, emptyFilters, number, millions, queryString } from './api'

// A2 - Shared chart palette (defined in styles.css)
const colors = ['var(--chart-blue)', 'var(--chart-teal)', 'var(--chart-amber)', 'var(--chart-purple)']
const axis = { fill: 'var(--muted)', fontSize: 11 }
const tooltip = { background: 'var(--panel)', border: '1px solid var(--line)', borderRadius: 8, color: 'var(--text)' }
const nav = [
  ['overview','Market Overview',House], ['insights','EDA Insights',BarChart3], ['games','Game Library',Layers],
  ['predict','Sales Prediction',TrendingUp], ['assistant','Ask GameScope',MessageCircle]
]

function useRequest(url) {
  const [state, setState] = useState({ loading: true, data: null, error: '' })
  const [revision, setRevision] = useState(0)
  useEffect(() => {
    if (!url) return
    const controller = new AbortController()
    setState({ loading: true, data: null, error: '' })
    api(url, { signal: controller.signal }).then(data => setState({ data, loading: false, error: '' }))
      .catch(error => { if (error.name !== 'AbortError') setState({ data: null, loading: false, error: error.message }) })
    return () => controller.abort()
  }, [url, revision])
  return { ...state, retry: () => setRevision(r => r + 1) }
}

// Recheck the lightweight health endpoint without clearing visible page data.
function useHealth() {
  const [state, setState] = useState({ loading: true, data: null, error: '' })
  const [revision, setRevision] = useState(0)
  useEffect(() => {
    let active = true, timer, controller, timeout
    const check = async () => {
      controller = new AbortController()
      timeout = setTimeout(() => controller.abort(), 5000)
      try {
        const data = await api('/api/health', { signal: controller.signal })
        if (active) setState({ loading: false, data, error: '' })
      } catch (error) {
        if (active) setState({ loading: false, data: null, error: error.name === 'AbortError' ? 'Health check timed out.' : error.message })
      } finally {
        clearTimeout(timeout)
        if (active) timer = setTimeout(check, 10000)
      }
    }
    check()
    return () => {
      active = false
      clearTimeout(timer)
      clearTimeout(timeout)
      controller?.abort()
    }
  }, [revision])
  return { ...state, retry: () => {
    setState({ loading: true, data: null, error: '' })
    setRevision(r => r + 1)
  } }
}

function RequestState({ state, children }) {
  if (state.error) return <div className="notice error" role="alert"><strong>Unable to load</strong><p>{state.error}</p><button className="secondary" onClick={state.retry}>Retry</button></div>
  if (state.loading) return <div className="skeleton-panel" role="status"><span className="spinner" /> Loading live data…</div>
  return state.data ? children(state.data) : null
}

function Brand() {
  return <div className="brand"><span className="brandmark controller-logo" aria-hidden="true"/><div>Game<span>Scope</span><small>Market intelligence</small></div></div>
}

function SidebarArt() {
  // Display only the mountain and flag region of the approved design asset.
  return <div className="sidebar-art" aria-hidden="true"/>
}

function App() {
  const [page, setPage] = useState('overview')
  const [filters, setFilters] = useState(emptyFilters)
  const [menuOpen, setMenuOpen] = useState(false)
  const [mobile, setMobile] = useState(() => window.matchMedia('(max-width: 900px)').matches)
  const menuButton = useRef(null), sidebarRef = useRef(null), mainRef = useRef(null), contentRef = useRef(null)
  const previousPage = useRef(page), searchRequested = useRef(false)
  const health = useHealth()
  const options = useRequest('/api/options')
  const validRange = !filters.year_from || !filters.year_to || +filters.year_from <= +filters.year_to
  const q = queryString(filters)
  const go = id => { setPage(id); setMenuOpen(false); window.scrollTo(0,0) }
  const goToSearch = () => {
    if (page === 'games') {
      const target = contentRef.current?.querySelector('#game-search') || contentRef.current
      target?.focus()
    } else {
      searchRequested.current = true
      go('games')
    }
  }
  useEffect(() => {
    const media = window.matchMedia('(max-width: 900px)')
    const update = () => { setMobile(media.matches); if (!media.matches) setMenuOpen(false) }
    media.addEventListener('change', update)
    return () => media.removeEventListener('change', update)
  }, [])
  useEffect(() => {
    if (!mobile || !menuOpen) return
    const oldOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    const main = mainRef.current
    main.inert = true
    const items = () => [...sidebarRef.current.querySelectorAll('button, a[href]')]
    items()[0]?.focus()
    const key = e => {
      if (e.key === 'Escape') setMenuOpen(false)
      if (e.key === 'Tab') {
        const list = items(), first = list[0], last = list[list.length - 1]
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last?.focus() }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first?.focus() }
      }
    }
    document.addEventListener('keydown', key)
    return () => {
      main.inert = false
      document.body.style.overflow = oldOverflow
      document.removeEventListener('keydown', key)
      if (window.matchMedia('(max-width: 900px)').matches) menuButton.current?.focus()
      else sidebarRef.current?.querySelector('[aria-current="page"]')?.focus()
    }
  }, [mobile, menuOpen])
  useEffect(() => {
    if (previousPage.current !== page) {
      previousPage.current = page
      const search = searchRequested.current && page === 'games'
        ? contentRef.current?.querySelector('#game-search')
        : null
      searchRequested.current = false
      if (search) {
        search.focus()
        return
      }
      const heading = contentRef.current?.querySelector('h1')
      if (heading) heading.focus({ preventScroll: true })
      else contentRef.current?.focus({ preventScroll: true })
    }
  }, [page])
  const current = nav.find(x => x[0] === page)
  return <div className="shell">
    {!(mobile && menuOpen) && <a className="skip-link" href="#workspace-content" onClick={e=>{e.preventDefault();contentRef.current?.focus();contentRef.current?.scrollIntoView({block:"start"})}}>Skip to page content</a>}
    {mobile && menuOpen && <div className="drawer-backdrop" onClick={() => setMenuOpen(false)} aria-hidden="true"/>}
    <aside ref={sidebarRef} id="workspace-navigation" className={`sidebar ${menuOpen ? 'open' : ''}`} role={mobile && menuOpen ? 'dialog' : undefined} aria-modal={mobile && menuOpen ? true : undefined} aria-label="GameScope navigation">
      <button className="icon-btn close-menu" aria-label="Close menu" onClick={()=>setMenuOpen(false)}><X/></button>
      <Brand/>
      <div className="nav-section"><p className="nav-caption">Explore / Analytics</p><nav aria-label="Main navigation">{nav.map(([id,label,Icon],i) => <button key={id} onClick={() => go(id)} className={page === id ? 'nav-item active' : 'nav-item'} aria-current={page === id ? 'page' : undefined}><Icon size={22}/><span className="nav-number">{String(i+1).padStart(2,'0')}</span><span>{label}</span></button>)}</nav></div>
      <div className="sidebar-landscape"><SidebarArt/></div>
      <div className="side-bottom"><strong>GAMESCOPE / V1.0</strong><small>Gaming Analytics Workspace</small><a href="https://github.com/Abdullah7133/Gamescope" target="_blank" rel="noreferrer">Project repository <ExternalLink size={13}/></a></div>
    </aside>
    <main ref={mainRef} className={`main page-${page}`} aria-hidden={mobile && menuOpen ? true : undefined}>
      <header className="topbar"><button ref={menuButton} className="icon-btn mobile-menu" aria-label="Open menu" aria-controls="workspace-navigation" aria-expanded={menuOpen} onClick={() => setMenuOpen(true)}><Menu/></button><div className="mobile-brand"><Brand/></div><div className="breadcrumb">Workspace <ChevronRight size={15}/> <span>{current[1]}</span></div><div className="header-actions"><button className="header-search" onClick={goToSearch}><Search size={18}/><span>Search games</span></button><div className="service" role="status" title={health.loading ? "Connecting" : health.data?.status === "ok" ? "API online" : "API unavailable"}><span className={`status-dot ${health.data?.status === 'ok' ? 'online' : ''}`}/>{health.loading ? 'Connecting' : health.data?.status === 'ok' ? 'API online' : 'API unavailable'}</div><span className="workspace-avatar" aria-label="GameScope">GS</span></div></header>
      <div className="content" id="workspace-content" ref={contentRef} tabIndex={-1}>
        {!health.loading && health.data?.status !== "ok" && <div className="notice error connection-notice"><p role="alert">The API is unavailable. Check the backend and try again.</p><button className="secondary" onClick={health.retry}>Retry connection</button></div>}
        {(page === 'overview' || page === 'insights' || page === 'games' || page === 'assistant') && <FilterBar filters={filters} setFilters={setFilters} options={options} validRange={validRange}/>}
        {!validRange && page !== 'predict' ? <div id="year-range-error" className="notice error" role="alert">Starting year must not be later than ending year.</div> : <>
          {page === 'overview' && <Overview query={q} go={go}/>}
          {page === 'insights' && <Insights query={q}/>}
          {page === 'games' && <GameLibrary query={q}/>}
          {page === 'predict' && <Prediction/>}
          {page === 'assistant' && <Assistant filters={filters}/>}
        </>}
      </div>
      <footer>GameScope · University data science project · Sales shown in millions of copies unless noted.</footer>
    </main>
  </div>
}

function FilterBar({ filters, setFilters, options, validRange }) {
  const o = options.data || {}
  const [showPublisher, setShowPublisher] = useState(false)
  const [customYear, setCustomYear] = useState(false)
  const start = filters.year_from || '', end = filters.year_to || ''
  const range = customYear || Boolean((start || end) && String(start) !== String(end))
  const year = range ? 'custom' : String(start || end || '')
  const first = Number(o.year_min) || 1980
  const last = Number(o.year_max) || 2016
  const years = Array.from({length: Math.max(0, Math.min(200, last-first+1))}, (_,i)=>first+i)
  const update = (key, value) => setFilters(f=>({...f,[key]:value}))
  const chooseYear = value => {
    setCustomYear(value === 'custom')
    if(value !== 'custom') setFilters(f=>({...f,year_from:value,year_to:value}))
  }
  const reset = () => { setFilters({...emptyFilters}); setCustomYear(false); setShowPublisher(false) }
  return <section className="filters compact-filters" aria-label="Market filters">
    <div className="compact-filter-row">
      <label className="filter-control"><Gamepad2 size={22}/><strong>Platform:</strong><select aria-label="Platform" disabled={options.loading || Boolean(options.error)} value={filters.platform} onChange={e=>update('platform',e.target.value)}><option value="">All</option>{(o.platforms||[]).map(v=><option key={v}>{v}</option>)}</select></label>
      <label className="filter-control"><Tag size={22}/><strong>Genre:</strong><select aria-label="Genre" disabled={options.loading || Boolean(options.error)} value={filters.genre} onChange={e=>update('genre',e.target.value)}><option value="">All</option>{(o.genres||[]).map(v=><option key={v}>{v}</option>)}</select></label>
      <label className="filter-control year-control"><CalendarDays size={22}/><strong>Year:</strong><select aria-label="Year" value={year} onChange={e=>chooseYear(e.target.value)}><option value="">All</option>{years.map(v=><option key={v} value={v}>{v}</option>)}<option value="custom">Custom range</option></select></label>
      <button type="button" className="primary reset-filters" onClick={reset}><RotateCcw size={19}/>Reset Filters</button>
    </div>
    <button type="button" className="more-filters text-button" aria-expanded={showPublisher} onClick={()=>setShowPublisher(v=>!v)}><SlidersHorizontal size={14}/>{showPublisher ? 'Hide publisher filter' : 'Publisher filter'}{filters.publisher ? ` · ${filters.publisher}` : ''}</button>
    {showPublisher && <label className="filter-control publisher-control"><strong>Publisher:</strong><select aria-label="Publisher" disabled={options.loading || Boolean(options.error)} value={filters.publisher} onChange={e=>update('publisher',e.target.value)}><option value="">All</option>{(o.publishers||[]).map(v=><option key={v}>{v}</option>)}</select></label>}
    {range && <div className="custom-year-range"><label>From year<input aria-label="From year" type="number" placeholder="Any" min={first} max={last} value={filters.year_from} aria-invalid={!validRange} aria-describedby={!validRange ? "year-range-error" : undefined} onChange={e=>update('year_from',e.target.value)}/></label><label>To year<input aria-label="To year" type="number" placeholder="Any" min={first} max={last} value={filters.year_to} aria-invalid={!validRange} aria-describedby={!validRange ? "year-range-error" : undefined} onChange={e=>update('year_to',e.target.value)}/></label></div>}
    {options.loading && <small className="muted" role="status">Loading filter options…</small>}
    {options.error && <div className="notice error"><p role="alert">Filter options unavailable: {options.error}</p><button className="secondary" onClick={options.retry}>Retry filter options</button></div>}
  </section>
}

function Heading({title, description, action}) {
  const isOverview = title.toLowerCase() === 'market overview'
  const pageLabel = nav.find(n=>n[1].toLowerCase()===title.toLowerCase())?.[1] || title
  const splitAt = pageLabel.lastIndexOf(' ')
  const accentTitle = ['Game Library','Sales Prediction','EDA Insights','Ask GameScope'].includes(pageLabel)
  return <div className={`heading ${isOverview ? 'overview-hero' : accentTitle ? 'workspace-heading' : ''}`}>
    {isOverview && <div className="hero-art" aria-hidden="true"/>}
    <div className="heading-copy"><span className="page-kicker">{String(nav.findIndex(n=>n[1].toLowerCase()===title.toLowerCase())+1).padStart(2,'0')} / MARKET INTELLIGENCE</span><h1 tabIndex={-1}>{isOverview ? <>Market <span className="heading-accent">Overview.</span></> : accentTitle ? <>{pageLabel.slice(0,splitAt)} <span className="heading-accent">{pageLabel.slice(splitAt+1)}.</span></> : title}</h1><p>{description}</p>{isOverview && action}</div>{!isOverview && action}
  </div>
}
function Panel({title, note, children, className='', Icon, compactHeader=false}) {
  return <section className={`panel ${className}`}><div className="panel-heading"><h2>{Icon && <Icon size={20} aria-hidden="true"/>}<span>{title}</span>{compactHeader && note && <small className="chart-note">{note}</small>}</h2>{!compactHeader && note && <p>{note}</p>}</div>{children}</section>
}
function Metric({name,value,caption,Icon,tone}) {
  return <div className={`metric metric-${tone}`}><div className="metric-art" aria-hidden="true"/><div className="metric-icon"><Icon size={30} aria-hidden="true"/></div><div className="metric-copy"><div className="metric-label">{name}</div><strong>{value}</strong><small>{caption}</small></div></div>
}
function ChartEmpty(){return <div className="empty-chart" role="status">No matching records</div>}
function SalesBars({ data, color='var(--chart-blue)' }) {
  return !data?.length ? <ChartEmpty/> : <div className="chart chart-bars"><ResponsiveContainer><BarChart layout="vertical" data={data} margin={{left:8,right:15,top:4,bottom:8}}><CartesianGrid horizontal={false} stroke="var(--line)" strokeDasharray="3 5"/><XAxis type="number" tick={axis} tickFormatter={v=>`${number(v)}M`}/><YAxis type="category" dataKey="name" width={86} tick={axis} interval={0}/><Tooltip contentStyle={tooltip} formatter={v=>[millions(v),'Global sales']}/><Bar isAnimationActive={false} dataKey="sales" fill={color} radius={[0,5,5,0]} maxBarSize={17}/></BarChart></ResponsiveContainer></div>
}
function YearChart({data,keyName,color,unit,showDots=false}) {
  return !data?.length ? <ChartEmpty/> : <div className="chart"><ResponsiveContainer><AreaChart data={data} margin={{top:8,right:13,bottom:4,left:0}}><CartesianGrid stroke="var(--line)" strokeDasharray="3 5" vertical={false}/><XAxis dataKey="year" tick={axis} minTickGap={22}/><YAxis tick={axis} width={57} tickFormatter={v=>`${number(v)}${unit}`}/><Tooltip contentStyle={tooltip} formatter={v=>[`${number(v)}${unit}`,keyName==='sales'?'Observed sales':'Release records']}/><defs><linearGradient id={keyName} x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor={color} stopOpacity={0.25}/><stop offset="100%" stopColor={color} stopOpacity={0.01}/></linearGradient></defs><Area fill={`url(#${keyName})`} isAnimationActive={false} dataKey={keyName} stroke={color} strokeWidth={2.5} dot={showDots ? {r:2,strokeWidth:1.5,fill:"white"} : false} activeDot={{r:4}}/></AreaChart></ResponsiveContainer></div>
}
function RegionalChart({data}) {
  const sum = data.reduce((n,x)=>n+x.sales,0)
  return !sum ? <ChartEmpty/> : <div className="donut-layout"><div className="donut"><div className="donut-center"><strong>{millions(sum)}</strong><span>Regional sales</span></div><ResponsiveContainer><PieChart><Pie isAnimationActive={false} data={data} dataKey="sales" nameKey="name" innerRadius="53%" outerRadius="94%" startAngle={90} endAngle={-270} paddingAngle={0} stroke="white" strokeWidth={1}>{data.map((g,i)=><Cell key={g.name} fill={colors[i]}/>)}</Pie><Tooltip contentStyle={tooltip} formatter={v=>millions(v)}/></PieChart></ResponsiveContainer></div><div className="region-list">{data.map((g,i)=><div key={g.name}><span className="legend-dot" style={{background:colors[i]}}/><span>{g.name}</span><strong>{(g.sales/sum*100).toFixed(1)}%</strong><small>{millions(g.sales)}</small></div>)}</div></div>
}
function RegionalGenres({ data }) {
  return !data?.length ? <ChartEmpty/> : <div className="chart chart-regional"><ResponsiveContainer><BarChart data={data} margin={{bottom:20,left:0,right:10}}><CartesianGrid stroke="var(--line)" vertical={false}/><XAxis dataKey="name" tick={axis} angle={-30} textAnchor="end" height={64} interval={0}/><YAxis tick={axis} width={60} tickFormatter={v=>`${number(v)}M`}/><Tooltip contentStyle={tooltip} formatter={v=>millions(v)}/><Legend wrapperStyle={{fontSize:12}}/>{['NA_Sales','EU_Sales','JP_Sales','Other_Sales'].map((k,i)=><Bar isAnimationActive={false} key={k} dataKey={k} name={['North America','Europe','Japan','Other'][i]} stackId="region" fill={colors[i]}/>)}</BarChart></ResponsiveContainer></div>
}
function TopGenreChart({ data }) {
  const top = (data || []).slice(0,5)
  const palette = [...colors, 'var(--chart-sky)']
  return !top.length ? <ChartEmpty/> : <div className="chart genre-columns"><ResponsiveContainer><BarChart data={top} margin={{top:23,right:8,bottom:3,left:0}}><CartesianGrid vertical={false} stroke="var(--line)"/><XAxis dataKey="name" tick={axis} interval={0} tickFormatter={v=>v==='Role-Playing'?'RPG':v}/><YAxis width={54} tick={axis} tickFormatter={v=>`${number(v)}M`}/><Tooltip contentStyle={tooltip} formatter={v=>[millions(v),'Global sales']}/><Bar dataKey="sales" radius={[4,4,0,0]} isAnimationActive={false} maxBarSize={75}>{top.map((g,i)=><Cell key={g.name} fill={palette[i]}/>) }<LabelList dataKey="sales" position="top" formatter={v=>millions(v)} fill="var(--text)" fontSize={11}/></Bar></BarChart></ResponsiveContainer></div>
}

function KeyInsights({data}) {
  const regions = [...(data.regions || [])].sort((a,b)=>b.sales-a.sales)
  const regionalTotal = regions.reduce((n,r)=>n+r.sales,0)
  const peak = [...(data.yearly || [])].sort((a,b)=>b.sales-a.sales)[0]
  return <ul className="key-insights">
    <li><Check/><span><strong>{number(data.kpis.releases)}</strong> game records across <strong>{number(data.kpis.platforms)}</strong> platforms and <strong>{number(data.kpis.genres)}</strong> genres.</span></li>
    <li><Check/><span>Cumulative global sales of <strong>{millions(data.kpis.global_sales)}</strong> copies.</span></li>
    {regionalTotal>0 && <li><Check/><span><strong>{regions[0].name}</strong> leads with <strong>{(regions[0].sales/regionalTotal*100).toFixed(1)}%</strong> of reported regional sales.</span></li>}
    {peak && <li><Check/><span>The <strong>{peak.year}</strong> release cohort recorded the highest sales: <strong>{millions(peak.sales)}</strong>.</span></li>}
  </ul>
}

function Overview({query,go}) {
  const state = useRequest(`/api/overview?${query}`)
  return <><Heading title="Market overview" description="Explore game releases, sales trends and regional market share." action={<button className="hero-link" onClick={()=>go('games')}>Browse releases <ChevronRight size={15}/></button>}/><RequestState state={state}>{data => <>
    <div className="metrics overview-metrics">
      <Metric name="Release records" value={number(data.kpis.releases)} caption={`${number(data.kpis.unique_titles)} distinct titles`} Icon={Gamepad2} tone="blue"/>
      <Metric name="Global sales" value={millions(data.kpis.global_sales)} caption="Worldwide sales" Icon={Database} tone="teal"/>
      <Metric name="Platforms" value={number(data.kpis.platforms)} caption="Distinct platforms" Icon={Monitor} tone="amber"/>
      <Metric name="Genres" value={number(data.kpis.genres)} caption={`Median sales: ${millions(data.kpis.median_sales)}`} Icon={Layers} tone="purple"/>
    </div>
    <div className="overview-grid">
      <Panel title="Global Sales Over Time" note="By release year" Icon={TrendingUp} compactHeader><YearChart data={data.yearly} keyName="sales" color={colors[0]} unit="M" showDots/></Panel>
      <Panel title="Regional Breakdown" Icon={Globe2} compactHeader><RegionalChart data={data.regions}/></Panel>
      <Panel title="Sales by Genre" note="Top 5 by global sales" Icon={BarChart3} compactHeader><TopGenreChart data={data.genres}/>{data.genres.length>5 && <details className="all-genres"><summary>View all genres</summary><SalesBars data={data.genres}/></details>}</Panel>
      <Panel title="Key Insights" Icon={Lightbulb} compactHeader><KeyInsights data={data}/></Panel>
    </div>
    <div className="grid-two"><Panel title="Top platforms" note="Global sales · top 12"><SalesBars data={data.platforms} color="var(--chart-sky)"/></Panel><Panel title="Release volume" note="Records with release years from 1980 to 2016"><YearChart data={data.yearly} keyName="releases" color="var(--chart-sky)" unit=""/></Panel><Panel title="Leading publishers" note="Unknown publisher labels excluded"><SalesBars data={data.publishers} color={colors[0]}/></Panel></div>
    <Panel title="Market insights" note="Computed from the active filters"><div className="insight-grid">{data.genres[0]&&<div><span>Leading genre by volume</span><strong>{data.genres[0].name}</strong><p>{millions(data.genres[0].sales)} across {number(data.genres[0].releases)} records; median {millions(data.genres[0].median)} per release.</p></div>}{data.platforms[0]&&<div><span>Leading platform by volume</span><strong>{data.platforms[0].name}</strong><p>{millions(data.platforms[0].sales)} observed sales. Compare its release count and median to avoid equating catalogue size with typical success.</p></div>}{data.regions.some(r=>r.sales>0)&&<div><span>Largest observed region</span><strong>{[...data.regions].sort((a,b)=>b.sales-a.sales)[0].name}</strong><p>Compare regional preferences by genre before making market decisions. These figures describe the historical sample.</p></div>}</div>{!data.kpis.releases&&<ChartEmpty/>}</Panel>
    <Panel title="Regional preferences by genre" note="Observed sales by region and genre, in millions"><RegionalGenres data={data.regional_genres}/></Panel>
    <RegionalTable rows={data.top_games} />
    <RegionalTable rows={data.publishers} publishers />
    <div className="notice subtle"><strong>Interpretation</strong><p>{data.kpis.unknown_years ? `${number(data.kpis.unknown_years)} records have missing or invalid release years and are excluded from year-based charts. ` : ''}Totals favor categories with more releases; use the median and release count for context. This snapshot is not a current-market forecast.</p></div>
  </>}</RequestState></>
}

function Breakdown({rows, field='count', unit='', label='Releases'}) {
  const max = Math.max(...rows.map(r=>r[field] || 0), .00001)
  return <div className="breakdown" aria-label={label}>
    {rows.map(r=><div key={r.name}>
      <span>{r.name}</span>
      <div className="track"><div style={{width:100*(r[field] || 0)/max+'%'}}/></div>
      <strong>{r[field]==null ? '—' : number(r[field])+unit}{field==='median' && <small> · {number(r.count)} rated</small>}</strong>
    </div>)}
  </div>
}

function Diagnostics() {
  const state = useRequest('/api/diagnostics')
  return <><div className="section-intro"><h2>Model diagnostics</h2>
    <p>Fixed test set · 2014–2015 releases. Market filters above only affect the exploratory charts.</p></div>
    <RequestState state={state}>{d=>{
      const limit = Math.max(1,...d.points.map(p=>Math.max(p.actual,p.estimate)))
      return <div className="grid-two">
        <Panel title="Actual vs. predicted sales" Icon={TrendingUp} note="Actual sales on the horizontal axis and estimates on the vertical axis, in millions. Points below the diagonal are underestimates.">
          <div className="chart"><ResponsiveContainer><ScatterChart margin={{top:8,right:20}}>
            <CartesianGrid stroke="var(--line)"/>
            <XAxis type="number" dataKey="actual" name="Actual" unit="M" domain={[0,limit]} tick={axis}/>
            <YAxis type="number" dataKey="estimate" name="Estimated" unit="M" domain={[0,limit]} width={50} tick={axis}/>
            <ReferenceLine segment={[{x:0,y:0},{x:limit,y:limit}]} stroke="var(--muted)" strokeDasharray="5 4"/>
            <Tooltip contentStyle={tooltip} formatter={v=>Number(v).toFixed(3)}/>
            <Scatter data={d.points} fill="var(--chart-sky)" fillOpacity={.5} isAnimationActive={false}/>
          </ScatterChart></ResponsiveContainer></div>
        </Panel>
        <Panel title="Prediction errors" Icon={Activity} note="Actual minus predicted sales in millions. Negative values mean the model overestimated sales. Counts show releases per range.">
          <Breakdown rows={d.errors}/>
        </Panel>
        <Panel title="Which inputs did the forest use?" Icon={Layers} note="Share of total impurity reduction, grouped across one-hot columns. High-cardinality inputs can rank higher. Importance does not establish causation.">
          {d.importance.length ? <Breakdown rows={d.importance} field="value" unit="%" label="Importance"/> : <p>Grouped importance unavailable for this encoder.</p>}
        </Panel>
        <Panel title="Average absolute error" Icon={BarChart3} note={`Lower is better across ${number(d.count)} test releases. The baseline predicts the training median for every release.`}>
          <Breakdown rows={[{name:'Median',value:d.baseline},{name:'Forest',value:d.mae}]} field="value" unit="M" label="MAE"/>
          <p className="explain">The forest missed actual sales by about {number(Math.round(d.mae*1e6))} copies per release on average. A single game's error can be much larger.</p>
        </Panel>
      </div>
    }}</RequestState></>
}

function Insights({query}) {
  const state = useRequest(`/api/insights?${query}`)
  return <><Heading title="EDA insights" description="Explore the spread of sales, review coverage and model performance."/>
    <RequestState state={state}>{d=>!d.count ? <ChartEmpty/> : <>
      <div className="grid-two">
        <Panel title="Sales distribution" Icon={BarChart3} note={`Release counts by global sales in millions · ${number(d.count)} records. Each range excludes its upper bound.`}>
          <Breakdown rows={d.distribution}/>
        </Panel>
        <Panel title="How typical is the average?" Icon={Activity} note="Global sales per release, in millions of copies">
          <Breakdown rows={[{name:'Median',value:d.median},{name:'Mean',value:d.mean}]} field="value" unit="M" label="Global sales"/>
          <p className="explain">{d.mean>d.median ? 'Higher-selling releases pull the mean above the median. Use the median to describe a typical release.' : 'The median splits the ordered releases in half. The mean includes the full size of every sale.'}</p>
          <p className="explain"><strong>{number(d.outliers)} high outliers</strong> above {d.fence.toFixed(3)}M. This threshold is the upper quartile plus 1.5 times the interquartile range. These releases remain in the totals.</p>
        </Panel>
        {d.scores.map(s=><Panel key={s.label} Icon={BarChart3} title={s.label+' · review scores and sales'} note={`${number(s.rated)} of ${number(d.count)} releases rated. Median sales by score band, with the upper endpoint included only in the last band.`}>
          {s.rated ? <Breakdown rows={s.bands} field="median" unit="M" label="Median global sales"/> : <p>No scores available for this selection.</p>}
          <p className="explain">{s.correlation==null ? 'Correlation needs at least three rated releases with variation in both measures.' : `Pearson r = ${s.correlation}. This measures linear association with sales among rated releases. Missing reviews can bias the result, and correlation cannot establish cause.`}</p>
        </Panel>)}
      </div>
    </>}</RequestState>
    <Diagnostics/>
    <Panel title="Data and methodology" Icon={Database} note="One record represents a title on a platform. Sales reflect the 2016 snapshot, so newer games had less time to accumulate sales.">
      <p className="explain">Unavailable scores stay missing. The model uses platform, genre, publisher and release year. It excludes reviews and regional sales because those can reveal information unavailable before launch. The forest trained on log-transformed sales through 2013. Estimates are converted back to copies.</p>
      <div className="method-links"><a href="https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings">Dataset</a>
        <a href="https://github.com/Abdullah7133/Gamescope/blob/main/docs/data_cleaning.md">Cleaning report</a>
        <a href="https://github.com/Abdullah7133/Gamescope/blob/main/notebooks/03_exploratory_analysis.ipynb">EDA notebook</a>
        <a href="https://github.com/Abdullah7133/Gamescope/blob/main/notebooks/04_machine_learning.ipynb">Model notebook</a></div>
    </Panel></>
}

const tableCols = [['Name','Game'],['Platform','Platform'],['Genre','Genre'],['Publisher','Publisher'],['Year_of_Release','Year'],['Critic_Score','Critic / 100'],['User_Score','User / 10'],['Global_Sales','Global'],['NA_Sales','NA'],['EU_Sales','EU'],['JP_Sales','JP'],['Other_Sales','Other']]
function GameLibrary({query}) {
  const [search,setSearch] = useState(''),[searchValue,setSearchValue] = useState('')
  const [page,setPage] = useState(1),[sort,setSort] = useState('Global_Sales'),[order,setOrder] = useState('desc')
  const [size,setSize] = useState(20)
  const [selected,setSelected] = useState([])
  useEffect(()=>{setPage(1);setSelected([])},[query])
  const state = useRequest(`/api/games?${query}&${queryString({search,sort,order,page,page_size:size})}`)
  const sortBy=key=>{setPage(1);setSort(key);setOrder(sort===key&&order==='asc'?'desc':'asc')}
  const rowKey = g=>JSON.stringify(g)
  const toggle = g => setSelected(old=>old.some(x=>rowKey(x)===rowKey(g))?old.filter(x=>rowKey(x)!==rowKey(g)):old.length<2?[...old,g]:[old[1],g])
  return <><Heading title="Game library" description="Search, sort and compare individual historical release records."/>
  <Panel title="Game releases" Icon={Gamepad2} className="library-panel"><div className="table-toolbar"><form className="search-form" onSubmit={e=>{e.preventDefault();setPage(1);setSearch(searchValue)}}><Search size={18}/><input id="game-search" aria-label="Search games or publishers" placeholder="Search games or publishers" value={searchValue} onChange={e=>setSearchValue(e.target.value)}/><button className="primary" type="submit">Search</button>{search&&<button className="icon-btn" type="button" aria-label="Clear search" onClick={()=>{setSearch('');setSearchValue('');setPage(1)}}><X size={17}/></button>}</form><label className="rows">Rows per page<select value={size} onChange={e=>{setSize(Number(e.target.value));setPage(1)}}>{[10,20,50,100].map(n=><option key={n}>{n}</option>)}</select></label><div className="compare-toolbar"><span className="compare-selection" role="status"><GitCompareArrows size={16}/> {selected.length}/2 selected</span>{selected.length>0&&<button type="button" className="text-button" onClick={()=>setSelected([])}>Clear selection</button>}</div></div>
    <RequestState state={state}>{data=><><div className="table-wrap" role="region" aria-label="Scrollable game releases table" tabIndex={0}><table className="games-table"><thead><tr><th className="compare-column">Compare</th>{tableCols.map(([key,label])=><th key={key} aria-sort={sort===key?(order==='desc'?'descending':'ascending'):'none'}><button onClick={()=>sortBy(key)} className="sort-button">{label}{sort===key&&(order==='desc'?<ArrowDown size={13}/>:<ArrowUp size={13}/>)}</button></th>)}</tr></thead><tbody>{data.items.map((g,i)=><tr key={`${rowKey(g)}-${i}`} className={selected.some(x=>rowKey(x)===rowKey(g))?'selected-row':undefined}><td><input type="checkbox" aria-label={`Compare ${g.Name || 'Unnamed game'} ${g.Platform}`} checked={selected.some(x=>rowKey(x)===rowKey(g))} onChange={()=>toggle(g)}/></td>{tableCols.map(([key])=><td key={key} className={key.includes('Sales')?'num':''}>{key.includes('Sales')?millions(g[key]):g[key]??'—'}</td>)}</tr>)}</tbody></table>{!data.items.length&&<div className="empty-chart" role="status">No matching releases. Try other filters.</div>}</div><div className="pagination"><span>{data.total ? `${(data.page-1)*data.page_size+1}–${Math.min(data.page*data.page_size,data.total)} of ${number(data.total)}` : '0 records'}</span><div><button aria-label="Previous page" className="secondary" disabled={page<=1} onClick={()=>setPage(p=>p-1)}><ChevronLeft size={16}/></button><span>Page {page} of {Math.max(1,Math.ceil(data.total/size))}</span><button aria-label="Next page" className="secondary" disabled={page*size>=data.total} onClick={()=>setPage(p=>p+1)}><ChevronRight size={16}/></button></div></div></>}</RequestState>
  </Panel>
  {selected.length>0&&<Panel title="Release comparison" Icon={GitCompareArrows} className="comparison-panel" note="Compare reported global and regional sales"><div className="compare-grid">{selected.map(g=><div className="compare-card" key={rowKey(g)}><div className="comparison-title"><h3>{g.Name??'Unnamed game'}</h3><button className="icon-btn" aria-label={"Remove " + (g.Name ?? "Unnamed game") + " (" + g.Platform + ") from comparison"} onClick={()=>toggle(g)}><X size={16}/></button></div><p>{g.Platform} · {g.Genre} · {g.Year_of_Release??'Unknown year'}</p><strong className="compare-value">{millions(g.Global_Sales)}</strong>{[['NA_Sales','North America'],['EU_Sales','Europe'],['JP_Sales','Japan'],['Other_Sales','Other']].map(([k,l])=><div key={k} className="compare-region"><span>{l}</span><strong>{millions(g[k])}</strong></div>)}</div>)}</div></Panel>}
  </>
}

function RegionalTable({rows, publishers=false}) {
  const fields = ['Global_Sales','NA_Sales','EU_Sales','JP_Sales','Other_Sales']
  return <Panel title={publishers ? 'Publisher sales by region' : 'Top-selling release records'}
    note="Million copies · regional figures may differ from global totals due to rounding">
    <div className="table-wrap" role="region" aria-label={publishers ? "Scrollable publisher sales table" : "Scrollable top releases table"} tabIndex={0}><table>
      <thead><tr>{publishers ? <th>Publisher</th> : <><th>Game</th><th>Platform</th><th>Publisher</th></>}
        {['Global','North America','Europe','Japan','Other'].map(label=><th key={label} className="num">{label}</th>)}
      </tr></thead>
      <tbody>{rows.map((row,i)=><tr key={i}>
        {publishers ? <td>{row.name}</td> : <><td>{row.Name}</td><td>{row.Platform}</td><td>{row.Publisher}</td></>}
        {fields.map(key=><td key={key} className="num">{millions(publishers && key==='Global_Sales' ? row.sales : row[key])}</td>)}
      </tr>)}</tbody>
    </table>{!rows.length && <ChartEmpty/>}</div>
  </Panel>
}

function Prediction() {
  const state = useRequest('/api/prediction/options')
  const [form,setForm] = useState({platform:'',genre:'',publisher:'',year:'2015'})
  const [result,setResult] = useState(null),[pending,setPending] = useState(false),[error,setError] = useState('')
  const submit=async e=>{e.preventDefault();if(pending)return;setPending(true);setResult(null);setError('');try{setResult(await api('/api/predict',{body:{...form,year:Number(form.year)}}))}catch(e){setError(e.message)}finally{setPending(false)}}
  const field=(key,label,list)=> <label>{label}<input aria-label={label} disabled={pending} required maxLength={key==='publisher'?200:120} list={`${key}-options`} placeholder={`Choose or enter ${label.toLowerCase()}`} value={form[key]} onChange={e=>setForm(f=>({...f,[key]:e.target.value}))}/><datalist id={`${key}-options`}>{list.map(x=><option key={x} value={x}/>)}</datalist></label>
  return <><Heading title="Sales prediction" description="Estimate global units using your trained historical Random Forest model."/>
    <RequestState state={state}>{o=><div className="prediction-layout">
      <Panel title="Game attributes" Icon={Gamepad2} className="prediction-input-panel" note="Select a known category or enter an unseen value.">
        <form onChange={()=>{setResult(null);setError('')}} className="prediction-form" onSubmit={submit}>
          {field('platform','Platform',o.platforms)}
          {field('genre','Genre',o.genres)}
          {field('publisher','Publisher',o.publishers)}
          <label>Release year<input type="number" min="1980" max="2100" disabled={pending} required value={form.year} onChange={e=>setForm(f=>({...f,year:e.target.value}))}/></label>
          <div className="prediction-actions"><button className="primary wide" disabled={pending}>{pending?'Estimating…':error?'Retry estimate':'Estimate sales'} <TrendingUp size={18}/></button><button type="button" className="secondary" disabled={pending} onClick={()=>{setForm({platform:'',genre:'',publisher:'',year:'2015'});setResult(null);setError('')}}><RotateCcw size={15}/>Reset prediction</button></div>
        </form>{error&&<div className="notice error" role="alert">{error}</div>}
      </Panel>
      <Panel title="Model estimate" Icon={TrendingUp} className="prediction-output-panel" note="The API uses the exact locally exported model and preprocessor.">
        {result?<div className="prediction-result" aria-live="polite"><div className="estimate-hero"><span className="estimate-label">Estimated global copies</span><strong>{result.estimated_sales_millions.toFixed(3)}<small> M</small></strong><p>Approximately {number(result.estimated_copies)} copies</p></div><div className="notice subtle">{result.limitation}</div>{result.warnings.map(w=><p className="warning" key={w}>{w}</p>)}</div>:<div className="estimate-empty" role="status"><div className="estimate-empty-icon"><TrendingUp size={38}/></div><h3>{pending?'Calculating estimate…':error?'Estimate unavailable':'Ready for prediction'}</h3><p>{pending?'Please wait for the model response.':error?'Retry the estimate using the form.':'Enter game attributes to see an estimate.'}</p></div>}
      </Panel>
    </div>}</RequestState>
    <Panel title="Held-out model performance" Icon={BarChart3} className="performance-panel" note="2014–2015 test releases · Source: notebook 04.">
      <div className="performance-metrics">
        <div><span>Mean absolute error</span><strong>0.4492 M</strong></div>
        <div><span>Median baseline MAE</span><strong>0.4630 M</strong></div>
        <div><span>RMSE</span><strong>1.0635 M</strong></div>
        <div><span>R²</span><strong>0.1696</strong></div>
      </div>
      <div className="notice subtle model-limitation"><strong>Important limitation</strong><p>The model was trained through 2013 and tested on 2014–2015 releases. The available features do not capture marketing, franchise strength, budget or modern market shifts. The result is an approximate historical-data-based estimate, not a guaranteed forecast.</p></div>
    </Panel>
  </>
}

function Assistant({filters}) {
  const [messages,setMessages] = useState([]),[question,setQuestion] = useState(''),[pending,setPending] = useState(false),[error,setError] = useState('')
  const examples = ['What factors influence game sales?', 'Explain how the Random Forest predicts sales.', 'Show historical sales trends for Action games.', 'Why are sales grouped by release year?']
  const [failedRequest,setFailedRequest] = useState(null)
  const questionInput = useRef(null), conversationRef = useRef(null)
  useEffect(() => {
    const conversation = conversationRef.current
    if (conversation) conversation.scrollTop = conversation.scrollHeight
  }, [messages, pending, error])
  const send = async body => {
    setPending(true); setError(''); setFailedRequest(null)
    try {
      const response = await api('/api/assistant',{body})
      setMessages(m=>[...m,{role:'assistant',response}])
    } catch(e) {
      setError(e.message)
      setFailedRequest(body)
    } finally { setPending(false) }
  }
  const submit = q => {
    if(pending || q.trim().length<4) return
    const bodyFilters=Object.fromEntries(Object.entries(filters).filter(([,v])=>v!=='').map(([k,v])=>[k,k.startsWith('year_')?Number(v):v]))
    setQuestion('')
    setMessages(m=>[...m,{role:'user',text:q}])
    questionInput.current?.focus()
    send({question:q,filters:bodyFilters})
  }
  return <>
    <Heading title="Ask GameScope" description="Ask about the games market, historical sales and the project's model. Answers are grounded in source notes or live analytics."/>
    <Panel title="GameScope assistant" Icon={MessageCircle} className="chat-panel">
      <div className="chat-title">
        <div className="chat-identity">
          <div className="chat-avatar"><Bot size={24} aria-hidden="true"/></div>
          <div><strong>Research and analytics assistant</strong><small>General questions and excerpts may go to Google Gemini or xAI Grok. Avoid private information.</small></div>
        </div>
        <button type="button" className="secondary chat-reset" disabled={pending} onClick={()=>{setMessages([]);setQuestion('');setError('');setFailedRequest(null);questionInput.current?.focus()}}><RotateCcw size={17} aria-hidden="true"/>New conversation</button>
      </div>
      <div ref={conversationRef} className="messages" role="log" aria-label="Conversation" aria-live="polite">
        {!messages.length && <div className="chat-start">
          <div className="chat-welcome-icon"><Sparkles size={30} aria-hidden="true"/></div>
          <h2>What would you like to explore?</h2>
          <p>Choose a question or ask your own.</p>
          <div className="prompt-grid">
            {examples.map((x,i)=>{
              const PromptIcon=[BarChart3,TrendingUp,Activity,CalendarDays][i]
              return <button type="button" key={x} onClick={()=>submit(x)} className="prompt-button" disabled={pending}><span className="prompt-icon"><PromptIcon size={22} aria-hidden="true"/></span><span>{x}</span><ChevronRight size={16} aria-hidden="true"/></button>
            })}
          </div>
        </div>}
        {messages.map((m,i)=>m.role==='user'
          ? <div key={i} className="message user-message"><span className="message-author">You</span><div>{m.text}</div></div>
          : <AssistantReply key={i} response={m.response}/>)}
        {pending && <div className="message assistant-message chat-loading" role="status"><span className="spinner"/>Retrieving evidence…</div>}
        {error && <div className="notice error"><p role="alert">{error}</p>{failedRequest && <button className="secondary" disabled={pending} onClick={()=>{questionInput.current?.focus();send(failedRequest)}}>Retry question</button>}</div>}
      </div>
      <div className="chat-composer">
        <form className="chat-input" onSubmit={e=>{e.preventDefault();submit(question)}}>
          <input ref={questionInput} aria-label="Ask GameScope" placeholder="Ask a question about the market…" maxLength={800} value={question} onChange={e=>setQuestion(e.target.value)}/>
          <button className="primary" type="submit" aria-label="Send question" disabled={pending||question.trim().length<4}><Send size={17} aria-hidden="true"/><span>Send</span></button>
        </form>
        <small className="muted chat-note">Market filters apply to calculations. AI responses may be imperfect; inspect cited evidence.</small>
      </div>
    </Panel>
  </>
}
function AssistantReply({response}) {
  const mode = {rag:'Generated with retrieved evidence',analytics:'Calculated from the dataset',evidence_only:'Evidence-only fallback',no_evidence:'Insufficient evidence',out_of_scope:'Out of scope'}[response.mode]||response.mode
  return <div className="message assistant-message"><div className="reply-header"><div className="reply-author"><Bot size={19} aria-hidden="true"/><strong>GameScope</strong></div><div className={`reply-label reply-mode-${response.mode}`}>{mode}{response.provider ? ' · ' + response.provider : ''}</div></div><p className="answer-text">{response.answer}</p>{response.analytics&&<div className="analytics-answer"><small>Scope: {Object.entries(response.analytics.scope).map(([k,v])=>`${k.replaceAll('_',' ')}: ${v}`).join(' · ')||'All available records'}</small>{['top_genres','top_platforms','top_publishers'].map(k=>response.analytics[k]?.length>0&&<div key={k}><strong>{k.replaceAll('_',' ')}</strong>{response.analytics[k].map(x=><div className="compare-region" key={x.name}><span>{x.name}</span><b>{millions(x.sales)}</b></div>)}</div>)}{response.analytics.top_games?.length>0&&<div><strong>Top release records</strong>{response.analytics.top_games.map((g,i)=><div className="compare-region" key={i}><span>{g.Name} ({g.Platform})</span><b>{millions(g.Global_Sales)}</b></div>)}</div>}<div><strong>Regions</strong>{response.analytics.regions.map(r=><div key={r.name} className="compare-region"><span>{r.name}</span><b>{millions(r.sales)}</b></div>)}</div>{response.analytics.yearly.length>0&&<div><strong>Historical sales by release year</strong><YearChart data={response.analytics.yearly} keyName="sales" color="var(--chart-blue)" unit="M"/></div>}</div>}{response.sources?.length>0&&<div className="sources"><h3>Sources ({response.sources.length})</h3>{response.sources.map(s=><details key={s.id}><summary>[{s.id}] {s.title}</summary><p>{s.snippet}</p><a href={s.url} target="_blank" rel="noreferrer">Open source <ExternalLink size={13}/></a></details>)}</div>}</div>
}
export default App
