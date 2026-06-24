from django.db import migrations, models
import django.core.validators
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("places", "0001_initial"),
        ("users", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Review",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("rating", models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(5)], verbose_name="Rating")),
                ("text", models.TextField(blank=True, verbose_name="Review Text")),
                ("is_approved", models.BooleanField(db_index=True, default=True, verbose_name="Approved")),
                ("is_edited", models.BooleanField(default=False, verbose_name="Edited")),
                ("owner_response", models.TextField(blank=True, verbose_name="Owner Response")),
                ("owner_response_at", models.DateTimeField(blank=True, null=True, verbose_name="Owner Response At")),
                ("helpful_count", models.PositiveIntegerField(default=0, verbose_name="Helpful Count")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Created At")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Updated At")),
                ("place", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="reviews", to="places.place", verbose_name="Place")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="reviews", to="users.user", verbose_name="User")),
            ],
            options={"db_table": "reviews", "verbose_name": "Review", "verbose_name_plural": "Reviews", "ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="ReviewImage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("image", models.ImageField(upload_to="reviews/images/", verbose_name="Image")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Created At")),
                ("review", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="images", to="reviews.review", verbose_name="Review")),
            ],
            options={"db_table": "review_images", "verbose_name": "Review Image", "verbose_name_plural": "Review Images"},
        ),
        migrations.CreateModel(
            name="ReviewHelpful",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Created At")),
                ("review", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="helpful_votes", to="reviews.review", verbose_name="Review")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="helpful_votes", to="users.user", verbose_name="User")),
            ],
            options={"db_table": "review_helpful", "verbose_name": "Review Helpful Vote", "verbose_name_plural": "Review Helpful Votes"},
        ),
        migrations.AlterUniqueTogether(name="review", unique_together={("place", "user")}),
        migrations.AlterUniqueTogether(name="reviewhelpful", unique_together={("review", "user")}),
        migrations.AddIndex(model_name="review", index=models.Index(fields=["place", "is_approved"], name="reviews_place_approved_idx")),
        migrations.AddIndex(model_name="review", index=models.Index(fields=["user", "created_at"], name="reviews_user_created_idx")),
        migrations.AddIndex(model_name="review", index=models.Index(fields=["rating"], name="reviews_rating_idx")),
        migrations.AddConstraint(model_name="review", constraint=models.CheckConstraint(check=models.Q(rating__gte=1) & models.Q(rating__lte=5), name="review_rating_range")),
    ]
