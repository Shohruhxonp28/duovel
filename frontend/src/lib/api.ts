/**
 * DUOVEL API Client
 * Axios-based API client with JWT authentication and automatic token refresh.
 */
import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from "axios";
import type { AuthResponse, PaginatedResponse } from "@/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost/api/v1";

class ApiClient {
  private client: AxiosInstance;
  private isRefreshing = false;
  private failedQueue: Array<{
    resolve: (token: string) => void;
    reject: (err: unknown) => void;
  }> = [];

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE,
      timeout: 15000,
      headers: { "Content-Type": "application/json" },
    });

    this.client.interceptors.request.use((config) => {
      const token = this.getAccessToken();
      const lang = this.getLanguage();
      if (token) config.headers.Authorization = `Bearer ${token}`;
      if (lang) config.headers["X-Language"] = lang;
      return config;
    });

    this.client.interceptors.response.use(
      (res) => res,
      async (error) => {
        const original = error.config;
        if (error.response?.status === 401 && !original._retry) {
          original._retry = true;
          if (this.isRefreshing) {
            return new Promise((resolve, reject) => {
              this.failedQueue.push({ resolve, reject });
            }).then((token) => {
              original.headers.Authorization = `Bearer ${token}`;
              return this.client(original);
            });
          }
          this.isRefreshing = true;
          try {
            const newToken = await this.refreshToken();
            this.processQueue(null, newToken);
            original.headers.Authorization = `Bearer ${newToken}`;
            return this.client(original);
          } catch (e) {
            this.processQueue(e, null);
            this.clearAuth();
            if (typeof window !== "undefined") window.location.href = "/";
            return Promise.reject(e);
          } finally {
            this.isRefreshing = false;
          }
        }
        return Promise.reject(error);
      }
    );
  }

  private processQueue(error: unknown, token: string | null) {
    this.failedQueue.forEach((p) => (error ? p.reject(error) : p.resolve(token!)));
    this.failedQueue = [];
  }

  private getAccessToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("access_token");
  }

  private getRefreshToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("refresh_token");
  }

  private getLanguage(): string {
    if (typeof window === "undefined") return "en";
    return localStorage.getItem("language") || "en";
  }

  setAuth(access: string, refresh: string) {
    if (typeof window === "undefined") return;
    localStorage.setItem("access_token", access);
    localStorage.setItem("refresh_token", refresh);
  }

  clearAuth() {
    if (typeof window === "undefined") return;
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
  }

  isAuthenticated(): boolean {
    return !!this.getAccessToken();
  }

  private async refreshToken(): Promise<string> {
    const refresh = this.getRefreshToken();
    if (!refresh) throw new Error("No refresh token");
    const res = await axios.post(`${API_BASE}/auth/token/refresh/`, { refresh });
    const { access } = res.data;
    localStorage.setItem("access_token", access);
    return access;
  }

  // ------------------------------------------------------------------ //
  // Auth
  // ------------------------------------------------------------------ //
  async loginWithTelegramMiniApp(initData: string, language = "en"): Promise<AuthResponse> {
    const res = await this.client.post<AuthResponse>("/auth/telegram/mini-app/", {
      init_data: initData,
      language,
    });
    this.setAuth(res.data.access, res.data.refresh);
    return res.data;
  }

  async loginWithTelegramWidget(authData: Record<string, unknown>): Promise<AuthResponse> {
    const res = await this.client.post<AuthResponse>("/auth/telegram/", authData);
    this.setAuth(res.data.access, res.data.refresh);
    return res.data;
  }

  async logout() {
    try {
      await this.client.post("/auth/logout/", { refresh: this.getRefreshToken() });
    } finally {
      this.clearAuth();
    }
  }

  // ------------------------------------------------------------------ //
  // Users
  // ------------------------------------------------------------------ //
  async getMe() {
    return (await this.client.get("/users/me/")).data;
  }

  async updateMe(data: Partial<{ first_name: string; last_name: string; language: string; phone: string; email: string }>) {
    return (await this.client.patch("/users/me/update/", data)).data;
  }

  async getMyBusiness() {
    return (await this.client.get("/users/me/business/")).data;
  }

  async updateMyBusiness(data: FormData | Record<string, unknown>) {
    const isForm = data instanceof FormData;
    return (
      await this.client.post("/users/me/business/update/", data, {
        headers: isForm ? { "Content-Type": "multipart/form-data" } : {},
      })
    ).data;
  }

  // ------------------------------------------------------------------ //
  // Categories
  // ------------------------------------------------------------------ //
  async getCategories() {
    return (await this.client.get("/categories/")).data;
  }

  // ------------------------------------------------------------------ //
  // Places
  // ------------------------------------------------------------------ //
  async getPlaces(params?: Record<string, unknown>) {
    return (await this.client.get("/places/", { params })).data;
  }

  async getPlace(slug: string) {
    return (await this.client.get(`/places/${slug}/`)).data;
  }

  async getFeaturedPlaces() {
    return (await this.client.get("/places/featured/")).data;
  }

  async getTrendingPlaces() {
    return (await this.client.get("/places/trending/")).data;
  }

  async getNearbyPlaces(lat: number, lon: number, radius = 5) {
    return (await this.client.get("/places/nearby/", { params: { lat, lon, radius } })).data;
  }

  async getSimilarPlaces(slug: string) {
    return (await this.client.get(`/places/${slug}/similar/`)).data;
  }

  async searchPlaces(params: { q?: string; lat?: number; lon?: number; radius?: number; category?: string; city?: string; page?: number }) {
    return (await this.client.get("/search/", { params })).data;
  }

  async getSearchSuggestions(q: string) {
    return (await this.client.get("/search/suggestions/", { params: { q } })).data;
  }

  // Business place management
  async createPlace(data: FormData | Record<string, unknown>) {
    const isForm = data instanceof FormData;
    return (
      await this.client.post("/places/business/manage/", data, {
        headers: isForm ? { "Content-Type": "multipart/form-data" } : {},
      })
    ).data;
  }

  async updatePlace(id: number, data: Record<string, unknown>) {
    return (await this.client.patch(`/places/business/manage/${id}/`, data)).data;
  }

  async deletePlace(id: number) {
    return (await this.client.delete(`/places/business/manage/${id}/`)).data;
  }

  async uploadPlaceImages(placeId: number, images: File[]) {
    const form = new FormData();
    images.forEach((img) => form.append("images", img));
    return (
      await this.client.post(`/places/business/manage/${placeId}/images/`, form, {
        headers: { "Content-Type": "multipart/form-data" },
      })
    ).data;
  }

  async getMyPlaces() {
    return (await this.client.get("/places/business/manage/")).data;
  }

  // ------------------------------------------------------------------ //
  // Reviews
  // ------------------------------------------------------------------ //
  async getPlaceReviews(placeId: number, params?: Record<string, unknown>) {
    return (await this.client.get(`/reviews/`, { params: { place: placeId, ...params } })).data;
  }

  async createReview(placeId: number, data: { rating: number; text: string }) {
    return (await this.client.post(`/places/${placeId}/reviews/`, data)).data;
  }

  async updateReview(placeId: number, reviewId: number, data: { rating?: number; text?: string }) {
    return (await this.client.patch(`/places/${placeId}/reviews/${reviewId}/`, data)).data;
  }

  async deleteReview(placeId: number, reviewId: number) {
    return (await this.client.delete(`/places/${placeId}/reviews/${reviewId}/`)).data;
  }

  async getMyReviews() {
    return (await this.client.get("/reviews/mine/")).data;
  }

  // ------------------------------------------------------------------ //
  // Favorites
  // ------------------------------------------------------------------ //
  async getFavorites() {
    return (await this.client.get("/favorites/")).data;
  }

  async getFavoriteIds() {
    return (await this.client.get("/favorites/ids/")).data;
  }

  async toggleFavorite(placeId: number) {
    return (await this.client.post("/favorites/toggle/", { place_id: placeId })).data;
  }

  async checkFavorite(placeId: number) {
    return (await this.client.get(`/favorites/check/${placeId}/`)).data;
  }

  // ------------------------------------------------------------------ //
  // Notifications
  // ------------------------------------------------------------------ //
  async getNotifications() {
    return (await this.client.get("/notifications/")).data;
  }

  async getUnreadCount() {
    return (await this.client.get("/notifications/unread-count/")).data;
  }

  async markNotificationRead(id: number) {
    return (await this.client.post(`/notifications/${id}/read/`)).data;
  }

  async markAllRead() {
    return (await this.client.post("/notifications/read-all/")).data;
  }

  // ------------------------------------------------------------------ //
  // Analytics
  // ------------------------------------------------------------------ //
  async getBusinessAnalytics(days = 30, placeId?: number) {
    return (await this.client.get("/analytics/business/", { params: { days, place_id: placeId } })).data;
  }

  async getAdminAnalytics(days = 30) {
    return (await this.client.get("/analytics/admin/", { params: { days } })).data;
  }
}

export const api = new ApiClient();
