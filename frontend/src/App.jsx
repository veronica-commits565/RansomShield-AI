import { useCallback, useEffect, useMemo, useState } from 'react';
import { Activity, AlertTriangle, Bot, Check, ChevronRight, CircleHelp, FileText, FolderOpen, Folder, Gauge, LayoutDashboard, Menu, Play, RefreshCw, Search, Send, Settings, Shield, ShieldCheck, ShieldAlert, Sparkles, Square, Wifi, WifiOff, X, Download, Clock3, BrainCircuit, Files, Zap, ArrowUp, Trash2 } from 'lucide-react';

const API = import.meta.env.VITE_API_URL || 'https://ransomshield-ai.onrender.com';
const nav = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard, group: 'WORKSPACE' },
  { id: 'monitor', label: 'Live monitoring', icon: Activity, group: 'WORKSPACE' },
  { id: 'analysis', label: 'Threat analysis', icon: ShieldAlert, group: 'WORKSPACE' },
  { id: 'assistant', label: 'AI assistant', icon: Bot, group: 'TOOLS' },
  { id: 'reports', label: 'Reports', icon: FileText, group: 'TOOLS' },
  { id: 'settings', label: 'Settings & help', icon: Settings, group: 'TOOLS' },
];
async function request(path, options = {}) {
  const response = await fetch(`${API}${path}`, { headers: { 'Content-Type': 'application/json', ...(options.headers || {}) }, ...options });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
  return data;
}
const prettyTime = (value) => value ? new Date(value).toLocaleString() : '—';
const shortPath = (value = '') => value.split(/[\\/]/).filter(Boolean).slice(-2).join('/');

function App() {
  const [page, setPage] = useState('overview');
  const [mobileNav, setMobileNav] = useState(false);
  const [backend, setBackend] = useState(false);
  const [monitor, setMonitor] = useState({ monitoring: false, folder: '' });
  const [folder, setFolder] = useState('./test_environment');
  const [events, setEvents] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [workflow, setWorkflow] = useState(null);
  const [analysisBusy, setAnalysisBusy] = useState(false);
  const [question, setQuestion] = useState('');
  const [chat, setChat] = useState([{ role: 'assistant', text: 'Hi! I’m your RansomShield guide. Ask me about ransomware, suspicious file activity, detection results, or safe next steps.' }]);
  const [chatBusy, setChatBusy] = useState(false);
  const [toast, setToast] = useState('');
  const [aiStatus, setAiStatus] = useState({ configured: false, provider: 'Checking…' });

  const refresh = useCallback(async () => {
    try {
      const [health, status, log, ai] = await Promise.all([request('/health'), request('/monitoring/status'), request('/monitoring/events?limit=500'), request('/ai/status')]);
      setBackend(health.status === 'healthy'); setMonitor(status); setEvents(log.events || []); setAiStatus(ai);
      if (status.monitoring && status.folder) setFolder(status.folder);
    } catch (e) { setBackend(false); setError(e.message); }
  }, []);
  useEffect(() => { refresh(); const timer = setInterval(refresh, 2200); return () => clearInterval(timer); }, [refresh]);
  useEffect(() => { if (!toast) return; const t = setTimeout(() => setToast(''), 3000); return () => clearTimeout(t); }, [toast]);

  const counts = useMemo(() => events.reduce((a, e) => { a[e.event_type] = (a[e.event_type] || 0) + 1; return a; }, {}), [events]);
  const suspicious = (counts.renamed || 0) >= 5 || ((counts.modified || 0) >= 25 && events.length >= 35);
  const start = async () => {
    if (!folder.trim()) return setError('Enter the folder path you want to monitor.');
    setBusy(true); setError('');
    try { await request('/monitoring/start', { method: 'POST', body: JSON.stringify({ folder: folder.trim() }) }); await refresh(); setToast('Folder monitoring started'); }
    catch (e) { setError(e.message); }
    finally { setBusy(false); }
  };
  const stop = async () => { setBusy(true); try { await request('/monitoring/stop', { method: 'POST' }); await refresh(); setToast('Monitoring stopped'); } catch (e) { setError(e.message); } finally { setBusy(false); } };
  const analyse = async () => { setAnalysisBusy(true); setError(''); try { const result = await request('/agents/analyse', { method: 'POST' }); setWorkflow(result.workflow); if (!result.workflow) setToast('No file events yet — make a few changes in the monitored folder.'); else setToast('Five-agent analysis completed'); } catch (e) { setError(e.message); } finally { setAnalysisBusy(false); } };
  const clearEvents = async () => { if (!window.confirm('Clear the captured event history? This cannot be undone.')) return; try { await request('/monitoring/events', { method: 'DELETE' }); setWorkflow(null); await refresh(); setToast('Event history cleared'); } catch (e) { setError(e.message); } };
  const ask = async (text = question) => {
    if (!text.trim() || chatBusy) return;
    const q = text.trim(); setQuestion(''); setChat(c => [...c, { role: 'user', text: q }]); setChatBusy(true);
    try { const result = await request('/ai/ask', { method: 'POST', body: JSON.stringify({ question: q }) }); setChat(c => [...c, { role: 'assistant', text: result.answer, mode: result.mode, provider_error: result.provider_error, sources: result.sources }]); }
    catch (e) { setChat(c => [...c, { role: 'assistant', text: `I couldn't reach the assistant service: ${e.message}` }]); }
    finally { setChatBusy(false); }
  };
  const download = async () => { try { const r = await fetch(`${API}/reports/download`); if (!r.ok) throw new Error('Could not create report'); const blob = await r.blob(); const url = URL.createObjectURL(blob); const a = document.createElement('a'); a.href = url; a.download = 'ransomshield-security-report.pdf'; document.body.appendChild(a); a.click(); a.remove(); window.setTimeout(() => URL.revokeObjectURL(url), 1500); setToast('Your PDF report is ready'); } catch (e) { setError(e.message); } };

  const current = nav.find(n => n.id === page);
  return <div className="shell">
    {mobileNav && <button className="scrim" onClick={() => setMobileNav(false)} aria-label="Close menu" />}
    <aside className={`sidebar ${mobileNav ? 'sidebar-open' : ''}`}>
      <div className="brand"><div className="brand-mark"><ShieldCheck size={23}/></div><div><b>Ransom<span>Shield</span></b><small>AI SECURITY COMPANION</small></div><button className="mobile-x" onClick={() => setMobileNav(false)}><X size={19}/></button></div>
      <div className={`connection ${backend ? 'online' : 'offline'}`}><span className="pulse-dot"/><div><b>{backend ? 'Backend connected' : 'Backend disconnected'}</b><small>{backend ? 'Your security workspace is ready' : 'Start the backend to continue'}</small></div></div>
      <nav className="nav-list">{['WORKSPACE','TOOLS'].map(group => <div key={group}><p className="nav-label">{group}</p>{nav.filter(n => n.group === group).map(item => { const Icon = item.icon; return <button key={item.id} className={`nav-link ${page === item.id ? 'active' : ''}`} onClick={() => { setPage(item.id); setMobileNav(false); }}><Icon size={18}/><span>{item.label}</span>{page === item.id && <ChevronRight size={15} className="nav-arrow"/>}</button>; })}</div>)}</nav>
      <div className="sidebar-bottom"><div className="help-card"><div className="help-icon"><CircleHelp size={17}/></div><b>Need a hand?</b><p>Use the guided tips to understand alerts and results.</p><button onClick={() => setPage('settings')}>Quick help <ChevronRight size={14}/></button></div><div className="profile"><div className="avatar">RS</div><div><b>Local workspace</b><small>Mini project · Demo mode</small></div><span className="profile-dot"/></div></div>
    </aside>
    <main className="main-area"><header className="topbar"><div className="top-left"><button className="menu-btn" onClick={() => setMobileNav(true)}><Menu size={21}/></button><div><div className="crumb">RANSOMSHIELD AI <span>/</span> {current?.label.toUpperCase()}</div><h1>{current?.label || 'Overview'}</h1></div></div><div className="top-actions"><div className={`system-pill ${backend ? 'ok' : 'bad'}`}><span/>{backend ? 'System online' : 'Waiting for backend'}</div><button className="icon-btn" onClick={refresh} title="Refresh data"><RefreshCw size={17}/></button></div></header>
      <div className="page-wrap">
        {error && <div className="alert alert-error"><AlertTriangle size={17}/><span>{error}</span><button onClick={() => setError('')}><X size={16}/></button></div>}
        {page === 'overview' && <Overview backend={backend} monitor={monitor} events={events} counts={counts} suspicious={suspicious} onGo={setPage} onRefresh={refresh}/>}
        {page === 'monitor' && <Monitoring backend={backend} monitor={monitor} folder={folder} setFolder={setFolder} events={events} counts={counts} busy={busy} onStart={start} onStop={stop} onRefresh={refresh} onClear={clearEvents}/>}
        {page === 'analysis' && <Analysis events={events} workflow={workflow} busy={analysisBusy} onAnalyse={analyse}/>}
        {page === 'assistant' && <Assistant chat={chat} question={question} setQuestion={setQuestion} busy={chatBusy} onAsk={ask} aiStatus={aiStatus}/>}
        {page === 'reports' && <Reports events={events} workflow={workflow} onDownload={download}/>}
        {page === 'settings' && <Help backend={backend} monitor={monitor}/>}
        <footer className="footer"><span>RansomShield AI · Student mini project</span><span>Behaviour indicators are not proof of infection.</span></footer>
      </div>
    </main>
    {toast && <div className="toast"><Check size={17}/>{toast}</div>}
  </div>;
}

function PageIntro({eyebrow, title, text, action}) { return <div className="page-intro"><div><div className="eyebrow">{eyebrow}</div><h2>{title}</h2><p>{text}</p></div>{action}</div>; }
function Stat({icon: Icon, label, value, note, tone='blue'}) { return <div className="stat-card"><div className={`stat-icon ${tone}`}><Icon size={19}/></div><div className="stat-label">{label}</div><div className="stat-value">{value}</div><div className="stat-note">{note}</div></div>; }
function EventTable({events, compact=false}) { return <div className="table-wrap"><table><thead><tr><th>File / location</th><th>Activity</th><th>Time</th><th>Review</th></tr></thead><tbody>{events.length ? events.slice(0, compact ? 6 : 100).map(e => <tr key={e.id}><td><div className="file-cell"><span className="file-icon"><Files size={15}/></span><span title={e.path}>{shortPath(e.path) || e.path}</span></div></td><td><span className="event-type">{e.event_type}</span></td><td className="muted-cell">{prettyTime(e.timestamp)}</td><td><span className={`tag ${e.event_type === 'renamed' ? 'tag-warn' : 'tag-neutral'}`}>{e.event_type === 'renamed' ? 'Review' : 'Logged'}</span></td></tr>) : <tr><td colSpan="4"><div className="empty-state"><FolderOpen size={24}/><b>No file activity yet</b><span>Start monitoring, then create or edit a file in your selected folder.</span></div></td></tr>}</tbody></table></div>; }
function Overview({backend, monitor, events, counts, suspicious, onGo}) { return <><PageIntro eyebrow="YOUR SECURITY AT A GLANCE" title="Good to see you." text="Here’s what’s happening in your monitored folder. Start with one simple action." action={<button className="btn btn-primary" onClick={() => onGo('monitor')}><Activity size={17}/> {monitor.monitoring ? 'View monitoring' : 'Start monitoring'} </button>}/><div className="welcome-banner"><div className="banner-orb orb-one"/><div className="banner-orb orb-two"/><div className="banner-copy"><div className="banner-kicker"><Sparkles size={14}/> SIMPLE, SMART FILE PROTECTION</div><h3>{monitor.monitoring ? 'Your folder is being watched.' : 'Keep an eye on unusual file activity.'}</h3><p>{monitor.monitoring ? `Monitoring ${monitor.folder || 'your selected folder'} for file changes.` : 'Choose a folder to watch. RansomShield records file activity and helps you review unusual patterns.'}</p><button className="banner-link" onClick={() => onGo('monitor')}>{monitor.monitoring ? 'Open live activity' : 'Set up monitoring'} <ChevronRight size={16}/></button></div><div className="banner-art"><div className="shield-halo"><ShieldCheck size={58}/></div><span className="orbit orbit-a"/><span className="orbit orbit-b"/></div></div><div className="stats-grid"><Stat icon={Files} label="File events captured" value={events.length} note="Events in this session" tone="blue"/><Stat icon={Activity} label="Files modified" value={counts.modified || 0} note="Detected changes" tone="violet"/><Stat icon={AlertTriangle} label="Renames to review" value={counts.renamed || 0} note="Worth checking" tone="amber"/><Stat icon={ShieldCheck} label="Monitoring status" value={monitor.monitoring ? 'Active' : 'Off'} note={backend ? 'Backend connected' : 'Backend unavailable'} tone="green"/></div><div className="content-grid"><section className="panel panel-wide"><div className="panel-head"><div><h3>Recent file activity</h3><p>Latest events from your monitored folder</p></div><button className="text-btn" onClick={() => onGo('monitor')}>View all <ChevronRight size={15}/></button></div><EventTable events={events} compact/></section><section className="panel"><div className="panel-head"><div><h3>Security check</h3><p>A simple overview of current activity</p></div><Shield size={19} className="head-icon"/></div><div className={`status-card ${suspicious ? 'status-warn' : 'status-safe'}`}><div className="status-symbol">{suspicious ? <AlertTriangle size={22}/> : <ShieldCheck size={22}/>}</div><div><b>{suspicious ? 'Activity needs a review' : 'No strong warning pattern'}</b><p>{suspicious ? 'Several file changes may deserve a closer look.' : 'No high-volume rename or modification pattern is visible in this session.'}</p></div></div><div className="quick-actions"><button onClick={() => onGo('analysis')}><BrainCircuit size={17}/><span><b>Run threat analysis</b><small>Ask the five agents to review events</small></span><ChevronRight size={16}/></button><button onClick={() => onGo('assistant')}><Bot size={17}/><span><b>Ask the AI assistant</b><small>Get a simple security explanation</small></span><ChevronRight size={16}/></button></div></section></div></>; }
function FolderPicker({value, onSelect, disabled}) {
  const [open, setOpen] = useState(false);
  const [path, setPath] = useState('');
  const [data, setData] = useState({roots: [], directories: []});
  const [loading, setLoading] = useState(false);
  const [pickerError, setPickerError] = useState('');
  const load = async (target = '') => {
    setLoading(true); setPickerError('');
    try { const suffix = target ? `?path=${encodeURIComponent(target)}` : ''; const result = await request(`/monitoring/browse${suffix}`); setData(result); setPath(result.current_path || ''); }
    catch (e) { setPickerError(e.message); }
    finally { setLoading(false); }
  };
  const show = () => { setOpen(true); load(''); };
  return <>
    <div className="folder-row">
      <input id="folder" value={value} onChange={e => onSelect(e.target.value)} placeholder="Choose a folder path" disabled={disabled}/>
      <button type="button" className="btn btn-secondary" disabled={disabled} onClick={show}><FolderOpen size={16}/> Browse folders</button>
    </div>
    {open && <div className="picker-backdrop" onMouseDown={e => {if(e.target === e.currentTarget) setOpen(false);}}><section className="folder-picker" role="dialog" aria-modal="true" aria-label="Choose a folder">
      <div className="picker-head"><div><h3>Select a folder</h3><p>Browse folders on the computer running the backend.</p></div><button className="icon-btn" onClick={() => setOpen(false)} aria-label="Close"><X size={17}/></button></div>
      <div className="picker-path">{path || 'Choose a drive / root folder'}</div>
      <div className="picker-tools"><button className="btn btn-secondary" disabled={!path || !data.parent || loading} onClick={() => load(data.parent)}><ArrowUp size={15}/> Up one level</button><button className="btn btn-secondary" disabled={loading} onClick={() => load(path)}><RefreshCw size={15}/> Refresh</button></div>
      {pickerError && <div className="alert alert-error">{pickerError}</div>}
      <div className="picker-list">{loading ? <div className="picker-empty">Loading folders…</div> : !path ? (data.roots || []).map(root => <button className="picker-item" key={root} onClick={() => load(root)}><Folder size={17}/><span>{root}</span><ChevronRight size={15}/></button>) : data.directories?.length ? data.directories.map(dir => <button className="picker-item" key={dir.path} onClick={() => load(dir.path)}><Folder size={17}/><span>{dir.name}</span><ChevronRight size={15}/></button>) : <div className="picker-empty">No subfolders found in this location.</div>}</div>
      <div className="picker-foot"><span>{path ? 'Current folder can be selected.' : 'Select a drive to browse.'}</span><button className="btn btn-primary" disabled={!path || loading} onClick={() => {onSelect(path); setOpen(false);}}>Select this folder</button></div>
    </section></div>}
  </>;
}
function FileScanner({backend}) {
  const [scanning, setScanning] = useState(false);
  const [result, setResult] = useState(null);
  const [scanError, setScanError] = useState('');
  const scan = async (file) => {
    if (!file) return;
    setScanning(true); setScanError(''); setResult(null);
    try {
      const body = new FormData(); body.append('upload', file);
      const response = await fetch(`${API}/monitoring/scan-file`, { method: 'POST', body });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || `Scan failed (${response.status})`);
      setResult(data);
    } catch (e) { setScanError(e.message); }
    finally { setScanning(false); }
  };
  return <section className="panel file-scan-panel">
    <div className="setup-title"><div className="setup-icon"><Search size={20}/></div><div><h3>Scan an individual file</h3><p>Choose a file from Windows File Explorer and send it for a basic, safe indicator check.</p></div></div>
    <div className="file-scan-controls"><label className="btn btn-secondary file-choose"> <FolderOpen size={16}/> Browse files <input type="file" disabled={!backend || scanning} onChange={e => { scan(e.target.files?.[0]); e.target.value = ''; }}/></label><span className="field-hint-inline">Maximum file size: 10 MB · File is checked in memory only</span></div>
    {!backend && <p className="scan-help">Start the backend before selecting a file.</p>}
    {scanning && <p className="scan-help">Inspecting selected file…</p>}
    {scanError && <div className="alert alert-error"><AlertTriangle size={15}/>{scanError}</div>}
    {result && <div className="file-scan-result"><div className="scan-result-head"><b>{result.filename}</b><span className={`tag ${result.risk_level === 'High' ? 'tag-warn' : 'tag-neutral'}`}>{result.risk_level} indicator</span></div><div className="scan-meta"><span>{(result.size_bytes / 1024).toFixed(1)} KB</span><span>{result.extension}</span><span>SHA-256: {result.sha256.slice(0, 18)}…</span></div><ul>{result.indicators.map((item, index) => <li key={index}>{item}</li>)}</ul><small>{result.disclaimer}</small></div>}
  </section>;
}

function Monitoring({backend, monitor, folder, setFolder, events, counts, busy, onStart, onStop, onRefresh, onClear}) {
  const [filter, setFilter] = useState('all');
  const visible = filter === 'all' ? events : events.filter(e => e.event_type === filter);
  return <><PageIntro eyebrow="REAL-TIME FILE ACTIVITY" title="Live monitoring" text="Choose a folder to monitor continuously, or browse to an individual file for a one-time indicator check."/>
    <FileScanner backend={backend}/>
    <section className="panel setup-panel"><div className="setup-title"><div className="setup-icon"><FolderOpen size={21}/></div><div><h3>Choose a folder to monitor</h3><p>For your first test, select the project's <code>test_environment</code> folder.</p></div></div>
      <label className="field-label" htmlFor="folder">Folder path on backend computer</label>
      <FolderPicker value={folder} onSelect={setFolder} disabled={!backend || monitor.monitoring || busy}/>
      <div className="folder-row folder-actions"><button className="btn btn-primary" disabled={!backend || busy || monitor.monitoring || !folder.trim()} onClick={onStart}><Play size={16}/>{busy ? 'Starting…' : 'Start monitoring'}</button><button className="btn btn-danger-soft" disabled={!monitor.monitoring || busy} onClick={onStop}><Square size={15}/> Stop monitoring</button><button className="btn btn-secondary" disabled={!backend || busy} onClick={onRefresh}><RefreshCw size={15}/> Refresh status</button></div>
      <div className="field-hint"><span className={backend ? 'hint-good' : 'hint-bad'}>{backend ? <Check size={13}/> : <WifiOff size={13}/>} {backend ? 'Backend connected' : 'Start the backend first'}</span><span>Only select a dedicated test folder; avoid system or personal folders.</span></div>
    </section>
    <div className="monitor-status-row"><div className={`monitor-status ${monitor.monitoring ? 'running' : ''}`}><span className="large-pulse"/><div><b>{monitor.monitoring ? 'Monitoring is active' : 'Monitoring is stopped'}</b><small>{monitor.monitoring ? monitor.folder : 'Start monitoring to capture file activity.'}</small>{monitor.monitoring && <small>Started: {prettyTime(monitor.started_at)} · Capture: {monitor.watch_backend || 'unknown'}</small>}{monitor.monitor_error && <small className="bad-text">Monitor error: {monitor.monitor_error}</small>}</div></div><div className="mini-metrics"><div><b>{events.length}</b><span>Events</span></div><div><b>{counts.created || 0}</b><span>Created</span></div><div><b>{counts.modified || 0}</b><span>Modified</span></div><div><b>{counts.renamed || 0}</b><span>Renamed</span></div></div></div>
    <section className="panel"><div className="panel-head"><div><h3>Live activity log</h3><p>{events.length} event(s) captured · updates automatically while monitoring is active</p></div><div className="log-actions"><select value={filter} onChange={e=>setFilter(e.target.value)} aria-label="Filter events"><option value="all">All activity</option><option value="created">Created</option><option value="modified">Modified</option><option value="renamed">Renamed</option><option value="deleted">Deleted</option></select><button className="icon-btn" onClick={onRefresh} title="Refresh"><RefreshCw size={16}/></button><button className="icon-btn" onClick={onClear} title="Clear event history"><Trash2 size={16}/></button></div></div><EventTable events={visible}/></section>
    <div className="notice"><CircleHelp size={17}/><p><b>Test safely:</b> start monitoring first, then create, edit, rename and delete harmless dummy files inside <code>test_environment</code>. The simulator only creates and renames dummy text files; it does not encrypt files.</p></div>
  </>;
}
function Analysis({events, workflow, busy, onAnalyse}) { const risk = workflow?.risk; return <><PageIntro eyebrow="FIVE-AGENT REVIEW" title="Threat analysis" text="Run a simple investigation across the events captured by your monitor." action={<button className="btn btn-primary" disabled={!events.length || busy} onClick={onAnalyse}><Zap size={16}/>{busy ? 'Analysing…' : 'Run analysis'}</button>}/><div className="analysis-intro"><div className="analysis-badge"><BrainCircuit size={24}/></div><div><b>How the analysis works</b><p>Events are checked by the Random Forest classifier and reviewed by five small agents. Results are indicators for a human to review.</p></div></div>{workflow ? <><div className="ml-result"><div className="ml-result-icon"><BrainCircuit size={18}/></div><div><small>RANDOM FOREST CLASSIFIER</small><b>{workflow.ml_prediction.prediction} activity pattern</b><span>{workflow.ml_prediction.confidence}% model confidence · {workflow.ml_prediction.risk} model label</span></div><span className={`ml-chip ${workflow.ml_prediction.prediction === 'Suspicious' ? 'tag-warn' : 'tag-neutral'}`}>{workflow.ml_prediction.prediction.toUpperCase()}</span></div><div className="risk-summary"><div><span className="eyebrow">OVERALL RISK INDICATOR</span><div className="risk-score">{risk.risk_score}<small>/100</small></div><b className={`risk-level risk-${risk.risk_level.toLowerCase()}`}>{risk.risk_level} RISK</b></div><div className="risk-meter"><div style={{width:`${risk.risk_score}%`}}/></div><p>This is a learning-project score based on file event patterns, not a confirmed malware verdict.</p></div><div className="agent-grid">{[{name:'Monitoring Agent',desc:'Standardised captured file events',icon:Activity,detail:`${workflow.monitoring.length} events received`},{name:'Behaviour Agent',desc:'Counted activity types and patterns',icon:BrainCircuit,detail:`${workflow.behaviour.modified_files} modified · ${workflow.behaviour.renamed_files} renamed`},{name:'Investigation Agent',desc:'Looked up local security guidance',icon:Search,detail:`${workflow.investigation.investigation_results.length} knowledge result(s)`},{name:'Risk Agent',desc:'Calculated a simple risk indicator',icon:Gauge,detail:`${risk.risk_score}/100 · ${risk.risk_level}`},{name:'Response Agent',desc:'Suggested safe next steps',icon:ShieldCheck,detail:`${workflow.response.recommended_actions.length} recommendations`}].map((a,i)=>{const Icon=a.icon;return <div className="agent-card" style={{animationDelay:`${i*90}ms`}} key={a.name}><div className="agent-card-top"><span className="agent-icon"><Icon size={18}/></span><span className="agent-done"><Check size={13}/> Done</span></div><b>{a.name}</b><p>{a.desc}</p><small>{a.detail}</small></div>;})}</div><section className="panel recommendations"><div className="panel-head"><div><h3>Recommended next steps</h3><p>Review these suggestions before taking action</p></div><ShieldCheck className="head-icon"/></div><ul>{workflow.response.recommended_actions.map((a,i)=><li key={i}><span>{i+1}</span>{a}</li>)}</ul></section></> : <div className="empty-analysis"><div className="empty-graphic"><BrainCircuit size={38}/></div><h3>Ready when you are</h3><p>{events.length ? `${events.length} file events are available to review.` : 'Start monitoring and make a few changes in your test folder first.'}</p><button className="btn btn-primary" disabled={!events.length || busy} onClick={onAnalyse}><Zap size={16}/> Run five-agent analysis</button></div>}</>; }
function Assistant({chat, question, setQuestion, busy, onAsk, aiStatus}) { const suggestions=['What is ransomware?','Which file activities can look suspicious?','What should I do after a high-risk alert?']; return <><PageIntro eyebrow="PLAIN-LANGUAGE SECURITY HELP" title="AI assistant" text="Ask questions in everyday language. Gemini is used when configured; otherwise the assistant provides built-in guidance."/><div className="chat-layout"><div className="chat-panel"><div className="chat-head"><div className="bot-avatar"><Bot size={20}/></div><div><b>RansomShield guide</b><small><span className="live-dot"/> {aiStatus?.configured ? 'Gemini configured' : 'Offline guidance available'}</small></div><span className="chat-mode">{aiStatus?.configured ? `GEMINI · ${aiStatus.model}` : 'OFFLINE MODE'}</span></div><div className="chat-messages">{chat.map((m,i)=><div key={i} className={`message-row ${m.role}`}><div className="message-avatar">{m.role === 'assistant' ? <Sparkles size={15}/> : 'You'}</div><div className="message-bubble">{m.text}{m.mode && <small className="sources">Response mode: {m.mode}{m.provider_error ? ` · ${m.provider_error}` : ''}</small>}{m.sources?.length > 0 && <small className="sources">Sources: {m.sources.map(s=>s.split(/[\\/]/).pop()).join(', ')}</small>}</div></div>)}{busy && <div className="message-row assistant"><div className="message-avatar"><Sparkles size={15}/></div><div className="message-bubble typing"><i/><i/><i/></div></div>}</div><form className="chat-compose" onSubmit={e=>{e.preventDefault();onAsk();}}><input value={question} onChange={e=>setQuestion(e.target.value)} placeholder="Ask a security question…"/><button className="send-btn" disabled={!question.trim() || busy}><Send size={17}/></button></form></div><aside className="suggestion-panel"><div className="suggestion-icon"><Sparkles size={19}/></div><h3>Try asking</h3><p>Not sure where to start? Choose a question.</p>{suggestions.map(s=><button key={s} onClick={()=>onAsk(s)}>{s}<ChevronRight size={15}/></button>)}<div className="assistant-note"><ShieldCheck size={16}/><span>Use AI responses as guidance. Always verify security decisions.</span></div></aside></div></>; }
function Reports({events, workflow, onDownload}) { return <><PageIntro eyebrow="YOUR ACTIVITY, MADE CLEAR" title="Reports" text="Create a PDF summary of the real events captured in this session." action={<button className="btn btn-primary" onClick={onDownload}><Download size={16}/> Download PDF report</button>}/><div className="report-hero"><div className="report-icon"><FileText size={27}/></div><div><h3>Security activity report</h3><p>Includes event timestamps, file activity and the current agent risk assessment.</p></div><div className="report-count"><b>{events.length}</b><span>recorded events</span></div></div><div className="stats-grid report-stats"><Stat icon={Files} label="Events in report" value={events.length} note="Current monitoring session"/><Stat icon={AlertTriangle} label="Rename events" value={events.filter(e=>e.event_type==='renamed').length} note="Review if unexpected" tone="amber"/><Stat icon={BrainCircuit} label="Latest risk score" value={workflow?.risk?.risk_score ?? '—'} note={workflow?.risk?.risk_level ? `${workflow.risk.risk_level} indicator` : 'Run threat analysis'} tone="violet"/></div><section className="panel"><div className="panel-head"><div><h3>Included file activity</h3><p>Up to 250 latest events are included in the PDF</p></div><button className="text-btn" onClick={onDownload}>Download <Download size={14}/></button></div><EventTable events={events} compact/></section></>; }
function Help({backend, monitor}) { return <><PageIntro eyebrow="GETTING STARTED" title="Settings & help" text="A few simple notes to help you use RansomShield AI confidently."/><div className="help-grid"><section className="panel"><div className="panel-head"><div><h3>Connection status</h3><p>Is the local API available?</p></div>{backend ? <Wifi className="good-text"/> : <WifiOff className="bad-text"/>}</div><div className="setting-row"><span>Backend API</span><b className={backend?'good-text':'bad-text'}>{backend?'Connected':'Not connected'}</b></div><div className="setting-row"><span>File monitoring</span><b>{monitor.monitoring?'Active':'Stopped'}</b></div><div className="setting-row"><span>AI assistant</span><b>Gemini optional / offline fallback</b></div><div className="setting-row"><span>Data storage</span><b>Local JSONL event history</b></div></section><section className="panel"><h3>Quick start</h3><ol className="steps"><li><span>1</span><div><b>Start the backend</b><p>Run the backend command from the project folder.</p></div></li><li><span>2</span><div><b>Open Live monitoring</b><p>Use Browse folders to select the project's <code>test_environment</code> folder, then press Start.</p></div></li><li><span>3</span><div><b>Create harmless test files</b><p>Try creating, editing and renaming files in that folder.</p></div></li><li><span>4</span><div><b>Analyse and export</b><p>Run the five-agent review and download a PDF report.</p></div></li></ol></section></div><div className="notice"><CircleHelp size={17}/><p>This mini project demonstrates file-event monitoring and simple behaviour scoring. It is not a replacement for antivirus software or professional endpoint protection.</p></div></>; }
export default App;
