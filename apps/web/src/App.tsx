import { useEffect, useState } from "react";
import { Bell, Database, Layers, ShieldCheck, Sparkles, Swords } from "lucide-react";
import { normalizeAgents, normalizeBetaDiffs, normalizeWEngines } from "./data/normalize";
import { SAMPLE_AGENTS, SAMPLE_CHANGELOG, SAMPLE_WENGINES } from "./data/sampleRoster";
import { AgentGrid } from "./components/AgentGrid";
import { TeamSimulator } from "./components/TeamSimulator";
import { WEngineTable } from "./components/WEngineTable";
import { BetaChangelog } from "./components/BetaChangelog";
import { StudioPreview } from "./components/StudioPreview";
import type { AgentRecord, BetaDiffRecord, WEngineRecord } from "./types/zzz";

type TabId = "agents" | "team" | "studio" | "wengines" | "beta";

async function loadDataset<T>(
  url: string,
  normalize: (raw: unknown) => T[],
  apply: (items: T[]) => void,
  allowEmpty = false
): Promise<boolean> {
  try {
    const res = await fetch(url);
    if (!res.ok) return false;
    const parsed: unknown = await res.json();
    const items = normalize(parsed);
    if (allowEmpty || items.length > 0) {
      apply(items);
      return true;
    }
    return false;
  } catch {
    return false;
  }
}

export function App() {
  const [tab, setTab] = useState<TabId>("agents");
  const [agents, setAgents] = useState<AgentRecord[]>(SAMPLE_AGENTS);
  const [wengines, setWengines] = useState<WEngineRecord[]>(SAMPLE_WENGINES);
  const [diffs, setDiffs] = useState<BetaDiffRecord[]>(SAMPLE_CHANGELOG);
  const [team, setTeam] = useState<AgentRecord[]>(SAMPLE_AGENTS.slice(0, 3));
  const [studioAgent, setStudioAgent] = useState<AgentRecord>(SAMPLE_AGENTS[0]);
  const [isLiveDataset, setIsLiveDataset] = useState(false);

  useEffect(() => {
    void loadDataset("./data/agents.json", normalizeAgents, (loaded) => {
      setAgents(loaded);
      setStudioAgent(loaded[0]);
      setTeam(loaded.slice(0, 3));
      setIsLiveDataset(true);
    });
    void loadDataset("./data/wengines.json", normalizeWEngines, setWengines);
    void loadDataset("./data/changelog.json", normalizeBetaDiffs, setDiffs, true);
  }, []);

  const handleAddToTeam = (agent: AgentRecord) => {
    if (team.some((m) => m.id === agent.id)) {
      setTab("team");
      return;
    }
    const next = team.length < 3 ? [...team, agent] : [team[0], team[1], agent];
    setTeam(next);
    setTab("team");
  };

  return (
    <div className="app-shell">
      <header className="masthead">
        <div className="hazard-rail" aria-hidden="true" />
        <div className="masthead-inner">
          <div className="masthead-bg-word" aria-hidden="true">
            NEW ERIDU
          </div>

          <div className="brand-group">
            <div className="brand-strip">
              <span className="sticker-tag sticker-yellow">
                <span>H.D.D. Studio</span>
              </span>
              <span className="sticker-tag sticker-paper">
                <Database size={12} aria-hidden="true" />
                <span>
                  {isLiveDataset ? `Datos reales · ${agents.length} agentes` : `Muestra local · ${agents.length} agentes`}
                </span>
              </span>
            </div>
            <h1 className="brand-title">ZZZ H.D.D. Studio</h1>
            <p className="brand-lead">
              Infografías en español, sinergia de escuadrón 3/3, comparador W-Engine y seguimiento de cambios beta.
            </p>
          </div>

          <nav className="nav-tabs" aria-label="Secciones principales">
            <button
              type="button"
              className={`tab-btn ${tab === "agents" ? "active" : ""}`}
              onClick={() => setTab("agents")}
            >
              <Layers size={15} aria-hidden="true" /> Agentes
            </button>
            <button
              type="button"
              className={`tab-btn ${tab === "team" ? "active" : ""}`}
              onClick={() => setTab("team")}
            >
              <ShieldCheck size={15} aria-hidden="true" /> Sinergia 3/3
            </button>
            <button
              type="button"
              className={`tab-btn ${tab === "studio" ? "active" : ""}`}
              onClick={() => setTab("studio")}
            >
              <Sparkles size={15} aria-hidden="true" /> Estudio Gráfico
            </button>
            <button
              type="button"
              className={`tab-btn ${tab === "wengines" ? "active" : ""}`}
              onClick={() => setTab("wengines")}
            >
              <Swords size={15} aria-hidden="true" /> W-Engines
            </button>
            <button
              type="button"
              className={`tab-btn ${tab === "beta" ? "active" : ""}`}
              onClick={() => setTab("beta")}
            >
              <Bell size={15} aria-hidden="true" /> Beta Diff
            </button>
          </nav>
        </div>
      </header>

      <main>
        {tab === "agents" && (
          <AgentGrid
            agents={agents}
            onAddToTeam={handleAddToTeam}
            onSendToStudio={(agent) => {
              setStudioAgent(agent);
              setTab("studio");
            }}
          />
        )}
        {tab === "team" && (
          <TeamSimulator roster={agents} team={team} onChangeTeam={setTeam} />
        )}
        {tab === "studio" && (
          <StudioPreview
            agents={agents}
            selectedAgent={studioAgent}
            onSelectAgent={setStudioAgent}
          />
        )}
        {tab === "wengines" && <WEngineTable wengines={wengines} />}
        {tab === "beta" && <BetaChangelog diffs={diffs} />}
      </main>

      <footer className="hdd-footer">
        <span>New Eridu Inter-Knot Archive · Sin cookies ni APIs de pago</span>
        <span>MIT Open Source · CLI zzz-card &amp; Exportación Canvas</span>
      </footer>
    </div>
  );
}

export default App;
