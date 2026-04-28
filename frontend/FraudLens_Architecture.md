# FraudLens_Sys Architecture & Implementation Overview

## 1. Project Purpose
The FraudLens_Sys application serves as a real-time, interactive command center for fraud analysts. It is designed to visualize complex transaction networks, track danger indices, and allow rapid triaging of high-risk anomalies (e.g., money laundering, account takeovers, and cross-border structuring) using a specialized brutalist, high-contrast user interface.

## 2. Directory & File Structure

### `/src/components/dashboard`
This directory contains the primary feature modules of the application.
- **`Charts.tsx`**: Responsible for rendering the Scenario Density breakdown and Risk Timeline. We implemented an interactive `echarts` horizontal bar chart and `recharts` timeline graph to dynamically display threat activity over time.
- **`GuidelinesView.tsx`**: A knowledge base interface containing Standard Operating Procedures (SOPs) for fraud analysts, including AML escalation rules, alongside a functional system feedback submission form.
- **`InvestigationPanel.tsx`**: The core action matrix. When an analyst clicks an anomaly, this panel displays the AI-generated narrative report and allows the user to execute direct commands (e.g., Freeze Account, Block IP).
- **`TransactionalView.tsx`**: A dedicated "Analytics Mode" providing a 3D WebGL flow topography of daily/weekly debits versus credits, paired with dynamic case resolution velocity graphs (Solved vs Pending).
- **`TransactionFeed.tsx`**: A continuously scrolling, real-time ledger of all raw transaction events.
- **`Visualizer.tsx`**: The interactive node-link graph mapping the relationships between suspect accounts, devices, and transactions.

### `/src/components/ui`
Contains reusable, foundational design components.
- **`AnomalyItem.tsx`**: Small, aggressively-styled badges for high-risk alerts that appear in the live feed.
- **`StatCard.tsx`**: High-contrast brutalist metric cards used to display the overall Network Integrity and Exposure totals.

### `/src/hooks`
- **`useDashboardData.ts`**: The central state management engine. It handles data fetching and maintains the `localReportsCache`. Critically, this hook runs a `setInterval` loop to process live events, inject anomalies, trigger `sonner` toast notifications, and update the global risk index.

### `/src/lib`
- **`local-store.ts`**: The offline-first data layer. It provides the initial state vectors for the dashboard and houses the `processLiveEvent()` function, which acts as a robust synthetic event stream to simulate real-time backend traffic.
- **`types.ts`**: TypeScript definitions enforcing strict data schemas across the application.
- **`utils.ts`**: Helper functions, primarily `cn()` for merging Tailwind CSS classes conditionally.

### `/src/App.tsx`
The primary application shell. It orchestrates the routing (via conditional rendering of the `activeTab` state), houses the top and bottom navigation bars, and manages the global application layout. It also contains the **Dashboard Configuration** panel where analysts can set custom legal/illegal Risk Thresholds.

## 3. Implementation Highlights
- **Real-Time Responsiveness**: By coupling the `useDashboardData` hook with React's `useTransition`, the UI remains smooth and responsive even when processing dense visual trees or high-frequency event streams.
- **Brutalist Design Language**: The UI deliberately avoids standard, soft aesthetics in favor of sharp borders, massive typography, high-contrast neon accents (`#00FF66`, `#ff4d4f`), and monospace fonts to ensure critical data is immediately legible.
- **Interactive Visualizations**: The integration of `echarts-gl` provides high-performance WebGL 3D data plotting, allowing analysts to spatially comprehend cash flows, while dynamic Recharts visualizations track timeline deltas.
