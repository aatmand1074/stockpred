import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/apiClient";
import type { Forecast, ForecastHorizon } from "@stockpred/types";

export function useForecast(symbol: string, horizon: ForecastHorizon = 7) {
  return useQuery({
    queryKey: ["forecast", symbol, horizon],
    queryFn: () =>
      apiClient.get<Forecast>(`/forecast/${encodeURIComponent(symbol)}?horizon=${horizon}`),
    staleTime: 300_000,
    enabled: !!symbol,
  });
}
