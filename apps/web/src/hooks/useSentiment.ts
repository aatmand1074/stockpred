import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/apiClient";
import type { SentimentSummary } from "@stockpred/types";

export function useSentiment(symbol: string) {
  return useQuery({
    queryKey: ["sentiment", symbol],
    queryFn: () =>
      apiClient.get<SentimentSummary>(`/sentiment/${encodeURIComponent(symbol)}`),
    staleTime: 300_000,
    enabled: !!symbol,
  });
}
