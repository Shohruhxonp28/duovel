"use client";

import Image from "next/image";
import Link from "next/link";
import { Heart, Star, MapPin, Clock } from "lucide-react";
import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";
import type { PlaceListItem } from "@/types";
import { cn, formatRating, formatDistance, buildImageUrl } from "@/lib/utils";
import { api } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";

interface PlaceCardProps {
  place: PlaceListItem;
  isFavorited?: boolean;
  className?: string;
  variant?: "default" | "horizontal";
}

export function PlaceCard({
  place,
  isFavorited: initialFavorited = false,
  className,
  variant = "default",
}: PlaceCardProps) {
  const [favorited, setFavorited] = useState(initialFavorited);
  const [loading, setLoading] = useState(false);
  const { isAuthenticated } = useAuthStore();
  const queryClient = useQueryClient();

  const handleFavorite = async (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (!isAuthenticated) {
      toast.error("Please sign in to save places.");
      return;
    }
    setLoading(true);
    try {
      const res = await api.toggleFavorite(place.id);
      setFavorited(res.favorited);
      queryClient.invalidateQueries({ queryKey: ["favorites"] });
    } catch {
      toast.error("Failed to update favorites.");
    } finally {
      setLoading(false);
    }
  };

  if (variant === "horizontal") {
    return (
      <Link href={`/places/${place.slug}`} className={cn("flex gap-3 p-3 card hover:shadow-md transition-shadow", className)}>
        <div className="relative w-24 h-24 rounded-xl overflow-hidden flex-shrink-0">
          <Image src={buildImageUrl(place.primary_image)} alt={place.localized_name} fill className="object-cover" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-2">
            <h3 className="font-semibold text-sm leading-tight line-clamp-2 text-slate-900 dark:text-white">
              {place.localized_name}
            </h3>
            <button onClick={handleFavorite} disabled={loading} className="flex-shrink-0 p-1">
              <Heart size={16} className={cn("transition-colors", favorited ? "fill-red-500 text-red-500" : "text-slate-400")} />
            </button>
          </div>
          {place.category_name && (
            <span className="badge-brand text-[10px] mt-1">{place.category_name}</span>
          )}
          <div className="flex items-center gap-3 mt-2 text-xs text-slate-500 dark:text-slate-400">
            <span className="flex items-center gap-1">
              <Star size={12} className="fill-amber-400 text-amber-400" />
              {formatRating(place.rating)} ({place.review_count})
            </span>
            {place.distance_km != null && (
              <span className="flex items-center gap-1">
                <MapPin size={12} />
                {formatDistance(place.distance_km)}
              </span>
            )}
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 line-clamp-1">
            {place.localized_address || place.city}
          </p>
        </div>
      </Link>
    );
  }

  return (
    <Link href={`/places/${place.slug}`} className={cn("card hover:shadow-md transition-shadow overflow-hidden block", className)}>
      <div className="relative aspect-[4/3] w-full overflow-hidden">
        <Image
          src={buildImageUrl(place.primary_image)}
          alt={place.localized_name}
          fill
          className="object-cover hover:scale-105 transition-transform duration-300"
          sizes="(max-width: 640px) 50vw, (max-width: 1024px) 33vw, 25vw"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-black/30 to-transparent" />
        <button
          onClick={handleFavorite}
          disabled={loading}
          className="absolute top-2 right-2 w-8 h-8 rounded-full bg-white/80 dark:bg-slate-900/80 flex items-center justify-center shadow backdrop-blur-sm"
        >
          <Heart
            size={15}
            className={cn("transition-colors", favorited ? "fill-red-500 text-red-500" : "text-slate-600")}
          />
        </button>
        {place.is_featured && (
          <span className="absolute top-2 left-2 badge bg-brand-500 text-white text-[10px]">⭐ Featured</span>
        )}
        {place.is_open_now === true && (
          <span className="absolute bottom-2 left-2 badge bg-emerald-500 text-white text-[10px]">
            <Clock size={10} /> Open
          </span>
        )}
        {place.is_open_now === false && (
          <span className="absolute bottom-2 left-2 badge bg-red-500 text-white text-[10px]">Closed</span>
        )}
      </div>
      <div className="p-3">
        <h3 className="font-semibold text-sm leading-tight line-clamp-2 text-slate-900 dark:text-white">
          {place.localized_name}
        </h3>
        {place.category_name && (
          <p className="text-[11px] text-brand-600 dark:text-brand-400 mt-0.5">{place.category_name}</p>
        )}
        <div className="flex items-center justify-between mt-2">
          <span className="flex items-center gap-1 text-xs">
            <Star size={12} className="fill-amber-400 text-amber-400" />
            <span className="font-medium text-slate-700 dark:text-slate-300">{formatRating(place.rating)}</span>
            <span className="text-slate-400">({place.review_count})</span>
          </span>
          {place.distance_km != null && (
            <span className="flex items-center gap-1 text-xs text-slate-500 dark:text-slate-400">
              <MapPin size={11} />
              {formatDistance(place.distance_km)}
            </span>
          )}
        </div>
      </div>
    </Link>
  );
}
