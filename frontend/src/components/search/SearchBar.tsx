"use client";

import { Search, X } from "lucide-react";
import { useRef, useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { useTranslation } from "@/i18n/useTranslation";
import { cn } from "@/lib/utils";

interface SearchBarProps {
  defaultValue?: string;
  onSearch?: (query: string) => void;
  autoFocus?: boolean;
  className?: string;
}

export function SearchBar({ defaultValue = "", onSearch, autoFocus, className }: SearchBarProps) {
  const [query, setQuery] = useState(defaultValue);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);
  const router = useRouter();
  const { t } = useTranslation();

  const { data: suggestions } = useQuery({
    queryKey: ["suggestions", query],
    queryFn: () => api.getSearchSuggestions(query),
    enabled: query.length >= 2 && showSuggestions,
    staleTime: 5000,
  });

  useEffect(() => {
    if (autoFocus) inputRef.current?.focus();
  }, [autoFocus]);

  const handleSubmit = (q = query) => {
    if (!q.trim()) return;
    setShowSuggestions(false);
    if (onSearch) {
      onSearch(q);
    } else {
      router.push(`/search?q=${encodeURIComponent(q)}`);
    }
  };

  return (
    <div className={cn("relative", className)}>
      <div className="relative flex items-center">
        <Search size={18} className="absolute left-3.5 text-slate-400 pointer-events-none" />
        <input
          ref={inputRef}
          type="search"
          value={query}
          onChange={(e) => { setQuery(e.target.value); setShowSuggestions(true); }}
          onFocus={() => setShowSuggestions(true)}
          onBlur={() => setTimeout(() => setShowSuggestions(false), 150)}
          onKeyDown={(e) => e.key === "Enter" && handleSubmit()}
          placeholder={t("home.search_placeholder")}
          className="input-base pl-10 pr-10"
        />
        {query && (
          <button
            onClick={() => { setQuery(""); setShowSuggestions(false); onSearch?.(""); }}
            className="absolute right-3 text-slate-400 hover:text-slate-600"
          >
            <X size={16} />
          </button>
        )}
      </div>

      {showSuggestions && suggestions && (
        <div className="absolute top-full left-0 right-0 mt-1 bg-white dark:bg-slate-900 rounded-xl shadow-lg border border-slate-100 dark:border-slate-800 z-50 overflow-hidden">
          {suggestions.suggestions?.length > 0 && (
            <div>
              <p className="px-3 pt-2 pb-1 text-[11px] font-medium text-slate-400 uppercase tracking-wide">Places</p>
              {suggestions.suggestions.map((s: { text: string; slug: string; city: string }) => (
                <button
                  key={s.slug}
                  onMouseDown={() => handleSubmit(s.text)}
                  className="w-full text-left px-3 py-2 text-sm hover:bg-slate-50 dark:hover:bg-slate-800 flex items-center gap-2"
                >
                  <Search size={13} className="text-slate-400 flex-shrink-0" />
                  <span className="truncate">{s.text}</span>
                  <span className="ml-auto text-xs text-slate-400">{s.city}</span>
                </button>
              ))}
            </div>
          )}
          {suggestions.popular?.length > 0 && (
            <div className="border-t border-slate-100 dark:border-slate-800">
              <p className="px-3 pt-2 pb-1 text-[11px] font-medium text-slate-400 uppercase tracking-wide">Popular</p>
              {suggestions.popular.map((p: { text: string; count: number }) => (
                <button
                  key={p.text}
                  onMouseDown={() => handleSubmit(p.text)}
                  className="w-full text-left px-3 py-2 text-sm hover:bg-slate-50 dark:hover:bg-slate-800 flex items-center gap-2"
                >
                  <span className="text-slate-400">🔥</span>
                  <span>{p.text}</span>
                </button>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
