"use client";

import Link from "next/link";
import { Bell, Search } from "lucide-react";
import { useAuthStore } from "@/store/authStore";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { cn } from "@/lib/utils";

interface HeaderProps {
  title?: string;
  showSearch?: boolean;
  showNotifications?: boolean;
  className?: string;
}

export function Header({
  title,
  showSearch = true,
  showNotifications = true,
  className,
}: HeaderProps) {
  const { isAuthenticated } = useAuthStore();

  const { data: unreadData } = useQuery({
    queryKey: ["notifications", "unread"],
    queryFn: () => api.getUnreadCount(),
    enabled: isAuthenticated,
    refetchInterval: 30_000,
  });

  const unreadCount: number = unreadData?.unread_count ?? 0;

  return (
    <header
      className={cn(
        "sticky top-0 z-40 bg-white/80 dark:bg-slate-950/80 backdrop-blur-md border-b border-slate-100 dark:border-slate-800",
        className
      )}
    >
      <div className="flex items-center justify-between px-4 py-3">
        <Link href="/" className="flex items-center gap-2">
          <span className="text-xl font-black tracking-tight text-brand-600">DUOVEL</span>
        </Link>

        {title && (
          <h1 className="text-base font-semibold text-slate-900 dark:text-white absolute left-1/2 -translate-x-1/2">
            {title}
          </h1>
        )}

        <div className="flex items-center gap-1">
          {showSearch && (
            <Link href="/search" className="btn-ghost p-2">
              <Search size={20} />
            </Link>
          )}
          {showNotifications && isAuthenticated && (
            <Link href="/profile/notifications" className="btn-ghost p-2 relative">
              <Bell size={20} />
              {unreadCount > 0 && (
                <span className="absolute top-1 right-1 w-4 h-4 bg-red-500 text-white text-[9px] font-bold rounded-full flex items-center justify-center">
                  {unreadCount > 9 ? "9+" : unreadCount}
                </span>
              )}
            </Link>
          )}
        </div>
      </div>
    </header>
  );
}
