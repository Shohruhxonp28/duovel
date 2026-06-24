from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVectorField
from django.db import migrations, models
import django.core.validators
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("categories", "0001_initial"),
        ("users", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Place",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(db_index=True, max_length=255, verbose_name="Name")),
                ("name_uz", models.CharField(blank=True, max_length=255, verbose_name="Name (Uzbek)")),
                ("name_ru", models.CharField(blank=True, max_length=255, verbose_name="Name (Russian)")),
                ("slug", models.SlugField(db_index=True, max_length=300, unique=True, verbose_name="Slug")),
                ("description", models.TextField(blank=True, verbose_name="Description")),
                ("description_uz", models.TextField(blank=True, verbose_name="Description (Uzbek)")),
                ("description_ru", models.TextField(blank=True, verbose_name="Description (Russian)")),
                ("address", models.CharField(blank=True, max_length=500, verbose_name="Address")),
                ("address_uz", models.CharField(blank=True, max_length=500, verbose_name="Address (Uzbek)")),
                ("address_ru", models.CharField(blank=True, max_length=500, verbose_name="Address (Russian)")),
                ("city", models.CharField(db_index=True, default="Tashkent", max_length=100, verbose_name="City")),
                ("region", models.CharField(blank=True, max_length=100, verbose_name="Region")),
                ("latitude", models.DecimalField(blank=True, decimal_places=7, max_digits=10, null=True, verbose_name="Latitude")),
                ("longitude", models.DecimalField(blank=True, decimal_places=7, max_digits=10, null=True, verbose_name="Longitude")),
                ("phone", models.CharField(blank=True, max_length=30, verbose_name="Phone")),
                ("phone_secondary", models.CharField(blank=True, max_length=30, verbose_name="Secondary Phone")),
                ("email", models.EmailField(blank=True, max_length=254, verbose_name="Email")),
                ("website", models.URLField(blank=True, verbose_name="Website")),
                ("telegram", models.CharField(blank=True, max_length=100, verbose_name="Telegram")),
                ("instagram", models.CharField(blank=True, max_length=100, verbose_name="Instagram")),
                ("working_hours", models.JSONField(blank=True, default=dict, verbose_name="Working Hours")),
                ("rating", models.DecimalField(db_index=True, decimal_places=2, default=0.0, max_digits=3, validators=[django.core.validators.MinValueValidator(0), django.core.validators.MaxValueValidator(5)], verbose_name="Rating")),
                ("review_count", models.PositiveIntegerField(default=0, verbose_name="Review Count")),
                ("view_count", models.PositiveIntegerField(default=0, verbose_name="View Count")),
                ("favorite_count", models.PositiveIntegerField(default=0, verbose_name="Favorite Count")),
                ("status", models.CharField(choices=[("pending", "Pending Review"), ("approved", "Approved"), ("rejected", "Rejected"), ("suspended", "Suspended")], db_index=True, default="pending", max_length=20, verbose_name="Status")),
                ("is_verified", models.BooleanField(default=False, verbose_name="Verified")),
                ("is_active", models.BooleanField(db_index=True, default=True, verbose_name="Active")),
                ("is_featured", models.BooleanField(db_index=True, default=False, verbose_name="Featured")),
                ("is_premium", models.BooleanField(default=False, verbose_name="Premium")),
                ("rejection_reason", models.TextField(blank=True, verbose_name="Rejection Reason")),
                ("search_vector", SearchVectorField(blank=True, null=True)),
                ("price_range", models.PositiveSmallIntegerField(blank=True, choices=[(1, "₽ Budget"), (2, "₽₽ Mid-range"), (3, "₽₽₽ Upscale"), (4, "₽₽₽₽ Fine dining")], null=True, verbose_name="Price Range")),
                ("tags", models.JSONField(blank=True, default=list, verbose_name="Tags")),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="Created At")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Updated At")),
                ("reviewed_at", models.DateTimeField(blank=True, null=True, verbose_name="Reviewed At")),
                ("category", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="places", to="categories.category", verbose_name="Category")),
                ("owner", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="owned_places", to="users.user", verbose_name="Owner")),
                ("reviewed_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="reviewed_places", to="users.user", verbose_name="Reviewed By")),
            ],
            options={"db_table": "places", "verbose_name": "Place", "verbose_name_plural": "Places", "ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="PlaceImage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("image", models.ImageField(upload_to="places/images/", verbose_name="Image")),
                ("caption", models.CharField(blank=True, max_length=255, verbose_name="Caption")),
                ("is_primary", models.BooleanField(default=False, verbose_name="Primary")),
                ("order", models.PositiveIntegerField(default=0, verbose_name="Order")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Created At")),
                ("place", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="images", to="places.place", verbose_name="Place")),
                ("uploaded_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="uploaded_images", to="users.user", verbose_name="Uploaded By")),
            ],
            options={"db_table": "place_images", "verbose_name": "Place Image", "verbose_name_plural": "Place Images", "ordering": ["order", "-is_primary", "-created_at"]},
        ),
        migrations.CreateModel(
            name="SearchHistory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("query", models.CharField(max_length=500, verbose_name="Query")),
                ("results_count", models.PositiveIntegerField(default=0, verbose_name="Results Count")),
                ("ip_address", models.GenericIPAddressField(blank=True, null=True, verbose_name="IP Address")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Created At")),
                ("category", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="search_history", to="categories.category", verbose_name="Category")),
                ("user", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="search_history", to="users.user", verbose_name="User")),
            ],
            options={"db_table": "search_history", "verbose_name": "Search History", "verbose_name_plural": "Search History", "ordering": ["-created_at"]},
        ),
        migrations.AddIndex(model_name="place", index=models.Index(fields=["slug"], name="places_slug_idx")),
        migrations.AddIndex(model_name="place", index=models.Index(fields=["status", "is_active"], name="places_status_active_idx")),
        migrations.AddIndex(model_name="place", index=models.Index(fields=["category"], name="places_category_idx")),
        migrations.AddIndex(model_name="place", index=models.Index(fields=["owner"], name="places_owner_idx")),
        migrations.AddIndex(model_name="place", index=models.Index(fields=["latitude", "longitude"], name="places_latlon_idx")),
        migrations.AddIndex(model_name="place", index=models.Index(fields=["rating"], name="places_rating_idx")),
        migrations.AddIndex(model_name="place", index=models.Index(fields=["is_featured", "is_active"], name="places_featured_active_idx")),
        migrations.AddIndex(model_name="place", index=models.Index(fields=["city"], name="places_city_idx")),
        migrations.AddIndex(model_name="place", index=GinIndex(fields=["search_vector"], name="place_search_vector_idx")),
        migrations.AddIndex(model_name="place", index=GinIndex(fields=["tags"], name="place_tags_idx")),
        migrations.AddConstraint(model_name="place", constraint=models.CheckConstraint(check=models.Q(rating__gte=0) & models.Q(rating__lte=5), name="place_rating_range")),
        migrations.AddIndex(model_name="placeimage", index=models.Index(fields=["place", "is_primary"], name="place_images_primary_idx")),
        migrations.AddIndex(model_name="searchhistory", index=models.Index(fields=["user", "created_at"], name="search_history_user_idx")),
        migrations.AddIndex(model_name="searchhistory", index=models.Index(fields=["query"], name="search_history_query_idx")),
    ]
