"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, X, Upload } from "lucide-react";
import toast from "react-hot-toast";
import { api } from "@/lib/api";
import { useTranslation } from "@/i18n/useTranslation";
import { Header } from "@/components/layout/Header";
import { BottomNav } from "@/components/layout/BottomNav";

interface PlaceFormData {
  name: string;
  name_uz: string;
  name_ru: string;
  description: string;
  category: string;
  address: string;
  city: string;
  latitude: string;
  longitude: string;
  phone: string;
  website: string;
  telegram: string;
  instagram: string;
  price_range: string;
}

const INITIAL: PlaceFormData = {
  name: "", name_uz: "", name_ru: "",
  description: "", category: "", address: "",
  city: "Tashkent", latitude: "", longitude: "",
  phone: "", website: "", telegram: "", instagram: "",
  price_range: "",
};

export default function NewPlacePage() {
  const { t } = useTranslation();
  const router = useRouter();
  const queryClient = useQueryClient();
  const [form, setForm] = useState<PlaceFormData>(INITIAL);
  const [images, setImages] = useState<File[]>([]);
  const [imagePreviews, setImagePreviews] = useState<string[]>([]);

  const { data: categories } = useQuery({
    queryKey: ["categories"],
    queryFn: api.getCategories,
  });

  const createMutation = useMutation({
    mutationFn: async () => {
      const payload: Record<string, unknown> = { ...form };
      if (payload.price_range === "") delete payload.price_range;
      if (payload.latitude === "") delete payload.latitude;
      if (payload.longitude === "") delete payload.longitude;
      if (payload.category === "") delete payload.category;

      const place = await api.createPlace(payload);

      if (images.length > 0) {
        try {
          await api.uploadPlaceImages(place.id, images);
        } catch {
          toast.error("Place created but image upload failed.");
        }
      }
      return place;
    },
    onSuccess: (place) => {
      toast.success("Place submitted for review!");
      queryClient.invalidateQueries({ queryKey: ["my-places"] });
      router.push("/business");
    },
    onError: (err: any) => {
      const msg = err?.response?.data?.error?.message || "Failed to create place.";
      toast.error(msg);
    },
  });

  const handleChange = (field: keyof PlaceFormData, value: string) => {
    setForm((f) => ({ ...f, [field]: value }));
  };

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || []);
    const newFiles = [...images, ...files].slice(0, 10);
    setImages(newFiles);
    const previews = newFiles.map((f) => URL.createObjectURL(f));
    setImagePreviews(previews);
  };

  const removeImage = (i: number) => {
    const newFiles = images.filter((_, idx) => idx !== i);
    const newPreviews = imagePreviews.filter((_, idx) => idx !== i);
    setImages(newFiles);
    setImagePreviews(newPreviews);
  };

  return (
    <main className="min-h-screen pb-20">
      <Header title={t("business.add_place")} showSearch={false} showNotifications={false} />

      <div className="px-4 py-5 space-y-5">
        {/* Name */}
        <div className="space-y-3">
          <h2 className="font-semibold text-sm text-slate-500 uppercase tracking-wide">Name</h2>
          <input className="input-base" placeholder="Name (English) *" value={form.name} onChange={(e) => handleChange("name", e.target.value)} />
          <input className="input-base" placeholder="Nomi (O'zbek)" value={form.name_uz} onChange={(e) => handleChange("name_uz", e.target.value)} />
          <input className="input-base" placeholder="Название (Русский)" value={form.name_ru} onChange={(e) => handleChange("name_ru", e.target.value)} />
        </div>

        {/* Category */}
        <div>
          <h2 className="font-semibold text-sm text-slate-500 uppercase tracking-wide mb-2">Category</h2>
          <select className="input-base" value={form.category} onChange={(e) => handleChange("category", e.target.value)}>
            <option value="">Select category</option>
            {(categories?.results ?? []).map((cat: { id: number; name: string; localized_name: string }) => (
              <option key={cat.id} value={cat.id}>{cat.localized_name || cat.name}</option>
            ))}
          </select>
        </div>

        {/* Description */}
        <div>
          <h2 className="font-semibold text-sm text-slate-500 uppercase tracking-wide mb-2">Description</h2>
          <textarea
            className="input-base resize-none"
            rows={4}
            placeholder="Describe your place..."
            value={form.description}
            onChange={(e) => handleChange("description", e.target.value)}
          />
        </div>

        {/* Location */}
        <div className="space-y-3">
          <h2 className="font-semibold text-sm text-slate-500 uppercase tracking-wide">Location</h2>
          <input className="input-base" placeholder="Address" value={form.address} onChange={(e) => handleChange("address", e.target.value)} />
          <input className="input-base" placeholder="City" value={form.city} onChange={(e) => handleChange("city", e.target.value)} />
          <div className="grid grid-cols-2 gap-3">
            <input className="input-base" placeholder="Latitude (e.g. 41.299)" value={form.latitude} onChange={(e) => handleChange("latitude", e.target.value)} />
            <input className="input-base" placeholder="Longitude (e.g. 69.240)" value={form.longitude} onChange={(e) => handleChange("longitude", e.target.value)} />
          </div>
        </div>

        {/* Contact */}
        <div className="space-y-3">
          <h2 className="font-semibold text-sm text-slate-500 uppercase tracking-wide">Contact</h2>
          <input className="input-base" placeholder="Phone (+998 XX XXX XX XX)" value={form.phone} onChange={(e) => handleChange("phone", e.target.value)} />
          <input className="input-base" placeholder="Website (https://...)" value={form.website} onChange={(e) => handleChange("website", e.target.value)} />
          <input className="input-base" placeholder="Telegram (@username)" value={form.telegram} onChange={(e) => handleChange("telegram", e.target.value)} />
          <input className="input-base" placeholder="Instagram (@username)" value={form.instagram} onChange={(e) => handleChange("instagram", e.target.value)} />
        </div>

        {/* Price range */}
        <div>
          <h2 className="font-semibold text-sm text-slate-500 uppercase tracking-wide mb-2">Price Range</h2>
          <select className="input-base" value={form.price_range} onChange={(e) => handleChange("price_range", e.target.value)}>
            <option value="">Not specified</option>
            <option value="1">₽ Budget</option>
            <option value="2">₽₽ Mid-range</option>
            <option value="3">₽₽₽ Upscale</option>
            <option value="4">₽₽₽₽ Fine Dining</option>
          </select>
        </div>

        {/* Images */}
        <div>
          <h2 className="font-semibold text-sm text-slate-500 uppercase tracking-wide mb-2">Photos</h2>
          <div className="flex flex-wrap gap-2">
            {imagePreviews.map((src, i) => (
              <div key={i} className="relative w-20 h-20 rounded-xl overflow-hidden">
                <img src={src} alt="" className="w-full h-full object-cover" />
                <button
                  onClick={() => removeImage(i)}
                  className="absolute top-1 right-1 w-5 h-5 bg-black/60 rounded-full flex items-center justify-center"
                >
                  <X size={12} className="text-white" />
                </button>
              </div>
            ))}
            {imagePreviews.length < 10 && (
              <label className="w-20 h-20 rounded-xl border-2 border-dashed border-slate-300 dark:border-slate-600 flex flex-col items-center justify-center cursor-pointer hover:border-brand-400 transition-colors">
                <Upload size={18} className="text-slate-400" />
                <span className="text-[10px] text-slate-400 mt-1">Add</span>
                <input type="file" accept="image/*" multiple className="hidden" onChange={handleImageSelect} />
              </label>
            )}
          </div>
        </div>

        {/* Submit */}
        <button
          onClick={() => {
            if (!form.name.trim()) { toast.error("Name is required."); return; }
            createMutation.mutate();
          }}
          disabled={createMutation.isPending}
          className="btn-primary w-full py-3 text-base"
        >
          {createMutation.isPending ? "Submitting..." : "Submit for Review"}
        </button>

        <p className="text-xs text-center text-slate-400">
          Your place will be reviewed by our team before going live.
        </p>
      </div>

      <BottomNav />
    </main>
  );
}
