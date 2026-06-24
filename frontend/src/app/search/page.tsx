"use client";

import { useSearchParams, useRouter } from "next/navigation";
import { useState, useEffect, Suspense } from "react";
import { useQuery } from "@tanstack/react-query";
import { SlidersHorizontal, MapPin } from "lucide-react";
import { api } from "@/lib/api";
import { useTranslation } from "@/i18n/useTranslation";
import { BottomNav } from "@/components/layout/BottomNav";
import { SearchBar } from "@/components/search/SearchBar";
import { PlaceCard } from "@/components/place/PlaceCard";
import type { PaginatedResponse, PlaceListItem } from "@/types";
import { cn } from "@/lib/utils";

function SearchResults() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const { t } = useTranslation();

  const [query, setQuery] = useState(searchParams.get("q") || "");
  const [category, setCategory] = useState(searchParams.get("category") || "");
  const [city, setCity] = useState(searchParams.get("city") || "");
  const [ordering, setOrdering] = useState(searchParams.get("ordering") || "-rating");
  const [page, setPage] = useState(1);
  const [useLocation, setUseLocation] = useState(false);
  const [coords, setCoords] = useState<{ lat: number; lon: number } | null>(null);

  const { data: categories } = useQuery({
    queryKey: ["categories"],
    queryFn: api.getCategories,
    staleTime: 1000 * 60 * 15,
  });

  const { data, isLoading, isFetching } = useQuery<PaginatedResponse<PlaceListItem>>({
    queryKey: ["search", query, category, city, ordering, page, coords],
    queryFn: () =>
      api.searchPlaces({
        q: query || undefined,
        category: category || undefined,
        city: city || undefined,
        lat: coords?.lat,
        lon: coords?.lon,
        page,
      }),
    placeholderData: (prev) => prev,
  });

  const handleSearch = (q: string) => {
    setQuery(q);
    setPage(1);
    const params = new URLSearchParams({ q });
    if (category) params.set("category", category);
    router.push(`/search?${params.toString()}`);
  };

  const handleGetLocation = () => {
    navigator.geolocation?.getCurrentPosition(
      (pos) => {
        setCoords({ lat: pos.coords.latitude, lon: pos.coords.longitude });
        setUseLocation(true);
      },
      () => alert("Could not get location.")
    );
  };

  const places = data?.results ?? [];
  const totalPages = data?.total_pages ?? 1;

  return (
    <div className="space-y-4">
      {/* Search bar */}
      <div className="px-4 pt-4">
        <SearchBar defaultValue={query} onSearch={handleSearch} autoFocus={!query} />
      </div>

      {/* Filters strip */}
      <div className="flex gap-2 overflow-x-auto no-scrollbar px-4 pb-1">
        <button
          onClick={handleGetLocation}
          className={cn("badge flex items-center gap-1 flex-shrink-0 py-1.5 px-3",
            useLocation ? "badge-green" : "border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-400")}
        >
          <MapPin size={12} /> {t("search.nearby")}
        </button>

        {(categories?.results ?? []).slice(0, 6).map((cat: { slug: string; localized_name: string }) => (
          <button
            key={cat.slug}
            onClick={() => { setCategory(category === cat.slug ? "" : cat.slug); setPage(1); }}
            className={cn("badge flex-shrink-0 py-1.5 px-3",
              category === cat.slug ? "badge-brand" : "border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-400")}
          >
            {cat.localized_name}
          </button>
        ))}
      </div>

      {/* Sort */}
      <div className="flex items-center justify-between px-4">
        <p className="text-sm text-slate-500 dark:text-slate-400">
          {data ? `${data.count} places` : ""}
        </p>
        <select
          value={ordering}
          onChange={(e) => setOrdering(e.target.value)}
          className="text-sm border border-slate-200 dark:border-slate-700 rounded-lg px-2 py-1 bg-white dark:bg-slate-900"
        >
          <option value="-rating">{t("search.sort_rating")}</option>
          <option value="-created_at">{t("search.sort_newest")}</option>
          <option value="-view_count">{t("search.sort_popular")}</option>
        </select>
      </div>

      {/* Results */}
      {isLoading ? (
        <div className="grid grid-cols-2 gap-3 px-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="card aspect-[3/4] animate-pulse bg-slate-100 dark:bg-slate-800 rounded-2xl" />
          ))}
        </div>
      ) : places.length === 0 ? (
        <div className="text-center py-16 text-slate-400 px-4">
          <p className="text-4xl mb-3">🔍</p>
          <p className="font-medium">{t("search.no_results")}</p>
        </div>
      ) : (
        <div className="grid grid-cols-2 gap-3 px-4">
          {places.map((place) => (
            <PlaceCard key={place.id} place={place} />
          ))}
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex justify-center gap-2 px-4 pb-4">
          <button disabled={page <= 1} onClick={() => setPage((p) => p - 1)} className="btn-secondary px-3 py-1.5 text-sm">←</button>
          <span className="px-4 py-1.5 text-sm text-slate-600 dark:text-slate-400">{page} / {totalPages}</span>
          <button disabled={page >= totalPages} onClick={() => setPage((p) => p + 1)} className="btn-secondary px-3 py-1.5 text-sm">→</button>
        </div>
      )}
    </div>
  );
}

export default function SearchPage() {
  return (
    <main className="min-h-screen pb-20">
      <Suspense>
        <SearchResults />
      </Suspense>
      <BottomNav />
    </main>
  );
}
