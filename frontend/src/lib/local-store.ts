import type { DashboardResponse, InvestigationResponse, TransactionFeedItem, DashboardNode, AlertSummary } from "./types";

export const localDashboardState: DashboardResponse = {
  summary: {
    total_transactions: 4821,
    active_alerts: 3,
    connected_devices: 164,
    average_risk: 0.29,
    high_risk_transactions: 14,
    cross_border_transactions: 422,
    total_exposure_usd: 18450233.48,
  },
  updated_at: new Date().toISOString(),
  nodes: [
    {
      id: "txn-00000017",
      graph_id: 17,
      label: "txn-00000017",
      entity_type: "Transaction",
      risk_score: 0.94,
      alert_id: "alert-txn-00000017",
      details: {
        amount: 18450.33,
        channel: "instant_pay",
        payment_rail: "rtp",
        scenario: "mule_ring_layering",
        geo_city: "Dubai",
        merchant_name: "ChainBlocks",
      },
    },
    {
      id: "acct-mule-a",
      graph_id: 101,
      label: "acct-mule-a",
      entity_type: "Account",
      risk_score: 0.88,
      details: { account_age_hours: 8.5, available_balance: 9450.44 },
    },
    {
      id: "acct-mule-b",
      graph_id: 102,
      label: "acct-mule-b",
      entity_type: "Account",
      risk_score: 0.84,
      details: { account_age_hours: 11.2, recipient_created_hours: 5.1 },
    },
    {
      id: "device-ring-01",
      graph_id: 203,
      label: "device-ring-01",
      entity_type: "Device",
      risk_score: 0.21,
      details: { shared_device_count: 5, device_trust_score: 0.12 },
    },
    {
      id: "198.51.100.14",
      graph_id: 204,
      label: "198.51.100.14",
      entity_type: "IP",
      risk_score: 0.18,
      details: { shared_ip_count: 4 },
    },
    {
      id: "bank-desert",
      graph_id: 410,
      label: "Desert Capital",
      entity_type: "Bank",
      risk_score: 0.02,
      details: { country: "AE" },
    },
  ],
  links: [
    { source: 17, target: 101, relationship: "ORIGIN_ACCOUNT", weight: 18450, risk_score: 0.94 },
    { source: 17, target: 102, relationship: "DESTINATION_ACCOUNT", weight: 18450, risk_score: 0.94 },
    { source: 101, target: 102, relationship: "TRANSFERS_TO", weight: 18450, risk_score: 0.94 },
    { source: 101, target: 203, relationship: "USES_DEVICE", weight: 1, risk_score: 0.7 },
    { source: 101, target: 204, relationship: "USES_IP", weight: 1, risk_score: 0.72 },
    { source: 102, target: 410, relationship: "HELD_AT", weight: 1, risk_score: 0.1 },
  ],
  alerts: [
    {
      id: "alert-txn-00000017",
      transaction_id: "txn-00000017",
      scenario: "mule_ring_layering",
      source_account_id: "acct-mule-a",
      destination_account_id: "acct-mule-b",
      risk_score: 0.94,
      status: "open",
      updated_at: new Date().toISOString(),
    },
    {
      id: "alert-txn-00000037",
      transaction_id: "txn-00000037",
      scenario: "account_takeover_cashout",
      source_account_id: "acct-user-0077",
      destination_account_id: "acct-cashout-001",
      risk_score: 0.97,
      status: "open",
      updated_at: new Date().toISOString(),
    },
  ],
  transactions: [
    {
      transaction_id: "txn-00000017",
      event_ts: new Date().toISOString(),
      amount: 18450.33,
      currency: "USD",
      source_account_id: "acct-mule-a",
      destination_account_id: "acct-mule-b",
      source_bank_name: "Northstar Bank",
      destination_bank_name: "Desert Capital",
      merchant_name: "ChainBlocks",
      merchant_category: "crypto",
      channel: "instant_pay",
      payment_rail: "rtp",
      scenario: "mule_ring_layering",
      risk_score: 0.94,
      risk_bucket: "high",
      status: "under_review",
      is_cross_border: true,
      alert_id: "alert-txn-00000017",
    },
    {
      transaction_id: "txn-00000037",
      event_ts: new Date().toISOString(),
      amount: 12600.18,
      currency: "USD",
      source_account_id: "acct-user-0077",
      destination_account_id: "acct-cashout-001",
      source_bank_name: "Aperture Credit",
      destination_bank_name: "Desert Capital",
      merchant_name: "Cashout Transfer",
      merchant_category: "p2p_cashout",
      channel: "mobile_app",
      payment_rail: "rtp",
      scenario: "account_takeover_cashout",
      risk_score: 0.97,
      risk_bucket: "high",
      status: "under_review",
      is_cross_border: true,
      alert_id: "alert-txn-00000037",
    },
    {
      transaction_id: "txn-00000023",
      event_ts: new Date().toISOString(),
      amount: 9940.12,
      currency: "USD",
      source_account_id: "acct-0123",
      destination_account_id: "acct-smurf-011",
      source_bank_name: "Orbit Commercial",
      destination_bank_name: "Desert Capital",
      merchant_name: "External Beneficiary",
      merchant_category: "consulting",
      channel: "wire",
      payment_rail: "swift",
      scenario: "structuring_smurfing",
      risk_score: 0.81,
      risk_bucket: "normal",
      status: "clear",
      is_cross_border: true,
    },
    {
      transaction_id: "txn-00000011",
      event_ts: new Date().toISOString(),
      amount: 2450.22,
      currency: "USD",
      source_account_id: "acct-0049",
      destination_account_id: "acct-foreign-0088",
      source_bank_name: "Northstar Bank",
      destination_bank_name: "Meridian Finance",
      merchant_name: "Cross Border Transfer",
      merchant_category: "family_support",
      channel: "mobile_app",
      payment_rail: "swift",
      scenario: "cross_border_remittance",
      risk_score: 0.34,
      risk_bucket: "normal",
      status: "clear",
      is_cross_border: true,
    },
  ],
  scenario_mix: [
    { scenario: "retail_purchase", transaction_count: 3612, flagged_count: 0 },
    { scenario: "cross_border_remittance", transaction_count: 422, flagged_count: 3 },
    { scenario: "salary_credit", transaction_count: 314, flagged_count: 0 },
    { scenario: "mule_ring_layering", transaction_count: 18, flagged_count: 18 },
    { scenario: "account_takeover_cashout", transaction_count: 9, flagged_count: 9 },
    { scenario: "structuring_smurfing", transaction_count: 13, flagged_count: 7 },
  ],
};

export const localReportsCache: Record<string, InvestigationResponse> = {
  "alert-txn-00000017": {
    alert_id: "alert-txn-00000017",
    transaction_id: "txn-00000017",
    risk_score: 0.94,
    status: "open",
    report:
      "The transaction sits inside a tight two-hop ring of recently created accounts that reuse the same device and IP infrastructure. Funds move rapidly from one mule account to another with unusually high velocity and no established payment history, which is consistent with layering behavior before cash-out.",
    evidence:
      '{"shared_artifacts":["device-ring-01","198.51.100.14"],"paths":[["acct-mule-a","acct-mule-b"]]}',
    risk_factors: [
      "transaction velocity exceeds the normal behavioral envelope",
      "shared infrastructure links the transaction to other accounts",
      "beneficiary account is newly created",
      "cross-border movement increases money-laundering exposure",
    ],
    transaction_details: {
      amount: 18450.33,
      payment_rail: "rtp",
      scenario: "mule_ring_layering",
      source_account_id: "acct-mule-a",
      destination_account_id: "acct-mule-b",
    },
    related_entities: [
      { id: "acct-mule-a", labels: ["Account"], props: { account_age_hours: 8.5 } },
      { id: "acct-mule-b", labels: ["Account"], props: { account_age_hours: 11.2 } },
      { id: "device-ring-01", labels: ["Device"], props: { shared_device_count: 5 } },
    ],
    updated_at: new Date().toISOString(),
  },
  "alert-txn-00000037": {
    alert_id: "alert-txn-00000037",
    transaction_id: "txn-00000037",
    risk_score: 0.97,
    status: "open",
    report:
      "This transfer resembles an account takeover cash-out. The source account belongs to an established customer, but the session pivots to a low-trust device, impossible-travel geography, multiple failed logins, and a newly created beneficiary account that immediately receives high-value outbound funds.",
    evidence: '{"signals":["failed_logins","device_trust","remote_geo"],"paths":[["acct-user-0077","acct-cashout-001"]]}',
    risk_factors: [
      "device trust score is materially degraded",
      "login geography indicates impossible travel or remote takeover",
      "multiple failed logins preceded the transfer",
      "transfer size consumes an unusually high share of available balance",
    ],
    transaction_details: {
      amount: 12600.18,
      payment_rail: "rtp",
      scenario: "account_takeover_cashout",
      source_account_id: "acct-user-0077",
      destination_account_id: "acct-cashout-001",
    },
    related_entities: [
      { id: "acct-user-0077", labels: ["Account"], props: { account_age_hours: 7200 } },
      { id: "device-ato-09", labels: ["Device"], props: { device_trust_score: 0.09 } },
      { id: "198.51.100.88", labels: ["IP"], props: { shared_ip_count: 5 } },
    ],
    updated_at: new Date().toISOString(),
  },
};

export function processLiveEvent(): { transaction: TransactionFeedItem, node: DashboardNode, report?: InvestigationResponse, alert?: AlertSummary } {
  const isHighRisk = Math.random() > 0.85;
  const scenarios = ["retail_purchase", "salary_credit", "mule_ring_layering", "account_takeover_cashout", "cross_border_remittance", "structuring_smurfing"];
  const scenario = isHighRisk ? scenarios[Math.floor(Math.random() * 4) + 2] : scenarios[Math.floor(Math.random() * 2)];
  
  const id = `txn-${Math.floor(Math.random() * 10000000).toString().padStart(8, '0')}`;
  const amount = parseFloat((Math.random() * (isHighRisk ? 50000 : 2000)).toFixed(2));
  const risk_score = isHighRisk ? 0.85 + (Math.random() * 0.14) : Math.random() * 0.4;
  const source_account = `acct-${Math.floor(Math.random() * 9999).toString().padStart(4, '0')}`;
  const dest_account = `acct-${Math.floor(Math.random() * 9999).toString().padStart(4, '0')}`;

  const transaction: TransactionFeedItem = {
    transaction_id: id,
    event_ts: new Date().toISOString(),
    amount,
    currency: "USD",
    source_account_id: source_account,
    destination_account_id: dest_account,
    merchant_category: isHighRisk ? "crypto" : "retail",
    channel: "instant_pay",
    payment_rail: isHighRisk ? "rtp" : "ach",
    scenario,
    risk_score,
    risk_bucket: isHighRisk ? "high" : "normal",
    status: isHighRisk ? "under_review" : "clear",
    is_cross_border: Math.random() > 0.8,
    alert_id: isHighRisk ? `alert-${id}` : null,
  };

  const node: DashboardNode = {
    id,
    graph_id: Math.floor(Math.random() * 10000),
    label: id,
    entity_type: "Transaction",
    risk_score,
    alert_id: transaction.alert_id,
    details: { amount, scenario, payment_rail: transaction.payment_rail },
  };

  let report: InvestigationResponse | undefined;
  let alert: AlertSummary | undefined;

  if (isHighRisk) {
    alert = {
      id: `alert-${id}`,
      transaction_id: id,
      scenario,
      source_account_id: source_account,
      destination_account_id: dest_account,
      risk_score,
      status: "open",
      updated_at: new Date().toISOString(),
    };

    report = {
      alert_id: alert.id,
      transaction_id: id,
      risk_score,
      status: "open",
      report: `This transfer resembles an anomaly. A newly created beneficiary account (${dest_account}) immediately receives high-value outbound funds from ${source_account}.`,
      risk_factors: [
        "transfer size consumes an unusually high share of available balance",
        "beneficiary account is newly created",
      ],
      transaction_details: { amount, payment_rail: transaction.payment_rail, scenario, source_account_id: source_account, destination_account_id: dest_account },
      related_entities: [
        { id: source_account, labels: ["Account"], props: { account_age_hours: 12 } },
        { id: dest_account, labels: ["Account"], props: { account_age_hours: 2 } },
      ],
      updated_at: new Date().toISOString(),
    };
  }

  return { transaction, node, report, alert };
}
