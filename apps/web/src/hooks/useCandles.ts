import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/apiClient";
import type { CandlesResponse, RangeKey } from "@stockpred/types";

export function useCandles(symbol: string, range: RangeKey = "1M") {
  return useQuery({
    queryKey: ["candles", symbol, range],
    queryFn: () =>
      apiClient.get<CandlesResponse>(`/candles/${encodeURIComponent(symbol)}?range=${range}`),
    staleTime: 60_000,
    enabled: !!symbol,
  });
}
