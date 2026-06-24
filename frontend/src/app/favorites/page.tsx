"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { Heart } from "lucide-react";
import { api } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { useTranslation } from "@/i18n/useTranslation";
import { Header } from "@/components/layout/Header";
import { BottomNav } from "@/components/layout/BottomNav";
import { PlaceCard } from "@/components/place/PlaceCard";
import type { Favorite } from "@/types";

export default function FavoritesPage() {
  const { t } = useTranslation();
  const { isAuthenticated } = useAuthStore();

  const { data, isLoading } = useQuery({
    queryKey: ["favorites"],
    queryFn: api.getFavorites,
    enabled: isAuthenticated,
  });

  const favorites: Favorite[] = data?.results ?? [];

  return (
    <main className="min-h-screen pb-20">
      <Header title={t("favorites.title")} showSearch={false} />

      {!isAuthenticated ? (
        <div className="flex flex-col items-center justify-center gap-5 py-20 px-8 text-center">
          <Heart size={48} className="text-slate-300 dark:text-slate-700" />
          <div>
            <p className="font-semibold text-slate-700 dark:text-slate-300 mb-1">{t("favorites.empty")}</p>
            <p className="text-sm text-slate-500">{t("auth.login_required")}</p>
          </div>
          <Link href="/" className="btn-primary">{t("favorites.explore")}</Link>
        </div>
      ) : isLoading ? (
        <div className="grid grid-cols-2 gap-3 p-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="card aspect-[3/4] animate-pulse bg-slate-100 dark:bg-slate-800 rounded-2xl" />
          ))}
        </div>
      ) : favorites.length === 0 ? (
        <div className="flex flex-col items-center justify-center gap-5 py-20 px-8 text-center">
          <Heart size={48} className="text-slate-300 dark:text-slate-700" />
          <p className="font-semibold text-slate-700 dark:text-slate-300">{t("favorites.empty")}</p>
          <Link href="/" className="btn-primary">{t("favorites.explore")}</Link>
        </div>
      ) : (
        <div className="p-4">
          <p className="text-sm text-slate-500 dark:text-slate-400 mb-4">{favorites.length} saved places</p>
          <div className="grid grid-cols-2 gap-3">
            {favorites.map((fav) => (
              <PlaceCard key={fav.id} place={fav.place} isFavorited={true} />
            ))}
          </div>
        </div>
      )}

      <BottomNav />
    </main>
  );
}
