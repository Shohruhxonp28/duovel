/**
 * Simple i18n hook — reads from JSON locale files.
 * Compatible with Next.js App Router without external dependencies.
 */
"use client";

import { useCallback } from "react";
import { useAuthStore } from "@/store/authStore";
import en from "./locales/en.json";
import ru from "./locales/ru.json";
import uz from "./locales/uz.json";

const locales: Record<string, Record<string, unknown>> = { en, ru, uz };

function getNestedValue(obj: Record<string, unknown>, path: string): string {
  const parts = path.split(".");
  let current: unknown = obj;
  for (const part of parts) {
    if (current == null || typeof current !== "object") return path;
    current = (current as Record<string, unknown>)[part];
  }
  return typeof current === "string" ? current : path;
}

export function useTranslation() {
  const language = useAuthStore((s) => s.language) || "en";
  const locale = locales[language] || locales.en;

  const t = useCallback(
    (key: string, vars?: Record<string, string | number>) => {
      let value = getNestedValue(locale as Record<string, unknown>, key);
      // Fallback to English
      if (value === key && language !== "en") {
        value = getNestedValue(locales.en as Record<string, unknown>, key);
      }
      if (vars) {
        Object.entries(vars).forEach(([k, v]) => {
          value = value.replace(`{${k}}`, String(v));
        });
      }
      return value;
    },
    [locale, language]
  );

  return { t, language };
}
