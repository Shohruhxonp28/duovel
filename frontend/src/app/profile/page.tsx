"use client";

import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Settings, LogOut, Star, Heart, Bell, ChevronRight, Globe } from "lucide-react";
import toast from "react-hot-toast";
import { api } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { useTranslation } from "@/i18n/useTranslation";
import { Header } from "@/components/layout/Header";
import { BottomNav } from "@/components/layout/BottomNav";
import { buildImageUrl, formatDate } from "@/lib/utils";

const LANGUAGES = [
  { code: "en", label: "English", flag: "🇬🇧" },
  { code: "ru", label: "Русский", flag: "🇷🇺" },
  { code: "uz", label: "O'zbek", flag: "🇺🇿" },
];

export default function ProfilePage() {
  const { t } = useTranslation();
  const { user, isAuthenticated, logout, setLanguage } = useAuthStore();
  const queryClient = useQueryClient();
  const [showLangPicker, setShowLangPicker] = useState(false);

  const langMutation = useMutation({
    mutationFn: (lang: string) => api.updateMe({ language: lang as any }),
    onSuccess: (data) => {
      setLanguage(data.language);
      queryClient.invalidateQueries({ queryKey: ["me"] });
      toast.success("Language updated!");
      setShowLangPicker(false);
    },
  });

  const handleLogout = async () => {
    await logout();
    toast.success("Signed out.");
  };

  if (!isAuthenticated || !user) {
    return (
      <main className="min-h-screen pb-20">
        <Header title={t("profile.title")} showSearch={false} />
        <div className="flex flex-col items-center justify-center gap-5 py-20 px-8 text-center">
          <div className="w-20 h-20 rounded-full bg-brand-100 dark:bg-brand-900/30 flex items-center justify-center text-4xl">👤</div>
          <div>
            <p className="font-semibold text-lg text-slate-800 dark:text-white mb-1">{t("auth.login_required")}</p>
            <p className="text-sm text-slate-500">Sign in with Telegram to access your profile</p>
          </div>
          <p className="text-xs text-slate-400">Open this app via the DUOVEL Telegram Bot to sign in automatically.</p>
        </div>
        <BottomNav />
      </main>
    );
  }

  const currentLang = LANGUAGES.find((l) => l.code === user.language) || LANGUAGES[0];

  return (
    <main className="min-h-screen pb-20">
      <Header title={t("profile.title")} showSearch={false} />

      <div className="px-4 py-6 space-y-4">
        {/* Avatar & name */}
        <div className="flex items-center gap-4">
          <div className="relative w-16 h-16 rounded-full overflow-hidden flex-shrink-0 bg-brand-100">
            {user.photo_url ? (
              <Image src={user.photo_url} alt={user.display_name} fill className="object-cover" />
            ) : (
              <div className="w-full h-full flex items-center justify-center text-2xl font-bold text-brand-600">
                {user.display_name[0]?.toUpperCase()}
              </div>
            )}
          </div>
          <div>
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">{user.display_name}</h2>
            {user.telegram_username && (
              <p className="text-sm text-slate-500">@{user.telegram_username}</p>
            )}
            <span className="badge-brand text-[10px] mt-1">{user.role}</span>
          </div>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-3 gap-3">
          {[
            { icon: <Star size={16} className="text-amber-400" />, label: t("profile.my_reviews"), href: "/profile/reviews" },
            { icon: <Heart size={16} className="text-red-400" />, label: t("nav.favorites"), href: "/favorites" },
            { icon: <Bell size={16} className="text-brand-400" />, label: "Notifications", href: "/profile/notifications" },
          ].map(({ icon, label, href }) => (
            <Link key={href} href={href} className="card p-3 flex flex-col items-center gap-1.5 hover:shadow-md transition-shadow">
              {icon}
              <span className="text-xs text-slate-600 dark:text-slate-400 text-center leading-tight">{label}</span>
            </Link>
          ))}
        </div>

        {/* Business dashboard link */}
        {(user.role === "business" || user.role === "admin" || user.role === "super_admin") && (
          <Link href="/business" className="card p-4 flex items-center justify-between hover:shadow-md transition-shadow">
            <div>
              <p className="font-semibold text-sm text-slate-900 dark:text-white">{t("business.dashboard")}</p>
              <p className="text-xs text-slate-500">{t("business.my_places")}</p>
            </div>
            <ChevronRight size={18} className="text-slate-400" />
          </Link>
        )}

        {/* Settings section */}
        <div className="card divide-y divide-slate-100 dark:divide-slate-800 overflow-hidden">
          {/* Language */}
          <div>
            <button
              onClick={() => setShowLangPicker(!showLangPicker)}
              className="w-full flex items-center justify-between p-4"
            >
              <div className="flex items-center gap-3">
                <Globe size={18} className="text-brand-500" />
                <span className="text-sm font-medium text-slate-700 dark:text-slate-300">{t("profile.language")}</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-sm text-slate-500">{currentLang.flag} {currentLang.label}</span>
                <ChevronRight size={16} className="text-slate-400" />
              </div>
            </button>
            {showLangPicker && (
              <div className="bg-slate-50 dark:bg-slate-800/50 divide-y divide-slate-100 dark:divide-slate-800">
                {LANGUAGES.map((lang) => (
                  <button
                    key={lang.code}
                    onClick={() => langMutation.mutate(lang.code)}
                    className="w-full flex items-center gap-3 px-6 py-3 text-sm hover:bg-slate-100 dark:hover:bg-slate-700"
                  >
                    <span>{lang.flag}</span>
                    <span className={lang.code === user.language ? "font-semibold text-brand-600" : "text-slate-700 dark:text-slate-300"}>
                      {lang.label}
                    </span>
                    {lang.code === user.language && <span className="ml-auto text-brand-500">✓</span>}
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Logout */}
          <button
            onClick={handleLogout}
            className="w-full flex items-center gap-3 p-4 text-red-500 hover:bg-red-50 dark:hover:bg-red-900/10"
          >
            <LogOut size={18} />
            <span className="text-sm font-medium">{t("auth.logout")}</span>
          </button>
        </div>

        <p className="text-center text-xs text-slate-400">
          Member since {formatDate(user.created_at)}
        </p>
      </div>

      <BottomNav />
    </main>
  );
}
