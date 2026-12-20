import type { AgentRecord } from "../types/zzz";

export interface MemberEvaluation {
  agent: AgentRecord;
  isAdditionalActive: boolean;
  matchedReasons: string[];
  missingHint: string;
}

export interface RoleCoverage {
  dps: boolean;
  breakerOrAnomaly: boolean;
  supportOrDefense: boolean;
}

export interface TeamEvaluationResult {
  activeCount: number;
  totalCount: number;
  members: MemberEvaluation[];
  roleCoverage: RoleCoverage;
  brokenAgents: AgentRecord[];
}

function norm(v: string | undefined): string {
  return (v ?? "").trim().toLowerCase();
}

function matchesElement(mateElement: string, ruleAttr: string): boolean {
  const e = norm(mateElement);
  const r = norm(ruleAttr);
  if (!e || !r) return false;
  return e === r || r.includes(e) || e.includes(r);
}

function matchesSpecialty(mateSpec: string, ruleSpec: string): boolean {
  const s = norm(mateSpec);
  const r = norm(ruleSpec);
  if (!s || !r) return false;
  if (s === r) return true;
  const aliases: Record<string, string[]> = {
    atacante: ["attack", "atacante", "ruptura", "rupture", "dps"],
    aturdimiento: ["stun", "aturdimiento", "rompedor"],
    anomalía: ["anomaly", "anomalia", "anomalía"],
    auxiliar: ["support", "auxiliar", "apoyo", "soporte"],
    defensa: ["defense", "defensa", "armorer", "armero"],
  };
  for (const group of Object.values(aliases)) {
    if (group.includes(s) && group.includes(r)) {
      return true;
    }
  }
  return false;
}

function isAgentAdditionalActive(
  agent: AgentRecord,
  teammates: AgentRecord[]
): { active: boolean; reasons: string[]; missingHint: string } {
  const rules = agent.additionalAbilityRules;
  if (teammates.length === 0) {
    return {
      active: false,
      reasons: [],
      missingHint: "Añade al menos 1 compañero compatible.",
    };
  }

  const reasons: string[] = [];
  for (const mate of teammates) {
    if (rules.sameFaction && norm(mate.faction) && norm(mate.faction) === norm(agent.faction)) {
      reasons.push(`Misma facción (${mate.name})`);
    }
    for (const attr of rules.attributes) {
      if (matchesElement(mate.element, attr)) {
        reasons.push(`Atributo ${attr} (${mate.name})`);
      }
    }
    for (const spec of rules.specialties) {
      if (matchesSpecialty(mate.specialty, spec)) {
        reasons.push(`Especialidad ${spec} (${mate.name})`);
      }
    }
  }

  if (reasons.length > 0) {
    return { active: true, reasons: Array.from(new Set(reasons)), missingHint: "" };
  }

  const needed: string[] = [];
  if (rules.sameFaction && agent.faction) needed.push(`Facción ${agent.faction}`);
  if (rules.attributes.length > 0) needed.push(`Atributo ${rules.attributes.join("/")}`);
  if (rules.specialties.length > 0) needed.push(`Rol ${rules.specialties.join("/")}`);

  return {
    active: false,
    reasons: [],
    missingHint: `Requiere compañero de: ${needed.join(" o ") || "misma facción"}`,
  };
}

function classifyRole(specialty: string): keyof RoleCoverage | null {
  const s = norm(specialty);
  if (["attack", "atacante", "rupture", "ruptura", "dps"].includes(s)) return "dps";
  if (["stun", "aturdimiento", "anomaly", "anomalia", "anomalía"].includes(s)) {
    return "breakerOrAnomaly";
  }
  if (["support", "auxiliar", "apoyo", "soporte", "defense", "defensa", "armorer", "armero"].includes(s)) {
    return "supportOrDefense";
  }
  return null;
}

/** Evaluates a ZZZ squad (1-3 agents) for real 3/3 Additional Ability activation and tactical role coverage. */
export function evaluateTeam(team: AgentRecord[]): TeamEvaluationResult {
  if (!Array.isArray(team) || team.length === 0 || team.length > 3) {
    throw new Error("evaluateTeam requiere entre 1 y 3 agentes");
  }

  const members: MemberEvaluation[] = team.map((agent, idx) => {
    const teammates = team.filter((_, i) => i !== idx);
    const res = isAgentAdditionalActive(agent, teammates);
    return {
      agent,
      isAdditionalActive: res.active,
      matchedReasons: res.reasons,
      missingHint: res.missingHint,
    };
  });

  const roleCoverage: RoleCoverage = {
    dps: false,
    breakerOrAnomaly: false,
    supportOrDefense: false,
  };
  for (const agent of team) {
    const bucket = classifyRole(agent.specialty);
    if (bucket) roleCoverage[bucket] = true;
  }

  const activeCount = members.filter((m) => m.isAdditionalActive).length;
  const brokenAgents = members.filter((m) => !m.isAdditionalActive).map((m) => m.agent);

  return {
    activeCount,
    totalCount: team.length,
    members,
    roleCoverage,
    brokenAgents,
  };
}

/** Suggests roster candidates that complete 3/3 Additional Ability synergy for the current partial or broken squad. */
export function suggestPartners(
  currentTeam: AgentRecord[],
  roster: AgentRecord[],
  limit = 4
): AgentRecord[] {
  const chosenIds = new Set(currentTeam.map((a) => a.id));
  const baseTeam = currentTeam.slice(0, 2);
  const candidates = roster.filter((a) => !chosenIds.has(a.id));

  const scored = candidates.map((candidate) => {
    const trial = [...baseTeam, candidate];
    const evalRes = evaluateTeam(trial);
    const covScore =
      Number(evalRes.roleCoverage.dps) +
      Number(evalRes.roleCoverage.breakerOrAnomaly) +
      Number(evalRes.roleCoverage.supportOrDefense);
    return { candidate, score: evalRes.activeCount * 10 + covScore };
  });

  scored.sort((a, b) => b.score - a.score);
  return scored.slice(0, Math.max(0, limit)).map((s) => s.candidate);
}
