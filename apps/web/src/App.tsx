import { Activity, BarChart3, Bell, BriefcaseBusiness, Building2, Search, ShieldCheck } from "lucide-react";

const modules = [
  { icon: Building2, title: "Company Research", detail: "Business model, financials, management and governance" },
  { icon: BarChart3, title: "Valuation & Quality", detail: "Ratios, cash flows, valuation models and quality checks" },
  { icon: Activity, title: "Market Scanner", detail: "Technical screens, momentum and configurable filters" },
  { icon: BriefcaseBusiness, title: "Portfolio & Watchlist", detail: "Track companies, thesis notes and paper portfolios" },
  { icon: Bell, title: "Alerts & Events", detail: "Announcements, results, corporate actions and watch alerts" },
  { icon: ShieldCheck, title: "Risk & Forensics", detail: "Governance flags, accounting checks and data confidence" },
];

function App() {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-mark">E</div>
        <div className="brand-copy"><strong>EQUITY INTELLIGENCE</strong><span>TERMINAL · INDIA</span></div>
        <nav>
          <a className="active" href="#overview">Overview</a>
          <a href="#research">Equity Research</a>
          <a href="#scanner">Market Scanner</a>
          <a href="#portfolio">Portfolio & Watchlist</a>
          <a href="#alerts">Alerts & Events</a>
        </nav>
        <div className="sidebar-foot">RESEARCH WORKSPACE<br/><span>Data connections pending</span></div>
      </aside>

      <main className="main-content" id="overview">
        <header className="topbar">
          <div><span className="eyebrow">INDIAN EQUITY MARKETS</span><h1>Research Overview</h1></div>
          <button className="search-button"><Search size={16}/> Search company or symbol</button>
        </header>

        <section className="welcome-panel">
          <div>
            <span className="eyebrow">EQUITY INTELLIGENCE TERMINAL</span>
            <h2>Evidence-led research.<br/>Clearer investment decisions.</h2>
            <p>A unified research workspace for NSE and BSE listed companies.</p>
          </div>
          <div className="panel-stamp"><span>BUILD</span><strong>0.1</strong><small>FOUNDATION</small></div>
        </section>

        <div className="section-heading"><div><span className="eyebrow">WORKSPACE</span><h2>Research modules</h2></div><span className="status-pill"><i/> Foundation setup</span></div>
        <section className="module-grid">
          {modules.map(({icon: Icon, title, detail}) => (
            <article className="module-card" key={title}>
              <div className="module-icon"><Icon size={19}/></div>
              <h3>{title}</h3><p>{detail}</p><span className="module-status">IN DEVELOPMENT</span>
            </article>
          ))}
        </section>

        <section className="notice">
          <div><strong>Market data is not connected yet</strong><p>This workspace currently contains no live or historical market data. Provider integrations, licensing checks and data validation are the next implementation milestones.</p></div>
          <span className="notice-tag">NO LIVE DATA</span>
        </section>
        <footer>Equity Intelligence Terminal · Initial foundation · Research only · No broker execution</footer>
      </main>
    </div>
  );
}

export default App;
