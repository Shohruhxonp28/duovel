"use client";

import Link from "next/link";
import Image from "next/image";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { useTranslation } from "@/i18n/useTranslation";
import { Header } from "@/components/layout/Header";
import { BottomNav } from "@/components/layout/BottomNav";
import { buildImageUrl } from "@/lib/utils";
import type { Category } from "@/types";

function CategoryCard({ cat }: { cat: Category }) {
  return (
    <Link
      href={`/search?category=${cat.slug}`}
      className="card overflow-hidden hover:shadow-md transition-shadow"
    >
      <div
        className="h-24 flex items-center justify-center relative overflow-hidden"
        style={{ backgroundColor: cat.color + "15" }}
      >
        {cat.image_url ? (
          <Image src={buildImageUrl(cat.image_url)} alt={cat.localized_name} fill className="object-cover opacity-30" />
        ) : null}
        <span className="text-4xl relative z-10">{cat.icon || "📍"}</span>
      </div>
      <div className="p-3">
        <h3 className="font-semibold text-sm text-slate-900 dark:text-white">{cat.localized_name}</h3>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{cat.place_count} places</p>
        {cat.subcategories?.length > 0 && (
          <div className="flex flex-wrap gap-1 mt-2">
            {cat.subcategories.slice(0, 3).map((sub) => (
              <span key={sub.id} className="badge border border-slate-200 dark:border-slate-700 text-[10px]">
                {sub.localized_name}
              </span>
            ))}
          </div>
        )}
      </div>
    </Link>
  );
}

export default function CategoriesPage() {
  const { t } = useTranslation();

  const { data, isLoading } = useQuery({
    queryKey: ["categories"],
    queryFn: api.getCategories,
    staleTime: 1000 * 60 * 15,
  });

  const categories: Category[] = data?.results ?? [];

  return (
    <main className="min-h-screen pb-20">
      <Header title={t("nav.categories")} showSearch />

      <div className="p-4">
        {isLoading ? (
          <div className="grid grid-cols-2 gap-3">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="card h-36 animate-pulse bg-slate-100 dark:bg-slate-800 rounded-2xl" />
            ))}
          </div>
        ) : categories.length === 0 ? (
          <p className="text-center text-slate-400 py-12">No categories found.</p>
        ) : (
          <div className="grid grid-cols-2 gap-3">
            {categories.map((cat) => (
              <CategoryCard key={cat.id} cat={cat} />
            ))}
          </div>
        )}
      </div>

      <BottomNav />
    </main>
  );
}
