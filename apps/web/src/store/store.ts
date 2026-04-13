import { configureStore, createSlice, PayloadAction } from "@reduxjs/toolkit";

import { watchlistReducer } from "@/src/features/watchlist/store/watchlist-slice";

type AppShellState = {
  lastHealthCheck: string | null;
};

const initialState: AppShellState = {
  lastHealthCheck: null,
};

const appShellSlice = createSlice({
  name: "appShell",
  initialState,
  reducers: {
    setLastHealthCheck(state, action: PayloadAction<string>) {
      state.lastHealthCheck = action.payload;
    },
  },
});

export const { setLastHealthCheck } = appShellSlice.actions;

export const store = configureStore({
  reducer: {
    appShell: appShellSlice.reducer,
    watchlist: watchlistReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
