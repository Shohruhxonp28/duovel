from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Category",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100, verbose_name="Name")),
                ("name_uz", models.CharField(blank=True, max_length=100, verbose_name="Name (Uzbek)")),
                ("name_ru", models.CharField(blank=True, max_length=100, verbose_name="Name (Russian)")),
                ("slug", models.SlugField(db_index=True, max_length=120, unique=True, verbose_name="Slug")),
                ("description", models.TextField(blank=True, verbose_name="Description")),
                ("description_uz", models.TextField(blank=True, verbose_name="Description (Uzbek)")),
                ("description_ru", models.TextField(blank=True, verbose_name="Description (Russian)")),
                ("icon", models.CharField(blank=True, max_length=100, verbose_name="Icon")),
                ("image", models.ImageField(blank=True, null=True, upload_to="categories/", verbose_name="Image")),
                ("color", models.CharField(blank=True, default="#6366f1", max_length=7, verbose_name="Color")),
                ("order", models.PositiveIntegerField(default=0, verbose_name="Order")),
                ("is_active", models.BooleanField(default=True, verbose_name="Active")),
                ("is_featured", models.BooleanField(default=False, verbose_name="Featured")),
                ("place_count", models.PositiveIntegerField(default=0, verbose_name="Place Count")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Created At")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Updated At")),
                ("parent", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="subcategories", to="categories.category", verbose_name="Parent Category")),
            ],
            options={"db_table": "categories", "verbose_name": "Category", "verbose_name_plural": "Categories", "ordering": ["order", "name"]},
        ),
        migrations.AddIndex(model_name="category", index=models.Index(fields=["slug"], name="categories_slug_idx")),
        migrations.AddIndex(model_name="category", index=models.Index(fields=["is_active", "order"], name="categories_active_order_idx")),
        migrations.AddIndex(model_name="category", index=models.Index(fields=["parent"], name="categories_parent_idx")),
    ]
