from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.CreateModel(
            name="User",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("password", models.CharField(max_length=128, verbose_name="password")),
                ("last_login", models.DateTimeField(blank=True, null=True, verbose_name="last login")),
                ("is_superuser", models.BooleanField(default=False, verbose_name="superuser status")),
                ("telegram_id", models.BigIntegerField(db_index=True, null=True, blank=True, unique=True, verbose_name="Telegram ID")),
                ("telegram_username", models.CharField(blank=True, db_index=True, max_length=100, null=True, verbose_name="Telegram Username")),
                ("first_name", models.CharField(blank=True, max_length=150, verbose_name="First Name")),
                ("last_name", models.CharField(blank=True, max_length=150, verbose_name="Last Name")),
                ("photo_url", models.URLField(blank=True, null=True, verbose_name="Profile Photo URL")),
                ("username", models.CharField(blank=True, max_length=150, null=True, unique=True, verbose_name="Username")),
                ("email", models.EmailField(blank=True, max_length=254, null=True, verbose_name="Email")),
                ("phone", models.CharField(blank=True, max_length=20, null=True, verbose_name="Phone")),
                ("role", models.CharField(choices=[("user", "User"), ("business", "Business"), ("admin", "Admin"), ("super_admin", "Super Admin")], db_index=True, default="user", max_length=20, verbose_name="Role")),
                ("language", models.CharField(choices=[("uz", "Uzbek"), ("ru", "Russian"), ("en", "English")], default="en", max_length=5, verbose_name="Language")),
                ("is_active", models.BooleanField(default=True, verbose_name="Active")),
                ("is_staff", models.BooleanField(default=False, verbose_name="Staff")),
                ("is_verified", models.BooleanField(default=False, verbose_name="Verified")),
                ("is_blocked", models.BooleanField(default=False, verbose_name="Blocked")),
                ("created_at", models.DateTimeField(default=django.utils.timezone.now, verbose_name="Created At")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Updated At")),
                ("last_seen", models.DateTimeField(blank=True, null=True, verbose_name="Last Seen")),
                ("groups", models.ManyToManyField(blank=True, related_name="user_set", related_query_name="user", to="auth.group", verbose_name="groups")),
                ("user_permissions", models.ManyToManyField(blank=True, related_name="user_set", related_query_name="user", to="auth.permission", verbose_name="user permissions")),
            ],
            options={"db_table": "users", "verbose_name": "User", "verbose_name_plural": "Users", "ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="BusinessProfile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("business_name", models.CharField(max_length=255, verbose_name="Business Name")),
                ("business_name_uz", models.CharField(blank=True, max_length=255, verbose_name="Business Name (Uz)")),
                ("business_name_ru", models.CharField(blank=True, max_length=255, verbose_name="Business Name (Ru)")),
                ("description", models.TextField(blank=True, verbose_name="Description")),
                ("description_uz", models.TextField(blank=True, verbose_name="Description (Uz)")),
                ("description_ru", models.TextField(blank=True, verbose_name="Description (Ru)")),
                ("logo", models.ImageField(blank=True, null=True, upload_to="business/logos/", verbose_name="Logo")),
                ("cover_image", models.ImageField(blank=True, null=True, upload_to="business/covers/", verbose_name="Cover Image")),
                ("phone", models.CharField(blank=True, max_length=20, verbose_name="Phone")),
                ("email", models.EmailField(blank=True, max_length=254, verbose_name="Email")),
                ("website", models.URLField(blank=True, verbose_name="Website")),
                ("telegram", models.CharField(blank=True, max_length=100, verbose_name="Telegram")),
                ("instagram", models.CharField(blank=True, max_length=100, verbose_name="Instagram")),
                ("is_verified", models.BooleanField(default=False, verbose_name="Verified")),
                ("is_active", models.BooleanField(default=True, verbose_name="Active")),
                ("verification_document", models.FileField(blank=True, null=True, upload_to="business/documents/", verbose_name="Verification Document")),
                ("verified_at", models.DateTimeField(blank=True, null=True, verbose_name="Verified At")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Created At")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="Updated At")),
                ("user", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="business_profile", to="users.user", verbose_name="User")),
                ("verified_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="verified_businesses", to="users.user", verbose_name="Verified By")),
            ],
            options={"db_table": "business_profiles", "verbose_name": "Business Profile", "verbose_name_plural": "Business Profiles", "ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="UserActivityLog",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("action", models.CharField(choices=[("login", "Login"), ("logout", "Logout"), ("view_place", "View Place"), ("search", "Search"), ("favorite", "Favorite"), ("review", "Review"), ("profile_update", "Profile Update")], max_length=50, verbose_name="Action")),
                ("metadata", models.JSONField(blank=True, default=dict, verbose_name="Metadata")),
                ("ip_address", models.GenericIPAddressField(blank=True, null=True, verbose_name="IP Address")),
                ("user_agent", models.TextField(blank=True, verbose_name="User Agent")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Created At")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="activity_logs", to="users.user", verbose_name="User")),
            ],
            options={"db_table": "user_activity_logs", "verbose_name": "User Activity Log", "verbose_name_plural": "User Activity Logs", "ordering": ["-created_at"]},
        ),
        migrations.AddIndex(model_name="user", index=models.Index(fields=["telegram_id"], name="users_telegram_id_idx")),
        migrations.AddIndex(model_name="user", index=models.Index(fields=["telegram_username"], name="users_telegram_username_idx")),
        migrations.AddIndex(model_name="user", index=models.Index(fields=["role"], name="users_role_idx")),
        migrations.AddIndex(model_name="user", index=models.Index(fields=["created_at"], name="users_created_at_idx")),
    ]
