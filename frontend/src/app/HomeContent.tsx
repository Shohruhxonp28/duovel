"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { api } from "@/lib/api";
import { useTranslation } from "@/i18n/useTranslation";
import { useAuthStore } from "@/store/authStore";
import { SearchBar } from "@/components/search/SearchBar";
import { PlaceCard } from "@/components/place/PlaceCard";
import type { Category, PlaceListItem } from "@/types";

function SectionHeader({ title, href }: { title: string; href: string }) {
  const { t } = useTranslation();
  return (
    <div className="flex items-center justify-between px-4 mb-3">
      <h2 className="text-base font-bold text-slate-900 dark:text-white">{title}</h2>
      <Link href={href} className="text-xs text-brand-600 dark:text-brand-400 flex items-center gap-0.5 font-medium">
        {t("common.view_all")} <ChevronRight size={14} />
      </Link>
    </div>
  );
}

function CategoryChip({ cat }: { cat: Category }) {
  return (
    <Link
      href={`/search?category=${cat.slug}`}
      className="flex flex-col items-center gap-1.5 flex-shrink-0"
    >
      <div
        className="w-14 h-14 rounded-2xl flex items-center justify-center text-2xl shadow-sm"
        style={{ backgroundColor: cat.color + "20", border: `1.5px solid ${cat.color}30` }}
      >
        {cat.icon || "📍"}
      </div>
      <span className="text-[11px] font-medium text-slate-600 dark:text-slate-400 text-center w-16 leading-tight line-clamp-2">
        {cat.localized_name}
      </span>
    </Link>
  );
}

export function HomeContent() {
  const { t } = useTranslation();
  const { user, isAuthenticated } = useAuthStore();

  const { data: categories } = useQuery({
    queryKey: ["categories"],
    queryFn: api.getCategories,
    staleTime: 1000 * 60 * 15,
  });

  const { data: featured } = useQuery({
    queryKey: ["places", "featured"],
    queryFn: api.getFeaturedPlaces,
  });

  const { data: trending } = useQuery({
    queryKey: ["places", "trending"],
    queryFn: api.getTrendingPlaces,
  });

  const featuredList: PlaceListItem[] = Array.isArray(featured) ? featured : [];
  const trendingList: PlaceListItem[] = Array.isArray(trending) ? trending : [];
  const categoryList: Category[] = categories?.results ?? [];

  return (
    <div className="space-y-6 pb-4">
      {/* Hero */}
      <div className="bg-gradient-to-br from-brand-500 to-brand-700 px-4 pt-6 pb-8 text-white">
        {isAuthenticated && user && (
          <p className="text-brand-100 text-sm mb-1">{t("auth.greeting", { name: user.first_name || user.display_name })}</p>
        )}
        <h1 className="text-2xl font-black mb-4 leading-tight">{t("home.tagline")}</h1>
        <SearchBar className="bg-white rounded-xl shadow-md" />
      </div>

      {/* Categories */}
      {categoryList.length > 0 && (
        <section>
          <SectionHeader title={t("home.categories")} href="/categories" />
          <div className="flex gap-3 overflow-x-auto no-scrollbar px-4 pb-1">
            {categoryList.map((cat) => (
              <CategoryChip key={cat.id} cat={cat} />
            ))}
          </div>
        </section>
      )}

      {/* Featured */}
      {featuredList.length > 0 && (
        <section>
          <SectionHeader title={t("home.featured")} href="/search?featured=true" />
          <div className="flex gap-3 overflow-x-auto no-scrollbar px-4 pb-1">
            {featuredList.slice(0, 8).map((place) => (
              <PlaceCard key={place.id} place={place} className="w-44 flex-shrink-0" />
            ))}
          </div>
        </section>
      )}

      {/* Trending */}
      {trendingList.length > 0 && (
        <section>
          <SectionHeader title={t("home.trending")} href="/search?sort=-view_count" />
          <div className="px-4 space-y-3">
            {trendingList.slice(0, 5).map((place) => (
              <PlaceCard key={place.id} place={place} variant="horizontal" />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
