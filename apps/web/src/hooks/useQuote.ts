import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/apiClient";
import type { Quote } from "@stockpred/types";

export function useQuote(symbol: string) {
  return useQuery({
    queryKey: ["quote", symbol],
    queryFn: () => apiClient.get<Quote>(`/quotes/${encodeURIComponent(symbol)}`),
    staleTime: 60_000,
    enabled: !!symbol,
  });
}
