export interface AdditionalAbilityRules {
  sameFaction: boolean;
  attributes: string[];
  specialties: string[];
}

export interface AgentRecord {
  id: string;
  name: string;
  rarity: "S" | "A" | "B" | "C";
  element: string;
  specialty: string;
  faction: string;
  accentColor?: string;
  mindscapeColor?: string;
  iconUrl?: string | null;
  passiveEs?: string;
  recommendedWEngine?: string;
  recommendedDiscs?: string;
  additionalAbilityRules: AdditionalAbilityRules;
}

export interface WEngineRecord {
  id: string;
  name: string;
  rarity: "S" | "A" | "B" | "C";
  specialty: string;
  atkBase: number;
  secondaryStat: string;
  effectEs: string;
  recommendedFor?: string[];
}

export interface BetaDiffRecord {
  id: string;
  entityName: string;
  field: string;
  oldValue: string;
  newValue: string;
  versionFrom: string;
  versionTo: string;
  severity?: "info" | "warning" | "breaking";
}
