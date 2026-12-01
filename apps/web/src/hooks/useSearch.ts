import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/apiClient";
import type { SearchResponse } from "@stockpred/types";

export function useSearch(query: string) {
  return useQuery({
    queryKey: ["search", query],
    queryFn: () =>
      apiClient.get<SearchResponse>(`/search?q=${encodeURIComponent(query)}&limit=10`),
    staleTime: 30_000,
    enabled: query.length >= 2,
  });
}
