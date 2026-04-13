import type { DriftBand } from "./domain";

export type MonitoringMode = "monitor" | "pre_earnings" | "live_earnings";

export type WatchlistEntry = {
  companyId: string;
  ticker: string;
  name: string;
  sector: string;
  monitoringMode: MonitoringMode;
  latestNarrative: string;
  lastSignalAt: string;
  alertCount: number;
  driftBand: DriftBand;
  isPinned: boolean;
};

