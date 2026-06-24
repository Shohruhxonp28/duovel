"use client";

import { useParams, useRouter } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import {
  Heart, Star, MapPin, Phone, Globe, Clock, Share2,
  Instagram, ChevronLeft, ExternalLink, MessageCircle
} from "lucide-react";
import toast from "react-hot-toast";
import { api } from "@/lib/api";
import { useTranslation } from "@/i18n/useTranslation";
import { useAuthStore } from "@/store/authStore";
import { StarRating } from "@/components/ui/StarRating";
import { PlaceCard } from "@/components/place/PlaceCard";
import {
  buildImageUrl, formatRating, formatDate,
  getWorkingHoursLabel, getPriceLabel, cn
} from "@/lib/utils";
import type { PlaceDetail, Review } from "@/types";

const DAY_KEYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"] as const;

export default function PlaceDetailPage() {
  const { slug } = useParams<{ slug: string }>();
  const router = useRouter();
  const { t } = useTranslation();
  const { isAuthenticated } = useAuthStore();
  const queryClient = useQueryClient();

  const [activeImage, setActiveImage] = useState(0);
  const [favorited, setFavorited] = useState(false);
  const [reviewText, setReviewText] = useState("");
  const [reviewRating, setReviewRating] = useState(0);

  const { data: place, isLoading } = useQuery<PlaceDetail>({
    queryKey: ["place", slug],
    queryFn: () => api.getPlace(slug),
  });

  // Sync favorite state when place data loads
  if (place && place.is_favorited !== favorited && !favMutation.isPending) {
    setFavorited(place.is_favorited);
  }

  const { data: reviewsData } = useQuery({
    queryKey: ["reviews", place?.id],
    queryFn: () => api.getPlaceReviews(place!.id),
    enabled: !!place?.id,
  });

  const { data: similar } = useQuery({
    queryKey: ["similar", slug],
    queryFn: () => api.getSimilarPlaces(slug),
    enabled: !!place,
  });

  const favMutation = useMutation({
    mutationFn: () => api.toggleFavorite(place!.id),
    onSuccess: (res) => {
      setFavorited(res.favorited);
      queryClient.invalidateQueries({ queryKey: ["favorites"] });
    },
    onError: () => toast.error("Failed to update favorites."),
  });

  const reviewMutation = useMutation({
    mutationFn: () => api.createReview(place!.id, { rating: reviewRating, text: reviewText }),
    onSuccess: () => {
      toast.success("Review submitted!");
      setReviewText("");
      setReviewRating(0);
      queryClient.invalidateQueries({ queryKey: ["reviews", place?.id] });
      queryClient.invalidateQueries({ queryKey: ["place", slug] });
    },
    onError: (err: any) => toast.error(err?.response?.data?.error?.message || "Failed to submit review."),
  });

  if (isLoading) {
    return (
      <main className="min-h-screen pb-20">
        <div className="animate-pulse">
          <div className="h-64 bg-slate-200 dark:bg-slate-800" />
          <div className="p-4 space-y-3">
            <div className="h-6 bg-slate-200 dark:bg-slate-800 rounded-lg w-3/4" />
            <div className="h-4 bg-slate-200 dark:bg-slate-800 rounded-lg w-1/2" />
            <div className="h-20 bg-slate-200 dark:bg-slate-800 rounded-lg" />
          </div>
        </div>
      </main>
    );
  }

  if (!place) {
    return (
      <main className="min-h-screen pb-20 flex flex-col items-center justify-center gap-4 p-8">
        <p className="text-4xl">😕</p>
        <p className="text-lg font-semibold text-slate-700 dark:text-slate-300">Place not found</p>
        <button onClick={() => router.back()} className="btn-primary">Go Back</button>
      </main>
    );
  }

  const images = place.images?.length
    ? place.images
    : [{ id: 0, image: "", image_url: null, caption: "", is_primary: true, order: 0, created_at: "" }];
  const reviews: Review[] = reviewsData?.results ?? [];

  return (
    <main className="min-h-screen pb-20">
      {/* Image gallery */}
      <div className="relative">
        <div className="h-72 relative overflow-hidden">
          <Image
            src={buildImageUrl(images[activeImage]?.image_url || images[activeImage]?.image)}
            alt={place.localized_name}
            fill
            className="object-cover"
            priority
          />
          <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent" />
        </div>

        {/* Back button */}
        <button
          onClick={() => router.back()}
          className="absolute top-4 left-4 w-9 h-9 bg-white/80 dark:bg-slate-900/80 backdrop-blur rounded-full flex items-center justify-center shadow"
        >
          <ChevronLeft size={20} />
        </button>

        {/* Actions */}
        <div className="absolute top-4 right-4 flex gap-2">
          <button
            onClick={() => navigator.share?.({ title: place.localized_name, url: window.location.href })}
            className="w-9 h-9 bg-white/80 dark:bg-slate-900/80 backdrop-blur rounded-full flex items-center justify-center shadow"
          >
            <Share2 size={16} />
          </button>
          <button
            onClick={() => { if (!isAuthenticated) { toast.error("Sign in to save places"); return; } favMutation.mutate(); }}
            className="w-9 h-9 bg-white/80 dark:bg-slate-900/80 backdrop-blur rounded-full flex items-center justify-center shadow"
          >
            <Heart size={16} className={cn(favorited ? "fill-red-500 text-red-500" : "text-slate-600")} />
          </button>
        </div>

        {/* Thumbnail strip */}
        {images.length > 1 && (
          <div className="absolute bottom-3 left-0 right-0 flex justify-center gap-1.5">
            {images.map((img, i) => (
              <button
                key={img.id || i}
                onClick={() => setActiveImage(i)}
                className={cn("w-1.5 h-1.5 rounded-full transition-all", i === activeImage ? "bg-white w-4" : "bg-white/50")}
              />
            ))}
          </div>
        )}
      </div>

      <div className="px-4 py-5 space-y-6">
        {/* Name & Meta */}
        <div>
          <div className="flex flex-wrap gap-2 mb-2">
            {place.is_verified && <span className="badge-green">✓ {t("place.verify_badge")}</span>}
            {place.is_featured && <span className="badge-brand">⭐ {t("place.featured_badge")}</span>}
            {place.is_premium && <span className="badge-amber">👑 {t("place.premium_badge")}</span>}
            {place.price_range && <span className="badge border border-slate-200 dark:border-slate-700">{getPriceLabel(place.price_range)}</span>}
          </div>
          <h1 className="text-2xl font-black text-slate-900 dark:text-white">{place.localized_name}</h1>
          {place.category && (
            <Link href={`/search?category=${place.category.slug}`}>
              <span className="text-sm text-brand-600 dark:text-brand-400 mt-1">{place.category.localized_name}</span>
            </Link>
          )}
          <div className="flex items-center gap-4 mt-2">
            <div className="flex items-center gap-1">
              <StarRating rating={parseFloat(place.rating)} size={16} />
              <span className="font-semibold text-sm">{formatRating(place.rating)}</span>
              <span className="text-sm text-slate-500">({place.review_count} {t("common.reviews")})</span>
            </div>
            {place.is_open_now === true && <span className="badge-green text-xs">{t("place.open_now")}</span>}
            {place.is_open_now === false && <span className="badge-red text-xs">{t("place.closed")}</span>}
          </div>
        </div>

        {/* Address */}
        <div className="flex items-start gap-3 text-sm text-slate-600 dark:text-slate-400">
          <MapPin size={18} className="text-brand-500 flex-shrink-0 mt-0.5" />
          <p>{place.localized_address || place.city}</p>
        </div>

        {/* Description */}
        {place.localized_description && (
          <p className="text-sm text-slate-700 dark:text-slate-300 leading-relaxed">{place.localized_description}</p>
        )}

        {/* Contact */}
        <div className="card p-4 space-y-3">
          <h3 className="font-semibold text-sm text-slate-900 dark:text-white">{t("place.contact")}</h3>
          {place.phone && (
            <a href={`tel:${place.phone}`} className="flex items-center gap-3 text-sm text-slate-600 dark:text-slate-400 hover:text-brand-600">
              <Phone size={16} className="text-brand-500" /> {place.phone}
            </a>
          )}
          {place.website && (
            <a href={place.website} target="_blank" rel="noopener noreferrer" className="flex items-center gap-3 text-sm text-slate-600 dark:text-slate-400 hover:text-brand-600">
              <Globe size={16} className="text-brand-500" /> {t("place.website")}
            </a>
          )}
          {place.telegram && (
            <a href={`https://t.me/${place.telegram.replace("@", "")}`} target="_blank" rel="noopener noreferrer" className="flex items-center gap-3 text-sm text-slate-600 dark:text-slate-400 hover:text-brand-600">
              <MessageCircle size={16} className="text-blue-500" /> @{place.telegram.replace("@", "")}
            </a>
          )}
          {place.instagram && (
            <a href={`https://instagram.com/${place.instagram.replace("@", "")}`} target="_blank" rel="noopener noreferrer" className="flex items-center gap-3 text-sm text-slate-600 dark:text-slate-400 hover:text-brand-600">
              <Instagram size={16} className="text-pink-500" /> @{place.instagram.replace("@", "")}
            </a>
          )}
        </div>

        {/* Working hours */}
        {Object.keys(place.working_hours || {}).length > 0 && (
          <div className="card p-4">
            <h3 className="font-semibold text-sm text-slate-900 dark:text-white mb-3 flex items-center gap-2">
              <Clock size={16} className="text-brand-500" /> {t("place.working_hours")}
            </h3>
            <div className="space-y-1.5">
              {DAY_KEYS.map((day) => {
                const hours = place.working_hours[day];
                const isToday = new Date().getDay() === DAY_KEYS.indexOf(day) + 1 % 7;
                return (
                  <div key={day} className={cn("flex justify-between text-sm", isToday ? "font-semibold text-brand-600 dark:text-brand-400" : "text-slate-600 dark:text-slate-400")}>
                    <span>{t(`days.${day}`)}</span>
                    <span>{getWorkingHoursLabel(hours)}</span>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Tags */}
        {place.tags?.length > 0 && (
          <div className="flex flex-wrap gap-2">
            {place.tags.map((tag) => (
              <Link key={tag} href={`/search?q=${tag}`} className="badge border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-400">
                #{tag}
              </Link>
            ))}
          </div>
        )}

        {/* Reviews section */}
        <div>
          <h2 className="font-bold text-base text-slate-900 dark:text-white mb-4">{t("place.reviews")}</h2>

          {/* Write review */}
          {isAuthenticated && (
            <div className="card p-4 mb-4 space-y-3">
              <h3 className="font-medium text-sm">{t("review.your_review")}</h3>
              <StarRating rating={reviewRating} interactive onChange={setReviewRating} size={24} />
              <textarea
                value={reviewText}
                onChange={(e) => setReviewText(e.target.value)}
                placeholder={t("review.placeholder")}
                rows={3}
                className="input-base resize-none"
              />
              <button
                onClick={() => reviewMutation.mutate()}
                disabled={reviewRating === 0 || reviewMutation.isPending}
                className="btn-primary w-full"
              >
                {reviewMutation.isPending ? t("common.loading") : t("review.submit")}
              </button>
            </div>
          )}

          {/* Review list */}
          {reviews.length === 0 ? (
            <p className="text-center text-slate-400 py-6">{t("place.no_reviews")}</p>
          ) : (
            <div className="space-y-3">
              {reviews.map((review) => (
                <div key={review.id} className="card p-4">
                  <div className="flex items-center gap-3 mb-2">
                    <div className="w-8 h-8 rounded-full bg-brand-100 dark:bg-brand-900/30 flex items-center justify-center text-sm font-bold text-brand-600">
                      {review.user.display_name[0]?.toUpperCase()}
                    </div>
                    <div className="flex-1">
                      <p className="text-sm font-semibold text-slate-900 dark:text-white">{review.user.display_name}</p>
                      <p className="text-xs text-slate-400">{formatDate(review.created_at)}</p>
                    </div>
                    <StarRating rating={review.rating} size={14} />
                  </div>
                  {review.text && <p className="text-sm text-slate-700 dark:text-slate-300">{review.text}</p>}
                  {review.owner_response && (
                    <div className="mt-3 bg-slate-50 dark:bg-slate-800 rounded-xl p-3">
                      <p className="text-xs font-semibold text-brand-600 mb-1">{t("review.owner_response")}</p>
                      <p className="text-sm text-slate-700 dark:text-slate-300">{review.owner_response}</p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Similar places */}
        {Array.isArray(similar) && similar.length > 0 && (
          <div>
            <h2 className="font-bold text-base text-slate-900 dark:text-white mb-3">{t("place.similar")}</h2>
            <div className="flex gap-3 overflow-x-auto no-scrollbar pb-1">
              {similar.map((p: any) => (
                <PlaceCard key={p.id} place={p} className="w-40 flex-shrink-0" />
              ))}
            </div>
          </div>
        )}
      </div>
    </main>
  );
}
