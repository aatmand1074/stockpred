import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { WatchlistItem, ForecastHorizon } from "@stockpred/types";
import { apiClient } from "../lib/apiClient";

// ─── Auth ─────────────────────────────────────────────────────────────────────

interface AuthState {
  token: string | null;
  email: string | null;
  setAuth: (token: string, email: string) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      email: null,
      setAuth: (token, email) => set({ token, email }),
      logout: () => set({ token: null, email: null }),
    }),
    { name: "stockpred-auth" }
  )
);

// Fire-and-forget mirror to the server; the local list stays the source of truth for the UI.
function syncToServer(method: "PUT" | "DELETE", item: Pick<WatchlistItem, "symbol"> & Partial<WatchlistItem>) {
  const token = useAuthStore.getState().token;
  if (!token) return;
  const path = `/watchlist/${encodeURIComponent(item.symbol)}`;
  apiClient.authed(method, path, token, method === "PUT" ? item : undefined).catch((e) => {
    if (e?.status === 401) useAuthStore.getState().logout();
  });
}

// ─── Watchlist ────────────────────────────────────────────────────────────────

interface WatchlistState {
  items: WatchlistItem[];
  add: (item: WatchlistItem) => void;
  remove: (symbol: string) => void;
  has: (symbol: string) => boolean;
  /** After login: upload local-only items, then adopt the merged server list. */
  pullFromServer: (token: string) => Promise<void>;
}

export const useWatchlistStore = create<WatchlistState>()(
  persist(
    (set, get) => ({
      items: [],
      add: (item) => {
        if (get().has(item.symbol)) return;
        set((s) => ({ items: [...s.items, item] }));
        syncToServer("PUT", item);
      },
      remove: (symbol) => {
        set((s) => ({ items: s.items.filter((i) => i.symbol !== symbol) }));
        syncToServer("DELETE", { symbol });
      },
      has: (symbol) => get().items.some((i) => i.symbol === symbol),
      pullFromServer: async (token) => {
        const remote = await apiClient.authed<WatchlistItem[]>("GET", "/watchlist", token);
        const missing = get().items.filter((i) => !remote.some((r) => r.symbol === i.symbol));
        await Promise.all(missing.map((i) => apiClient.authed("PUT", `/watchlist/${encodeURIComponent(i.symbol)}`, token, i)));
        set({ items: [...remote, ...missing] });
      },
    }),
    { name: "stockpred-watchlist" }
  )
);

// ─── UI State ─────────────────────────────────────────────────────────────────

interface UIState {
  forecastHorizon: ForecastHorizon;
  setForecastHorizon: (h: ForecastHorizon) => void;
}

export const useUIStore = create<UIState>()((set) => ({
  forecastHorizon: 7,
  setForecastHorizon: (forecastHorizon) => set({ forecastHorizon }),
}));
