import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/apiClient";
import type { IndicatorsResponse, IndicatorSeries } from "@stockpred/types";

export function useIndicators(symbol: string): { data: IndicatorSeries[] | undefined; isLoading: boolean; error: unknown } {
  const q = useQuery({
    queryKey: ["indicators", symbol],
    queryFn: () =>
      apiClient.get<IndicatorsResponse>(`/indicators/${encodeURIComponent(symbol)}`),
    staleTime: 60_000,
    enabled: !!symbol,
  });
  return { data: q.data?.series, isLoading: q.isLoading, error: q.error };
}
