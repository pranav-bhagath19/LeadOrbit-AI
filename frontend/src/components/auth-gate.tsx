"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { getToken, subscribe } from "@/lib/auth";
import { LayoutShell } from "@/components/navigation";
import LoginPage from "@/app/login/page";

export function AuthGate({ children }: { children: React.ReactNode }) {
  const [authed, setAuthed] = useState<boolean | null>(null);
  const router = useRouter();

  useEffect(() => {
    const check = () => setAuthed(!!getToken());
    check();
    const unsub = subscribe(() => {
      check();
      if (!getToken()) {
        void router.replace("/login");
      }
    });
    return () => unsub();
  }, [router]);

  if (authed === null) {
    return (
      <div className="flex h-screen items-center justify-center">
        <span className="animate-spin rounded-full h-8 w-8 border-b-2 border-[#3b63f3]" />
      </div>
    );
  }
  if (!authed) {
    return <LoginPage />;
  }
  return <LayoutShell>{children}</LayoutShell>;
}
