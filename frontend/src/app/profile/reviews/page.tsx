"use client";

import Link from "next/link";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Star, Trash2, Edit2 } from "lucide-react";
import toast from "react-hot-toast";
import { api } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { useTranslation } from "@/i18n/useTranslation";
import { Header } from "@/components/layout/Header";
import { BottomNav } from "@/components/layout/BottomNav";
import { StarRating } from "@/components/ui/StarRating";
import { formatDate } from "@/lib/utils";
import type { Review } from "@/types";

export default function MyReviewsPage() {
  const { t } = useTranslation();
  const { isAuthenticated } = useAuthStore();
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["my-reviews"],
    queryFn: api.getMyReviews,
    enabled: isAuthenticated,
  });

  const deleteMutation = useMutation({
    mutationFn: ({ placeId, reviewId }: { placeId: number; reviewId: number }) =>
      api.deleteReview(placeId, reviewId),
    onSuccess: () => {
      toast.success("Review deleted.");
      queryClient.invalidateQueries({ queryKey: ["my-reviews"] });
    },
    onError: () => toast.error("Failed to delete review."),
  });

  const reviews: Review[] = data?.results ?? [];

  return (
    <main className="min-h-screen pb-20">
      <Header title={t("profile.my_reviews")} showSearch={false} />

      <div className="px-4 py-4 space-y-3">
        {isLoading ? (
          Array.from({ length: 3 }).map((_, i) => (
            <div key={i} className="card h-28 animate-pulse bg-slate-100 dark:bg-slate-800 rounded-2xl" />
          ))
        ) : reviews.length === 0 ? (
          <div className="flex flex-col items-center gap-4 py-20 text-center">
            <Star size={40} className="text-slate-300 dark:text-slate-700" />
            <p className="text-slate-500">You haven't written any reviews yet.</p>
            <Link href="/" className="btn-primary">Explore Places</Link>
          </div>
        ) : (
          reviews.map((review) => (
            <div key={review.id} className="card p-4">
              <div className="flex items-start justify-between gap-2 mb-2">
                <div>
                  <Link
                    href={`/places/${(review as any).place?.slug ?? (review as any).place}`}
                    className="font-semibold text-sm text-brand-600 dark:text-brand-400 hover:underline"
                  >
                    {(review as any).place?.name ?? "Place"}
                  </Link>
                  <p className="text-xs text-slate-400 mt-0.5">
                    {formatDate(review.created_at)}
                    {review.is_edited && " · edited"}
                  </p>
                </div>
                <div className="flex items-center gap-1">
                  <button
                    onClick={() =>
                      deleteMutation.mutate({
                        placeId: typeof review.place === "number" ? review.place : (review as any).place?.id,
                        reviewId: review.id,
                      })
                    }
                    className="p-1.5 text-slate-400 hover:text-red-500 transition-colors"
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              </div>
              <StarRating rating={review.rating} size={14} />
              {review.text && (
                <p className="text-sm text-slate-700 dark:text-slate-300 mt-2">{review.text}</p>
              )}
              {review.owner_response && (
                <div className="mt-3 bg-slate-50 dark:bg-slate-800 rounded-xl p-3">
                  <p className="text-xs font-semibold text-brand-600 mb-1">{t("review.owner_response")}</p>
                  <p className="text-xs text-slate-600 dark:text-slate-400">{review.owner_response}</p>
                </div>
              )}
            </div>
          ))
        )}
      </div>

      <BottomNav />
    </main>
  );
}
