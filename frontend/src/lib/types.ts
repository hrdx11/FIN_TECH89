export type DashboardNode = {
  id: string;
  graph_id: number;
  label: string;
  entity_type: string;
  risk_score: number;
  alert_id?: string | null;
  details: Record<string, unknown>;
};

export type DashboardLink = {
  source: number;
  target: number;
  relationship: string;
  weight: number;
  risk_score: number;
};

export type AlertSummary = {
  id: string;
  transaction_id: string;
  scenario: string;
  source_account_id?: string | null;
  destination_account_id?: string | null;
  risk_score: number;
  status: string;
  updated_at?: string | null;
};

export type ScenarioSummary = {
  scenario: string;
  transaction_count: number;
  flagged_count: number;
};

export type TransactionFeedItem = {
  transaction_id: string;
  event_ts: string;
  amount: number;
  currency: string;
  source_account_id: string;
  destination_account_id: string;
  source_bank_name?: string | null;
  destination_bank_name?: string | null;
  merchant_name?: string | null;
  merchant_category: string;
  channel: string;
  payment_rail: string;
  scenario: string;
  risk_score: number;
  risk_bucket: string;
  status: string;
  is_cross_border: boolean;
  alert_id?: string | null;
};

export type DashboardSummary = {
  total_transactions: number;
  active_alerts: number;
  connected_devices: number;
  average_risk: number;
  high_risk_transactions: number;
  cross_border_transactions: number;
  total_exposure_usd: number;
};

export type DashboardResponse = {
  summary: DashboardSummary;
  nodes: DashboardNode[];
  links: DashboardLink[];
  alerts: AlertSummary[];
  transactions: TransactionFeedItem[];
  scenario_mix: ScenarioSummary[];
  updated_at: string;
};

export type InvestigationResponse = {
  alert_id: string;
  transaction_id: string;
  risk_score: number;
  status: string;
  report: string;
  evidence?: string | null;
  risk_factors: string[];
  transaction_details: Record<string, unknown>;
  related_entities: Array<{
    id: string;
    labels: string[];
    props: Record<string, unknown>;
  }>;
  updated_at?: string | null;
};
