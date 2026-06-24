from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("places", "0001_initial"),
        ("users", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="PlaceView",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("ip_address", models.GenericIPAddressField(blank=True, null=True, verbose_name="IP Address")),
                ("user_agent", models.TextField(blank=True, verbose_name="User Agent")),
                ("referrer", models.URLField(blank=True, verbose_name="Referrer")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Created At")),
                ("place", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="view_events", to="places.place", verbose_name="Place")),
                ("user", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="place_views", to="users.user", verbose_name="User")),
            ],
            options={"db_table": "place_views", "verbose_name": "Place View", "verbose_name_plural": "Place Views", "ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="DailyPlaceStat",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("date", models.DateField(db_index=True, verbose_name="Date")),
                ("views", models.PositiveIntegerField(default=0, verbose_name="Views")),
                ("unique_views", models.PositiveIntegerField(default=0, verbose_name="Unique Views")),
                ("favorites_added", models.PositiveIntegerField(default=0, verbose_name="Favorites Added")),
                ("favorites_removed", models.PositiveIntegerField(default=0, verbose_name="Favorites Removed")),
                ("reviews_added", models.PositiveIntegerField(default=0, verbose_name="Reviews Added")),
                ("avg_rating", models.DecimalField(decimal_places=2, default=0, max_digits=3, verbose_name="Avg Rating")),
                ("place", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="daily_stats", to="places.place", verbose_name="Place")),
            ],
            options={"db_table": "daily_place_stats", "verbose_name": "Daily Place Stat", "verbose_name_plural": "Daily Place Stats", "ordering": ["-date"]},
        ),
        migrations.CreateModel(
            name="PlatformStat",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("date", models.DateField(unique=True, verbose_name="Date")),
                ("total_users", models.PositiveIntegerField(default=0, verbose_name="Total Users")),
                ("new_users", models.PositiveIntegerField(default=0, verbose_name="New Users")),
                ("active_users", models.PositiveIntegerField(default=0, verbose_name="Active Users")),
                ("total_places", models.PositiveIntegerField(default=0, verbose_name="Total Places")),
                ("new_places", models.PositiveIntegerField(default=0, verbose_name="New Places")),
                ("total_reviews", models.PositiveIntegerField(default=0, verbose_name="Total Reviews")),
                ("new_reviews", models.PositiveIntegerField(default=0, verbose_name="New Reviews")),
                ("total_searches", models.PositiveIntegerField(default=0, verbose_name="Total Searches")),
            ],
            options={"db_table": "platform_stats", "verbose_name": "Platform Stat", "verbose_name_plural": "Platform Stats", "ordering": ["-date"]},
        ),
        migrations.AlterUniqueTogether(name="dailyplacestat", unique_together={("place", "date")}),
        migrations.AddIndex(model_name="placeview", index=models.Index(fields=["place", "created_at"], name="place_views_place_idx")),
        migrations.AddIndex(model_name="placeview", index=models.Index(fields=["user", "created_at"], name="place_views_user_idx")),
    ]
