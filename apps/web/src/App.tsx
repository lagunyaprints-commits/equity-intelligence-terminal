import { useEffect, useState } from "react";
import { Activity, BarChart3, Bell, BriefcaseBusiness, Building2, Search, ShieldCheck, RefreshCw } from "lucide-react";

const API = (import.meta.env.VITE_API_BASE_URL || "http://localhost:8000").replace(/\/$/, "");
type Company = { id: number; name: string; symbol: string; exchange: string; isin?: string | null; sector?: string | null; industry?: string | null; source_name?: string | null };
type Fact = { period_end: string; period_type: string; basis: string; statement: string; line_item: string; value: string; currency: string; unit: string; source_name: string; source_document?: string | null };
type Coverage = { financial_fact_count: number; data_status: string; note: string };
type Metric = { period_end: string; period_type: string; currency: string; metrics: Record<string, number | null>; methodology: string; source_names: string[] };
const modules = [
  { icon: Building2, title: "Company Research", detail: "Business profile, reported financials and source coverage" },
  { icon: BarChart3, title: "Valuation & Quality", detail: "Ratios, cash flows, valuation models and quality checks" },
  { icon: Activity, title: "Market Scanner", detail: "Technical screens, momentum and configurable filters" },
  { icon: BriefcaseBusiness, title: "Portfolio & Watchlist", detail: "Track companies, thesis notes and paper portfolios" },
  { icon: Bell, title: "Alerts & Events", detail: "Announcements, results, corporate actions and watch alerts" },
  { icon: ShieldCheck, title: "Risk & Forensics", detail: "Governance flags, accounting checks and data confidence" },
];

function App() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<Company[]>([]);
  const [selected, setSelected] = useState<Company | null>(null);
  const [facts, setFacts] = useState<Fact[]>([]);
  const [coverage, setCoverage] = useState<Coverage | null>(null);
  const [metrics, setMetrics] = useState<Metric[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [apiOnline, setApiOnline] = useState<boolean | null>(null);

  useEffect(() => {
    fetch(`${API}/health`).then(r => { if (!r.ok) throw new Error("API unavailable"); setApiOnline(true); })
      .catch(() => setApiOnline(false));
  }, []);

  async function searchCompanies(event: React.FormEvent) {
    event.preventDefault();
    if (!query.trim()) return;
    setLoading(true); setError(""); setSelected(null); setFacts([]); setCoverage(null); setMetrics([]);
    try {
      const response = await fetch(`${API}/api/v1/companies?q=${encodeURIComponent(query.trim())}&limit=25`);
      if (!response.ok) throw new Error(`Search failed (${response.status})`);
      setResults(await response.json());
    } catch (e) { setError(e instanceof Error ? e.message : "Unable to search companies."); }
    finally { setLoading(false); }
  }

  async function openCompany(company: Company) {
    setSelected(company); setLoading(true); setError(""); setFacts([]); setCoverage(null);
    try {
      const [financialResponse, coverageResponse, metricsResponse] = await Promise.all([
        fetch(`${API}/api/v1/companies/${company.id}/financials?basis=consolidated`),
        fetch(`${API}/api/v1/companies/${company.id}/data-coverage`),
        fetch(`${API}/api/v1/companies/${company.id}/financial-metrics?basis=consolidated`)
      ]);
      if (!financialResponse.ok || !coverageResponse.ok || !metricsResponse.ok) throw new Error("Could not load company research.");
      setFacts(await financialResponse.json());
      setCoverage(await coverageResponse.json());
      setMetrics(await metricsResponse.json());
    } catch (e) { setError(e instanceof Error ? e.message : "Unable to load company."); }
    finally { setLoading(false); }
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-mark">E</div>
        <div className="brand-copy"><strong>EQUITY INTELLIGENCE</strong><span>TERMINAL · INDIA</span></div>
        <nav><a className="active" href="#overview">Overview</a><a href="#research">Equity Research</a><a href="#scanner">Market Scanner</a><a href="#portfolio">Portfolio & Watchlist</a><a href="#alerts">Alerts & Events</a></nav>
        <div className="sidebar-foot">RESEARCH WORKSPACE<br/><span>Evidence before opinion</span></div>
      </aside>
      <main className="main-content" id="overview">
        <header className="topbar">
          <div><span className="eyebrow">INDIAN EQUITY MARKETS</span><h1>Research Overview</h1></div>
          <span className={`api-pill ${apiOnline === true ? "online" : ""}`}><i/>{apiOnline === null ? "CHECKING API" : apiOnline ? "API ONLINE" : "API OFFLINE"}</span>
        </header>
        <section className="welcome-panel">
          <div><span className="eyebrow">EQUITY INTELLIGENCE TERMINAL</span><h2>Evidence-led research.<br/>Clearer investment decisions.</h2><p>A source-aware research workspace for NSE and BSE listed companies.</p></div>
          <div className="panel-stamp"><span>BUILD</span><strong>0.2</strong><small>RESEARCH</small></div>
        </section>

        <section className="research-panel" id="research">
          <div className="section-heading"><div><span className="eyebrow">COMPANY INTELLIGENCE</span><h2>Research a listed company</h2></div><span className="status-pill">NSE · BSE</span></div>
          <form className="search-form" onSubmit={searchCompanies}>
            <Search size={17}/><input value={query} onChange={e => setQuery(e.target.value)} placeholder="Enter company name, symbol or ISIN" aria-label="Company name, symbol or ISIN"/>
            <button type="submit" disabled={loading || !query.trim()}>{loading ? "Loading…" : "Search"}</button>
          </form>
          {error && <p className="error-message">{error}</p>}
          {results.length > 0 && <div className="company-results">{results.map(company => <button className="company-result" key={company.id} onClick={() => openCompany(company)}><span><strong>{company.name}</strong><small>{company.symbol} · {company.exchange}{company.sector ? ` · ${company.sector}` : ""}</small></span><span>VIEW →</span></button>)}</div>}
          {results.length === 0 && query && !loading && !error && <p className="muted">No matching company in the locally imported security master.</p>}
          {selected && <div className="company-detail">
            <div className="company-title"><div><span className="eyebrow">COMPANY PROFILE</span><h3>{selected.name}</h3><p>{selected.symbol} · {selected.exchange}{selected.isin ? ` · ISIN ${selected.isin}` : ""}</p></div><button className="subtle-button" onClick={() => openCompany(selected)}><RefreshCw size={14}/> Refresh</button></div>
            <div className="coverage-grid"><div><small>FINANCIAL FACTS</small><strong>{coverage?.financial_fact_count ?? "—"}</strong></div><div><small>DATA COVERAGE</small><strong>{coverage?.data_status ?? "Loading"}</strong></div><div><small>BASIS</small><strong>Consolidated</strong></div></div>
            <p className="muted">{coverage?.note || "Loading data coverage…"}</p>
            <h4>Calculated financial metrics</h4>
            {metrics.length ? <div className="table-wrap"><table><thead><tr><th>Period</th><th>Gross margin</th><th>Operating margin</th><th>Net margin</th><th>Current ratio</th><th>Debt / equity</th><th>OCF / net profit</th></tr></thead><tbody>{metrics.map(metric => <tr key={`${metric.period_end}-${metric.period_type}`}><td>{metric.period_end} <small>{metric.period_type}</small></td>{["gross_margin","operating_margin","net_margin","current_ratio","debt_to_equity","operating_cash_flow_to_net_profit"].map(key => <td key={key}>{metric.metrics[key] === null || metric.metrics[key] === undefined ? "—" : Number(metric.metrics[key]).toFixed(2)}</td>)}</tr>)}</tbody></table></div> : <p className="empty-state">Metrics appear only when source facts have been reviewed and imported using exact canonical line-item identifiers. Missing inputs remain blank.</p>}
            <h4>Reported financial facts</h4>
            {facts.length ? <div className="table-wrap"><table><thead><tr><th>Period end</th><th>Statement</th><th>Line item</th><th>Value</th><th>Source</th></tr></thead><tbody>{facts.map((fact, i) => <tr key={`${fact.period_end}-${fact.statement}-${fact.line_item}-${i}`}><td>{fact.period_end}</td><td>{fact.statement}</td><td>{fact.line_item}</td><td>{Number(fact.value).toLocaleString("en-IN", { maximumFractionDigits: 2 })} {fact.currency} <small>{fact.unit}</small></td><td>{fact.source_name}</td></tr>)}</tbody></table></div> : <p className="empty-state">No consolidated financial facts have been imported for this company yet. Upload verified exchange/company disclosures through the admin ingestion endpoints.</p>}
          </div>}
        </section>

        <div className="section-heading"><div><span className="eyebrow">WORKSPACE</span><h2>Research modules</h2></div><span className="status-pill"><i/> In development</span></div>
        <section className="module-grid">{modules.map(({icon: Icon, title, detail}) => <article className="module-card" key={title}><div className="module-icon"><Icon size={19}/></div><h3>{title}</h3><p>{detail}</p><span className="module-status">IN DEVELOPMENT</span></article>)}</section>
        <section className="notice"><div><strong>Live market data is not connected</strong><p>Company search and imported financial records are served by your API/database. No live NSE/BSE prices or automated exchange downloads are represented here.</p></div><span className="notice-tag">RESEARCH ONLY</span></section>
        <footer>Equity Intelligence Terminal · Data provenance first · No broker execution</footer>
      </main>
    </div>
  );
}
export default App;
