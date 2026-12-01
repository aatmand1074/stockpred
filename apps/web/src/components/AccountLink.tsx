"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { useAuthStore } from "@/store";

export function AccountLink() {
  const { email, logout } = useAuthStore();
  // persisted state only exists on the client; avoid a hydration mismatch
  const [mounted, setMounted] = useState(false);
  useEffect(() => setMounted(true), []);
  if (!mounted) return null;

  return email ? (
    <span className="flex items-center gap-2 text-xs text-muted flex-shrink-0">
      <span className="hidden md:inline">{email}</span>
      <button onClick={logout} className="hover:text-accent">
        Log out
      </button>
    </span>
  ) : (
    <Link href="/login" className="text-xs text-muted hover:text-accent flex-shrink-0">
      Log in
    </Link>
  );
}
