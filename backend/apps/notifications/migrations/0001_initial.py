from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("users", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Notification",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("type", models.CharField(choices=[("review", "New Review"), ("review_response", "Review Response"), ("place_approved", "Place Approved"), ("place_rejected", "Place Rejected"), ("business_approved", "Business Approved"), ("system", "System Message"), ("promo", "Promotion")], db_index=True, default="system", max_length=30, verbose_name="Type")),
                ("title", models.CharField(max_length=255, verbose_name="Title")),
                ("title_uz", models.CharField(blank=True, max_length=255, verbose_name="Title (Uz)")),
                ("title_ru", models.CharField(blank=True, max_length=255, verbose_name="Title (Ru)")),
                ("message", models.TextField(verbose_name="Message")),
                ("message_uz", models.TextField(blank=True, verbose_name="Message (Uz)")),
                ("message_ru", models.TextField(blank=True, verbose_name="Message (Ru)")),
                ("related_place_id", models.PositiveIntegerField(blank=True, null=True, verbose_name="Related Place ID")),
                ("related_review_id", models.PositiveIntegerField(blank=True, null=True, verbose_name="Related Review ID")),
                ("metadata", models.JSONField(blank=True, default=dict, verbose_name="Metadata")),
                ("is_read", models.BooleanField(db_index=True, default=False, verbose_name="Read")),
                ("read_at", models.DateTimeField(blank=True, null=True, verbose_name="Read At")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Created At")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="notifications", to="users.user", verbose_name="User")),
            ],
            options={"db_table": "notifications", "verbose_name": "Notification", "verbose_name_plural": "Notifications", "ordering": ["-created_at"]},
        ),
        migrations.AddIndex(model_name="notification", index=models.Index(fields=["user", "is_read"], name="notif_user_read_idx")),
        migrations.AddIndex(model_name="notification", index=models.Index(fields=["user", "created_at"], name="notif_user_created_idx")),
    ]
