import { useEffect, useState } from "react";
import { Layers, ShieldCheck, Sparkles, Swords, Bell } from "lucide-react";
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
  apply: (items: T[]) => void
): Promise<void> {
  try {
    const res = await fetch(url);
    if (!res.ok) return;
    const parsed: unknown = await res.json();
    const items = normalize(parsed);
    if (items.length > 0) {
      apply(items);
    }
  } catch {
    // Fallback silencioso al roster de muestra cuando no hay JSON generado localmente.
  }
}

export function App() {
  const [tab, setTab] = useState<TabId>("agents");
  const [agents, setAgents] = useState<AgentRecord[]>(SAMPLE_AGENTS);
  const [wengines, setWengines] = useState<WEngineRecord[]>(SAMPLE_WENGINES);
  const [diffs, setDiffs] = useState<BetaDiffRecord[]>(SAMPLE_CHANGELOG);
  const [team, setTeam] = useState<AgentRecord[]>(SAMPLE_AGENTS.slice(0, 3));
  const [studioAgent, setStudioAgent] = useState<AgentRecord>(SAMPLE_AGENTS[0]);

  useEffect(() => {
    void loadDataset("./data/agents.json", normalizeAgents, (loaded) => {
      setAgents(loaded);
      setStudioAgent(loaded[0]);
    });
    void loadDataset("./data/wengines.json", normalizeWEngines, setWengines);
    void loadDataset("./data/changelog.json", normalizeBetaDiffs, setDiffs);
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
      <header className="topbar">
        <div>
          <h1 className="brand-title">ZZZ H.D.D. Studio</h1>
          <p className="brand-sub">
            Sinergias 3/3 · Infografías en Español · Miniaturas Indexcast · Tracker Beta
          </p>
        </div>

        <nav className="tabs">
          <button className={`tab-btn ${tab === "agents" ? "active" : ""}`} onClick={() => setTab("agents")}>
            <Layers size={16} /> Agentes
          </button>
          <button className={`tab-btn ${tab === "team" ? "active" : ""}`} onClick={() => setTab("team")}>
            <ShieldCheck size={16} /> Sinergia 3/3
          </button>
          <button className={`tab-btn ${tab === "studio" ? "active" : ""}`} onClick={() => setTab("studio")}>
            <Sparkles size={16} /> Estudio Gráfico
          </button>
          <button className={`tab-btn ${tab === "wengines" ? "active" : ""}`} onClick={() => setTab("wengines")}>
            <Swords size={16} /> W-Engines
          </button>
          <button className={`tab-btn ${tab === "beta" ? "active" : ""}`} onClick={() => setTab("beta")}>
            <Bell size={16} /> Tracker Beta
          </button>
        </nav>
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
    </div>
  );
}
export default App;
