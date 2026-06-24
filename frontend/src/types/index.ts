/**
 * DUOVEL Frontend Type Definitions
 */

export type Language = "uz" | "ru" | "en";

export type UserRole = "user" | "business" | "admin" | "super_admin";

export interface User {
  id: number;
  telegram_id: number | null;
  telegram_username: string | null;
  first_name: string;
  last_name: string;
  photo_url: string | null;
  email: string | null;
  phone: string | null;
  role: UserRole;
  language: Language;
  is_verified: boolean;
  is_blocked: boolean;
  display_name: string;
  full_name: string;
  has_business_profile: boolean;
  created_at: string;
  last_seen: string | null;
}

export interface BusinessProfile {
  id: number;
  user: UserPublic;
  business_name: string;
  business_name_uz: string;
  business_name_ru: string;
  description: string;
  logo_url: string | null;
  cover_url: string | null;
  phone: string;
  email: string;
  website: string;
  telegram: string;
  instagram: string;
  is_verified: boolean;
  is_active: boolean;
  verified_at: string | null;
  created_at: string;
}

export interface UserPublic {
  id: number;
  display_name: string;
  first_name: string;
  last_name: string;
  photo_url: string | null;
  telegram_username: string | null;
}

export interface Category {
  id: number;
  name: string;
  name_uz: string;
  name_ru: string;
  slug: string;
  description: string;
  icon: string;
  image: string | null;
  image_url: string | null;
  color: string;
  parent: number | null;
  is_active: boolean;
  is_featured: boolean;
  place_count: number;
  localized_name: string;
  localized_description: string;
  subcategories: Category[];
}

export interface PlaceImage {
  id: number;
  image: string;
  image_url: string | null;
  caption: string;
  is_primary: boolean;
  order: number;
  created_at: string;
}

export interface PlaceListItem {
  id: number;
  name: string;
  slug: string;
  localized_name: string;
  localized_address: string;
  category: number | null;
  category_name: string | null;
  city: string;
  address: string;
  latitude: string | null;
  longitude: string | null;
  rating: string;
  review_count: number;
  view_count: number;
  is_verified: boolean;
  is_featured: boolean;
  is_premium: boolean;
  price_range: number | null;
  phone: string;
  telegram: string;
  instagram: string;
  primary_image: string | null;
  distance_km: number | null;
  is_open_now: boolean | null;
  created_at: string;
}

export interface PlaceDetail extends PlaceListItem {
  name_uz: string;
  name_ru: string;
  description: string;
  description_uz: string;
  description_ru: string;
  localized_description: string;
  address_uz: string;
  address_ru: string;
  region: string;
  phone_secondary: string;
  email: string;
  website: string;
  working_hours: WorkingHours;
  favorite_count: number;
  status: string;
  is_active: boolean;
  price_range: number | null;
  tags: string[];
  images: PlaceImage[];
  category: Category | null;
  owner: UserPublic | null;
  is_favorited: boolean;
  updated_at: string;
}

export interface WorkingHours {
  mon?: DayHours;
  tue?: DayHours;
  wed?: DayHours;
  thu?: DayHours;
  fri?: DayHours;
  sat?: DayHours;
  sun?: DayHours;
}

export interface DayHours {
  open: string;
  close: string;
  closed: boolean;
}

export interface Review {
  id: number;
  place: number;
  user: UserPublic;
  rating: number;
  text: string;
  is_approved: boolean;
  is_edited: boolean;
  owner_response: string;
  owner_response_at: string | null;
  helpful_count: number;
  images: PlaceImage[];
  is_mine: boolean;
  is_helpful: boolean;
  created_at: string;
  updated_at: string;
}

export interface Favorite {
  id: number;
  place: PlaceListItem;
  created_at: string;
}

export interface Notification {
  id: number;
  type: string;
  title: string;
  message: string;
  localized_title: string;
  localized_message: string;
  related_place_id: number | null;
  related_review_id: number | null;
  metadata: Record<string, unknown>;
  is_read: boolean;
  read_at: string | null;
  created_at: string;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  total_pages: number;
  current_page: number;
  results: T[];
}

export interface AuthResponse {
  access: string;
  refresh: string;
  user: User;
  is_new_user: boolean;
}

export interface ApiError {
  success: false;
  error: {
    status_code: number;
    message: string;
    details: Record<string, unknown>;
  };
}
