import { watchlistReducer, togglePinned } from "@/src/features/watchlist/store/watchlist-slice";

describe("watchlist-slice", () => {
  it("hydrates the seeded watchlist state", () => {
    const state = watchlistReducer(undefined, { type: "unknown" });

    expect(state.items).toHaveLength(3);
    expect(state.items.map((item) => item.ticker)).toEqual(["NVDA", "MSFT", "AMD"]);
  });

  it("toggles the pinned state for a company card", () => {
    const initialState = watchlistReducer(undefined, { type: "unknown" });

    const nextState = watchlistReducer(initialState, togglePinned("company_msft"));

    expect(nextState.items.find((item) => item.companyId === "company_msft")?.isPinned).toBe(true);
  });
});
