import { vi } from "vitest";
vi.spyOn(console, "warn").mockImplementation(() => {});
import { describe, it, expect, beforeEach } from "vitest";
import { useWatchlistStore, useUIStore } from "../store";

const item = { symbol: "AAPL", name: "Apple Inc." } as never;

// persist has no localStorage in node; in-memory state is what we test
beforeEach(() => {
  useWatchlistStore.setState({ items: [] });
});

describe("watchlist store", () => {
  it("adds an item and reports has()", () => {
    useWatchlistStore.getState().add(item);
    expect(useWatchlistStore.getState().has("AAPL")).toBe(true);
  });
  it("does not add duplicates", () => {
    const s = useWatchlistStore.getState();
    s.add(item);
    s.add(item);
    expect(useWatchlistStore.getState().items).toHaveLength(1);
  });
  it("removes an item", () => {
    useWatchlistStore.getState().add(item);
    useWatchlistStore.getState().remove("AAPL");
    expect(useWatchlistStore.getState().items).toHaveLength(0);
  });
});

describe("ui store", () => {
  it("defaults to 7d and updates the horizon", () => {
    expect(useUIStore.getState().forecastHorizon).toBe(7);
    useUIStore.getState().setForecastHorizon(30);
    expect(useUIStore.getState().forecastHorizon).toBe(30);
  });
});
