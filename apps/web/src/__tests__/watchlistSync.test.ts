import { afterEach, describe, expect, it, vi } from "vitest";
import { useAuthStore, useWatchlistStore } from "../store";

const item = { symbol: "AAPL", name: "Apple", exchange: "NASDAQ", currency: "USD", addedAt: "", price: 1, changePercent: 0, sparkline: [] } as const;

afterEach(() => {
  vi.restoreAllMocks();
  useAuthStore.setState({ token: null, email: null });
  useWatchlistStore.setState({ items: [] });
});

describe("watchlist server sync", () => {
  it("does not call the server when logged out", () => {
    const fetchMock = vi.spyOn(globalThis, "fetch");
    useWatchlistStore.getState().add({ ...item });
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("PUTs with a bearer token when logged in", () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue(new Response(null, { status: 204 }));
    useAuthStore.setState({ token: "t0k", email: "a@b.co" });
    useWatchlistStore.getState().add({ ...item });
    const [url, init] = fetchMock.mock.calls[0];
    expect(String(url)).toContain("/watchlist/AAPL");
    expect(init?.method).toBe("PUT");
    expect((init?.headers as Record<string, string>).Authorization).toBe("Bearer t0k");
  });

  it("merges local-only items into the server list on login", async () => {
    useWatchlistStore.setState({ items: [{ ...item }] });
    const fetchMock = vi.spyOn(globalThis, "fetch").mockImplementation(async (_u, init) =>
      init?.method === "GET"
        ? new Response(JSON.stringify([{ ...item, symbol: "MSFT" }]), { status: 200 })
        : new Response(null, { status: 204 })
    );
    await useWatchlistStore.getState().pullFromServer("t0k");
    expect(useWatchlistStore.getState().items.map((i) => i.symbol)).toEqual(["MSFT", "AAPL"]);
    expect(fetchMock.mock.calls.some(([, i]) => i?.method === "PUT")).toBe(true);
  });
});
