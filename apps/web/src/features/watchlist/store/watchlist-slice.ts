import type { WatchlistEntry } from "@alphaextract/shared-types";

import { createSlice, type PayloadAction } from "@reduxjs/toolkit";

type WatchlistState = {
  items: WatchlistEntry[];
};

const seededWatchlist: WatchlistEntry[] = [
  {
    companyId: "company_nvda",
    ticker: "NVDA",
    name: "NVIDIA Corporation",
    sector: "Semiconductors",
    monitoringMode: "monitor",
    latestNarrative: "AI demand remains supply-constrained as packaging stays tight.",
    lastSignalAt: "2026-04-11T16:10:00Z",
    alertCount: 4,
    driftBand: "shifting",
    isPinned: true,
  },
  {
    companyId: "company_msft",
    ticker: "MSFT",
    name: "Microsoft Corporation",
    sector: "Platform Software",
    monitoringMode: "pre_earnings",
    latestNarrative: "Azure AI commentary is accelerating ahead of the quarter.",
    lastSignalAt: "2026-04-11T15:20:00Z",
    alertCount: 2,
    driftBand: "emerging",
    isPinned: false,
  },
  {
    companyId: "company_amd",
    ticker: "AMD",
    name: "Advanced Micro Devices",
    sector: "Semiconductors",
    monitoringMode: "monitor",
    latestNarrative: "Data center momentum is improving, but gross margin questions persist.",
    lastSignalAt: "2026-04-11T14:05:00Z",
    alertCount: 3,
    driftBand: "stable",
    isPinned: false,
  },
];

const initialState: WatchlistState = {
  items: seededWatchlist,
};

function sortWatchlist(items: WatchlistEntry[]): WatchlistEntry[] {
  return [...items].sort((left, right) => Number(right.isPinned) - Number(left.isPinned));
}

const watchlistSlice = createSlice({
  name: "watchlist",
  initialState,
  reducers: {
    togglePinned(state, action: PayloadAction<string>) {
      const target = state.items.find((item) => item.companyId === action.payload);

      if (!target) {
        return;
      }

      target.isPinned = !target.isPinned;
      state.items = sortWatchlist(state.items);
    },
  },
});

export const { togglePinned } = watchlistSlice.actions;
export const watchlistReducer = watchlistSlice.reducer;
