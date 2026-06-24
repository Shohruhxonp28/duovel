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
            name="Favorite",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Created At")),
                ("place", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="favorites", to="places.place", verbose_name="Place")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="favorites", to="users.user", verbose_name="User")),
            ],
            options={"db_table": "favorites", "verbose_name": "Favorite", "verbose_name_plural": "Favorites", "ordering": ["-created_at"]},
        ),
        migrations.AlterUniqueTogether(name="favorite", unique_together={("user", "place")}),
        migrations.AddIndex(model_name="favorite", index=models.Index(fields=["user", "created_at"], name="favorites_user_created_idx")),
        migrations.AddIndex(model_name="favorite", index=models.Index(fields=["place"], name="favorites_place_idx")),
    ]
