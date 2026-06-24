"""Management command to seed the database with initial data."""
from django.core.management.base import BaseCommand
from django.utils.text import slugify


class Command(BaseCommand):
    help = "Seed database with initial categories and demo data"

    def handle(self, *args, **options):
        self._seed_categories()
        self.stdout.write(self.style.SUCCESS("Database seeded successfully."))

    def _seed_categories(self):
        from apps.categories.models import Category

        categories = [
            {"name": "Restaurants", "name_uz": "Restoranlar", "name_ru": "Рестораны",
             "icon": "🍽️", "color": "#ef4444", "order": 1},
            {"name": "Cafés & Coffee", "name_uz": "Kafe va Qahvaxonalar", "name_ru": "Кафе и Кофейни",
             "icon": "☕", "color": "#f97316", "order": 2},
            {"name": "Hotels", "name_uz": "Mehmonxonalar", "name_ru": "Отели",
             "icon": "🏨", "color": "#3b82f6", "order": 3},
            {"name": "Attractions", "name_uz": "Diqqatga sazovor joylar", "name_ru": "Достопримечательности",
             "icon": "🏛️", "color": "#8b5cf6", "order": 4},
            {"name": "Shopping", "name_uz": "Savdo", "name_ru": "Шопинг",
             "icon": "🛍️", "color": "#ec4899", "order": 5},
            {"name": "Parks & Nature", "name_uz": "Parklar va tabiat", "name_ru": "Парки и природа",
             "icon": "🌿", "color": "#22c55e", "order": 6},
            {"name": "Entertainment", "name_uz": "Ko'ngilochar joylar", "name_ru": "Развлечения",
             "icon": "🎭", "color": "#f59e0b", "order": 7},
            {"name": "Health & Wellness", "name_uz": "Salomatlik va farovonlik", "name_ru": "Здоровье",
             "icon": "💆", "color": "#06b6d4", "order": 8},
            {"name": "Education", "name_uz": "Ta'lim", "name_ru": "Образование",
             "icon": "📚", "color": "#6366f1", "order": 9},
            {"name": "Services", "name_uz": "Xizmatlar", "name_ru": "Услуги",
             "icon": "🔧", "color": "#64748b", "order": 10},
        ]

        created = 0
        for cat_data in categories:
            slug = slugify(cat_data["name"])
            _, was_created = Category.objects.get_or_create(
                slug=slug,
                defaults={**cat_data, "is_active": True, "is_featured": cat_data["order"] <= 6},
            )
            if was_created:
                created += 1

        self.stdout.write(f"  Created {created} categories (skipped existing).")
