"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { BarChart3, MapPin, Star, Heart, Clock, Plus, Eye } from "lucide-react";
import { api } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { useTranslation } from "@/i18n/useTranslation";
import { Header } from "@/components/layout/Header";
import { BottomNav } from "@/components/layout/BottomNav";
import { formatRating } from "@/lib/utils";
import type { PlaceListItem } from "@/types";

function StatCard({ icon, label, value }: { icon: React.ReactNode; label: string; value: string | number }) {
  return (
    <div className="card p-4">
      <div className="flex items-center gap-2 mb-2 text-brand-500">{icon}</div>
      <p className="text-2xl font-black text-slate-900 dark:text-white">{value}</p>
      <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{label}</p>
    </div>
  );
}

export default function BusinessDashboardPage() {
  const { t } = useTranslation();
  const { user, isAuthenticated } = useAuthStore();

  const { data: analytics } = useQuery({
    queryKey: ["business-analytics"],
    queryFn: () => api.getBusinessAnalytics(30),
    enabled: isAuthenticated,
  });

  const { data: placesData } = useQuery({
    queryKey: ["my-places"],
    queryFn: api.getMyPlaces,
    enabled: isAuthenticated,
  });

  if (!isAuthenticated) {
    return (
      <main className="min-h-screen pb-20 flex items-center justify-center">
        <p className="text-slate-500">{t("auth.login_required")}</p>
      </main>
    );
  }

  const summary = analytics?.summary || {};
  const places: PlaceListItem[] = placesData?.results ?? [];
  const recentReviews = analytics?.recent_reviews ?? [];

  return (
    <main className="min-h-screen pb-20">
      <Header title={t("business.dashboard")} showSearch={false} />

      <div className="px-4 py-5 space-y-6">
        {/* Overview stats */}
        <div>
          <h2 className="font-bold text-sm text-slate-500 dark:text-slate-400 uppercase tracking-wide mb-3">{t("business.overview")}</h2>
          <div className="grid grid-cols-2 gap-3">
            <StatCard icon={<Eye size={16} />} label={t("business.total_views")} value={summary.total_views ?? 0} />
            <StatCard icon={<Star size={16} />} label={t("business.avg_rating")} value={formatRating(summary.avg_rating ?? 0)} />
            <StatCard icon={<Heart size={16} />} label={t("business.total_favorites")} value={summary.total_favorites ?? 0} />
            <StatCard icon={<BarChart3 size={16} />} label={t("business.total_reviews")} value={summary.total_reviews ?? 0} />
          </div>
        </div>

        {/* My Places */}
        <div>
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-bold text-sm text-slate-500 dark:text-slate-400 uppercase tracking-wide">{t("business.my_places")}</h2>
            <Link href="/business/places/new" className="btn-primary text-xs px-3 py-1.5 flex items-center gap-1">
              <Plus size={14} /> {t("business.add_place")}
            </Link>
          </div>
          {places.length === 0 ? (
            <div className="card p-6 text-center">
              <MapPin size={32} className="text-slate-300 dark:text-slate-600 mx-auto mb-2" />
              <p className="text-sm text-slate-500">No places yet. Add your first!</p>
              <Link href="/business/places/new" className="btn-primary mt-3 text-sm">
                <Plus size={14} /> {t("business.add_place")}
              </Link>
            </div>
          ) : (
            <div className="space-y-2">
              {places.map((place) => (
                <Link key={place.id} href={`/business/places/${place.id}`} className="card p-4 flex items-center gap-3 hover:shadow-md transition-shadow">
                  <div className="flex-1 min-w-0">
                    <p className="font-semibold text-sm text-slate-900 dark:text-white truncate">{place.localized_name}</p>
                    <div className="flex items-center gap-3 mt-1 text-xs text-slate-500">
                      <span className="flex items-center gap-1"><Star size={11} className="text-amber-400" />{formatRating(place.rating)}</span>
                      <span className="flex items-center gap-1"><Eye size={11} />{place.view_count}</span>
                      <span className="flex items-center gap-1"><Heart size={11} />{place.favorite_count ?? 0}</span>
                    </div>
                  </div>
                  <div className="flex-shrink-0">
                    {(place as any).status === "pending" && <span className="badge-amber text-[10px]">{t("business.pending_approval")}</span>}
                    {(place as any).status === "approved" && <span className="badge-green text-[10px]">{t("admin.approved")}</span>}
                    {(place as any).status === "rejected" && <span className="badge-red text-[10px]">{t("admin.rejected")}</span>}
                  </div>
                </Link>
              ))}
            </div>
          )}
        </div>

        {/* Recent reviews */}
        {recentReviews.length > 0 && (
          <div>
            <h2 className="font-bold text-sm text-slate-500 dark:text-slate-400 uppercase tracking-wide mb-3">{t("business.reviews")}</h2>
            <div className="space-y-2">
              {recentReviews.map((rev: any) => (
                <div key={rev.id} className="card p-3">
                  <div className="flex items-center justify-between mb-1">
                    <p className="text-xs font-medium text-slate-700 dark:text-slate-300">{rev.user__first_name || "User"}</p>
                    <div className="flex">
                      {Array.from({ length: rev.rating }).map((_, i) => (
                        <Star key={i} size={10} className="fill-amber-400 text-amber-400" />
                      ))}
                    </div>
                  </div>
                  {rev.text && <p className="text-xs text-slate-600 dark:text-slate-400 line-clamp-2">{rev.text}</p>}
                  <p className="text-[10px] text-slate-400 mt-1">{rev.place__name}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Nav links */}
        <div className="grid grid-cols-2 gap-3">
          <Link href="/business/analytics" className="card p-4 flex items-center gap-2 hover:shadow-md transition-shadow">
            <BarChart3 size={18} className="text-brand-500" />
            <span className="text-sm font-medium">{t("business.analytics")}</span>
          </Link>
          <Link href="/business/settings" className="card p-4 flex items-center gap-2 hover:shadow-md transition-shadow">
            <Clock size={18} className="text-brand-500" />
            <span className="text-sm font-medium">{t("business.settings")}</span>
          </Link>
        </div>
      </div>

      <BottomNav />
    </main>
  );
}
