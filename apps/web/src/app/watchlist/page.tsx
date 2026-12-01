import { WatchlistPanel } from "@/components/WatchlistPanel";

export default function WatchlistPage() {
  return (
    <div className="max-w-2xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold mb-6">My Watchlist</h1>
      <WatchlistPanel />
    </div>
  );
}
