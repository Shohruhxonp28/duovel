import { Suspense } from "react";
import { Header } from "@/components/layout/Header";
import { BottomNav } from "@/components/layout/BottomNav";
import { HomeContent } from "./HomeContent";

export default function HomePage() {
  return (
    <main className="min-h-screen pb-20">
      <Header />
      <Suspense fallback={<div className="p-4 text-center text-slate-500">Loading...</div>}>
        <HomeContent />
      </Suspense>
      <BottomNav />
    </main>
  );
}
