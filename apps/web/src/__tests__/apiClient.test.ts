import { describe, it, expect, vi, afterEach } from "vitest";
import { apiClient, ApiClientError } from "../lib/apiClient";

const mockFetch = (res: Partial<Response>) =>
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(res));

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("apiClient.get", () => {
  it("returns parsed JSON and calls the /api/v1 path", async () => {
    mockFetch({ ok: true, json: async () => ({ symbol: "AAPL" }) });
    await expect(apiClient.get("/quote/AAPL")).resolves.toEqual({ symbol: "AAPL" });
    expect(vi.mocked(fetch).mock.calls[0][0]).toBe("/api/v1/quote/AAPL");
  });

  it("throws ApiClientError with the server error code", async () => {
    mockFetch({
      ok: false,
      status: 404,
      json: async () => ({ error: { code: "SYMBOL_NOT_FOUND", message: "nope" } }),
    });
    await expect(apiClient.get("/quote/ZZZ")).rejects.toMatchObject({
      code: "SYMBOL_NOT_FOUND",
      message: "nope",
      status: 404,
    });
  });

  it("falls back to UNKNOWN_ERROR when the body is not JSON", async () => {
    mockFetch({
      ok: false,
      status: 502,
      json: async () => {
        throw new Error("bad json");
      },
    });
    const err = (await apiClient.get("/x").catch((e) => e)) as ApiClientError;
    expect(err).toBeInstanceOf(ApiClientError);
    expect(err.code).toBe("UNKNOWN_ERROR");
    expect(err.message).toBe("Request failed: 502");
  });
});
