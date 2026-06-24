"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Bell, CheckCheck } from "lucide-react";
import { formatDate } from "@/lib/utils";
import { api } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { useTranslation } from "@/i18n/useTranslation";
import { Header } from "@/components/layout/Header";
import { BottomNav } from "@/components/layout/BottomNav";
import type { Notification } from "@/types";

const TYPE_ICONS: Record<string, string> = {
  review: "⭐",
  review_response: "💬",
  place_approved: "✅",
  place_rejected: "❌",
  business_approved: "🏢",
  system: "📢",
  promo: "🎉",
};

export default function NotificationsPage() {
  const { t } = useTranslation();
  const { isAuthenticated } = useAuthStore();
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["notifications"],
    queryFn: api.getNotifications,
    enabled: isAuthenticated,
  });

  const markAllMutation = useMutation({
    mutationFn: api.markAllRead,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["notifications"] });
      queryClient.invalidateQueries({ queryKey: ["notifications", "unread"] });
    },
  });

  const markReadMutation = useMutation({
    mutationFn: (id: number) => api.markNotificationRead(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["notifications"] });
      queryClient.invalidateQueries({ queryKey: ["notifications", "unread"] });
    },
  });

  const notifications: Notification[] = data?.results ?? [];
  const unreadCount = notifications.filter((n) => !n.is_read).length;

  return (
    <main className="min-h-screen pb-20">
      <Header title="Notifications" showSearch={false} showNotifications={false} />

      <div className="px-4 py-4 space-y-3">
        {/* Mark all read */}
        {unreadCount > 0 && (
          <div className="flex items-center justify-between">
            <p className="text-sm text-slate-500">{unreadCount} unread</p>
            <button
              onClick={() => markAllMutation.mutate()}
              disabled={markAllMutation.isPending}
              className="btn-ghost text-xs flex items-center gap-1"
            >
              <CheckCheck size={14} /> Mark all read
            </button>
          </div>
        )}

        {isLoading ? (
          Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="card h-16 animate-pulse bg-slate-100 dark:bg-slate-800 rounded-2xl" />
          ))
        ) : notifications.length === 0 ? (
          <div className="flex flex-col items-center justify-center gap-3 py-20 text-center">
            <Bell size={40} className="text-slate-300 dark:text-slate-700" />
            <p className="text-slate-500">No notifications yet.</p>
          </div>
        ) : (
          notifications.map((notif) => (
            <button
              key={notif.id}
              onClick={() => !notif.is_read && markReadMutation.mutate(notif.id)}
              className={`w-full text-left card p-4 flex items-start gap-3 transition-all ${
                !notif.is_read ? "border-brand-200 dark:border-brand-800 bg-brand-50/30 dark:bg-brand-900/10" : ""
              }`}
            >
              <span className="text-xl flex-shrink-0 mt-0.5">
                {TYPE_ICONS[notif.type] || "📢"}
              </span>
              <div className="flex-1 min-w-0">
                <div className="flex items-start justify-between gap-2">
                  <p className={`text-sm font-medium leading-snug ${!notif.is_read ? "text-slate-900 dark:text-white" : "text-slate-700 dark:text-slate-300"}`}>
                    {notif.localized_title}
                  </p>
                  {!notif.is_read && (
                    <span className="w-2 h-2 rounded-full bg-brand-500 flex-shrink-0 mt-1" />
                  )}
                </div>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5 line-clamp-2">
                  {notif.localized_message}
                </p>
                <p className="text-[10px] text-slate-400 mt-1">{formatDate(notif.created_at)}</p>
              </div>
            </button>
          ))
        )}
      </div>

      <BottomNav />
    </main>
  );
}
