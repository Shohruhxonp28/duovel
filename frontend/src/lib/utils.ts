import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatRating(rating: string | number): string {
  return Number(rating).toFixed(1);
}

export function formatDistance(km: number | null): string {
  if (km == null) return "";
  if (km < 1) return `${Math.round(km * 1000)}m`;
  return `${km.toFixed(1)}km`;
}

export function formatDate(iso: string, locale = "en"): string {
  try {
    return new Date(iso).toLocaleDateString(locale, {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
  } catch {
    return iso;
  }
}

export function getPriceLabel(range: number | null, lang = "en"): string {
  const labels: Record<number, Record<string, string>> = {
    1: { en: "Budget", ru: "Бюджетно", uz: "Arzon" },
    2: { en: "Mid-range", ru: "Средний", uz: "O'rta" },
    3: { en: "Upscale", ru: "Премиум", uz: "Premium" },
    4: { en: "Fine Dining", ru: "Высокая кухня", uz: "Yuqori daraja" },
  };
  if (!range) return "";
  return (labels[range]?.[lang] ?? labels[range]?.en) + " " + "₽".repeat(range);
}

export function getWorkingHoursLabel(
  hours: { open: string; close: string; closed: boolean } | undefined
): string {
  if (!hours) return "—";
  if (hours.closed) return "Closed";
  return `${hours.open} – ${hours.close}`;
}

export function buildImageUrl(url: string | null | undefined): string {
  if (!url) return "/placeholder-place.jpg";
  if (url.startsWith("http")) return url;
  return `${process.env.NEXT_PUBLIC_API_URL?.replace("/api/v1", "") ?? ""}${url}`;
}

export function truncate(str: string, len: number): string {
  if (!str) return "";
  return str.length > len ? str.slice(0, len) + "…" : str;
}

export function slugify(str: string): string {
  return str
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/(^-|-$)/g, "");
}
