import Link from "next/link";

export default function NotFound() {
  return (
    <div className="max-w-7xl mx-auto px-4 py-16 text-center">
      <h2 className="text-2xl font-bold mb-4">Page Not Found</h2>
      <p className="text-muted mb-6">The page you are looking for does not exist.</p>
      <Link href="/" className="text-accent hover:underline">
        Return to Dashboard
      </Link>
    </div>
  );
}
