"use client";

import { useQuery } from "@tanstack/react-query";
import { BarChart3, TrendingUp, Eye, Star, Heart } from "lucide-react";
import { api } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { useTranslation } from "@/i18n/useTranslation";
import { Header } from "@/components/layout/Header";
import { BottomNav } from "@/components/layout/BottomNav";
import { formatRating } from "@/lib/utils";

function MiniBarChart({ data, valueKey }: { data: Record<string, unknown>[]; valueKey: string }) {
  if (!data?.length) return null;
  const max = Math.max(...data.map((d) => Number(d[valueKey]) || 0), 1);
  return (
    <div className="flex items-end gap-1 h-20">
      {data.slice(-14).map((d, i) => {
        const val = Number(d[valueKey]) || 0;
        const height = Math.round((val / max) * 100);
        return (
          <div key={i} className="flex-1 flex flex-col items-center gap-1">
            <div
              className="w-full bg-brand-500 rounded-sm transition-all"
              style={{ height: `${height}%`, minHeight: val > 0 ? "2px" : "0" }}
              title={`${String(d.date)}: ${val}`}
            />
          </div>
        );
      })}
    </div>
  );
}

export default function BusinessAnalyticsPage() {
  const { t } = useTranslation();
  const { isAuthenticated } = useAuthStore();

  const { data, isLoading } = useQuery({
    queryKey: ["business-analytics", 30],
    queryFn: () => api.getBusinessAnalytics(30),
    enabled: isAuthenticated,
  });

  const summary = data?.summary ?? {};
  const daily = data?.daily_stats ?? [];

  return (
    <main className="min-h-screen pb-20">
      <Header title={t("business.analytics")} showSearch={false} />

      <div className="px-4 py-5 space-y-5">
        {/* Summary cards */}
        <div className="grid grid-cols-2 gap-3">
          {[
            { icon: <Eye size={16} />, label: t("business.total_views"), value: summary.total_views ?? 0 },
            { icon: <Star size={16} />, label: t("business.avg_rating"), value: formatRating(summary.avg_rating ?? 0) },
            { icon: <Heart size={16} />, label: t("business.total_favorites"), value: summary.total_favorites ?? 0 },
            { icon: <BarChart3 size={16} />, label: t("business.total_reviews"), value: summary.total_reviews ?? 0 },
          ].map(({ icon, label, value }) => (
            <div key={label} className="card p-4">
              <div className="text-brand-500 mb-2">{icon}</div>
              <p className="text-2xl font-black text-slate-900 dark:text-white">{value}</p>
              <p className="text-xs text-slate-500 mt-0.5">{label}</p>
            </div>
          ))}
        </div>

        {/* Views chart */}
        {daily.length > 0 && (
          <div className="card p-4">
            <h3 className="font-semibold text-sm text-slate-700 dark:text-slate-300 mb-3 flex items-center gap-2">
              <TrendingUp size={16} className="text-brand-500" /> Views (last 14 days)
            </h3>
            <MiniBarChart data={daily} valueKey="views" />
            <div className="flex justify-between mt-1 text-[10px] text-slate-400">
              {daily.slice(-14).filter((_, i) => i % 7 === 0).map((d, i) => (
                <span key={i}>{String(d.date).slice(5)}</span>
              ))}
            </div>
          </div>
        )}

        {/* Reviews chart */}
        {daily.length > 0 && (
          <div className="card p-4">
            <h3 className="font-semibold text-sm text-slate-700 dark:text-slate-300 mb-3 flex items-center gap-2">
              <Star size={16} className="text-brand-500" /> Reviews (last 14 days)
            </h3>
            <MiniBarChart data={daily} valueKey="reviews_added" />
          </div>
        )}

        {/* Per-place table */}
        {data?.places?.length > 0 && (
          <div className="card overflow-hidden">
            <div className="px-4 pt-4 pb-2">
              <h3 className="font-semibold text-sm text-slate-700 dark:text-slate-300">Per Place</h3>
            </div>
            <div className="divide-y divide-slate-100 dark:divide-slate-800">
              {data.places.map((place: Record<string, unknown>) => (
                <div key={place.id as number} className="px-4 py-3 flex items-center gap-3">
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-slate-800 dark:text-white truncate">{place.name as string}</p>
                  </div>
                  <div className="flex gap-4 text-xs text-slate-500 flex-shrink-0">
                    <span className="flex items-center gap-1"><Eye size={11} />{place.view_count as number}</span>
                    <span className="flex items-center gap-1"><Star size={11} className="text-amber-400" />{formatRating(place.rating as string)}</span>
                    <span className="flex items-center gap-1"><Heart size={11} />{place.favorite_count as number}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      <BottomNav />
    </main>
  );
}
