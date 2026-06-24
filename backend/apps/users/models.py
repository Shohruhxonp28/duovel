"""User models for DUOVEL."""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class UserRole(models.TextChoices):
    USER = "user", _("User")
    BUSINESS = "business", _("Business")
    ADMIN = "admin", _("Admin")
    SUPER_ADMIN = "super_admin", _("Super Admin")


class Language(models.TextChoices):
    UZBEK = "uz", _("Uzbek")
    RUSSIAN = "ru", _("Russian")
    ENGLISH = "en", _("English")


class UserManager(BaseUserManager):
    """Custom user manager for DUOVEL users."""

    def create_user(self, telegram_id: int, **extra_fields):
        if not telegram_id:
            raise ValueError(_("Telegram ID is required"))
        extra_fields.setdefault("role", UserRole.USER)
        user = self.model(telegram_id=telegram_id, **extra_fields)
        user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, username: str, email: str, password: str, **extra_fields):
        extra_fields.setdefault("role", UserRole.SUPER_ADMIN)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        user = self.model(
            username=username,
            email=self.normalize_email(email),
            **extra_fields,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom user model supporting Telegram-first authentication.

    Users can register via Telegram or traditional auth.
    """

    # Telegram fields
    telegram_id = models.BigIntegerField(
        _("Telegram ID"),
        unique=True,
        null=True,
        blank=True,
        db_index=True,
    )
    telegram_username = models.CharField(
        _("Telegram Username"),
        max_length=100,
        blank=True,
        null=True,
        db_index=True,
    )
    first_name = models.CharField(_("First Name"), max_length=150, blank=True)
    last_name = models.CharField(_("Last Name"), max_length=150, blank=True)
    photo_url = models.URLField(_("Profile Photo URL"), blank=True, null=True)

    # Traditional auth fields
    username = models.CharField(
        _("Username"),
        max_length=150,
        unique=True,
        null=True,
        blank=True,
    )
    email = models.EmailField(_("Email"), blank=True, null=True)
    phone = models.CharField(_("Phone"), max_length=20, blank=True, null=True)

    # Role
    role = models.CharField(
        _("Role"),
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.USER,
        db_index=True,
    )

    # Language preference
    language = models.CharField(
        _("Language"),
        max_length=5,
        choices=Language.choices,
        default=Language.ENGLISH,
    )

    # Status
    is_active = models.BooleanField(_("Active"), default=True)
    is_staff = models.BooleanField(_("Staff"), default=False)
    is_verified = models.BooleanField(_("Verified"), default=False)
    is_blocked = models.BooleanField(_("Blocked"), default=False)

    # Timestamps
    created_at = models.DateTimeField(_("Created At"), default=timezone.now)
    updated_at = models.DateTimeField(_("Updated At"), auto_now=True)
    last_seen = models.DateTimeField(_("Last Seen"), null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = "telegram_id"
    REQUIRED_FIELDS = ["username", "email"]

    class Meta:
        db_table = "users"
        verbose_name = _("User")
        verbose_name_plural = _("Users")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["telegram_id"]),
            models.Index(fields=["telegram_username"]),
            models.Index(fields=["role"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self) -> str:
        return self.full_name or self.telegram_username or f"User #{self.id}"

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def display_name(self) -> str:
        return self.full_name or self.telegram_username or f"User #{self.id}"

    @property
    def is_business_owner(self) -> bool:
        return self.role == UserRole.BUSINESS

    @property
    def is_admin_user(self) -> bool:
        return self.role in (UserRole.ADMIN, UserRole.SUPER_ADMIN)

    def update_last_seen(self) -> None:
        """Update user's last seen timestamp."""
        User.objects.filter(pk=self.pk).update(last_seen=timezone.now())


class BusinessProfile(models.Model):
    """Business profile for place owners."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="business_profile",
        verbose_name=_("User"),
    )
    business_name = models.CharField(_("Business Name"), max_length=255)
    business_name_uz = models.CharField(_("Business Name (Uz)"), max_length=255, blank=True)
    business_name_ru = models.CharField(_("Business Name (Ru)"), max_length=255, blank=True)

    description = models.TextField(_("Description"), blank=True)
    description_uz = models.TextField(_("Description (Uz)"), blank=True)
    description_ru = models.TextField(_("Description (Ru)"), blank=True)

    logo = models.ImageField(
        _("Logo"), upload_to="business/logos/", blank=True, null=True
    )
    cover_image = models.ImageField(
        _("Cover Image"), upload_to="business/covers/", blank=True, null=True
    )

    # Contact
    phone = models.CharField(_("Phone"), max_length=20, blank=True)
    email = models.EmailField(_("Email"), blank=True)
    website = models.URLField(_("Website"), blank=True)
    telegram = models.CharField(_("Telegram"), max_length=100, blank=True)
    instagram = models.CharField(_("Instagram"), max_length=100, blank=True)

    # Verification
    is_verified = models.BooleanField(_("Verified"), default=False)
    is_active = models.BooleanField(_("Active"), default=True)
    verification_document = models.FileField(
        _("Verification Document"),
        upload_to="business/documents/",
        blank=True,
        null=True,
    )
    verified_at = models.DateTimeField(_("Verified At"), null=True, blank=True)
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_businesses",
        verbose_name=_("Verified By"),
    )

    # Timestamps
    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated At"), auto_now=True)

    class Meta:
        db_table = "business_profiles"
        verbose_name = _("Business Profile")
        verbose_name_plural = _("Business Profiles")
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.business_name

    def get_name(self, language: str = "en") -> str:
        field = f"business_name_{language}"
        return getattr(self, field, None) or self.business_name


class UserActivityLog(models.Model):
    """Log of user activities for analytics."""

    ACTION_TYPES = [
        ("login", _("Login")),
        ("logout", _("Logout")),
        ("view_place", _("View Place")),
        ("search", _("Search")),
        ("favorite", _("Favorite")),
        ("review", _("Review")),
        ("profile_update", _("Profile Update")),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="activity_logs",
        verbose_name=_("User"),
    )
    action = models.CharField(_("Action"), max_length=50, choices=ACTION_TYPES)
    metadata = models.JSONField(_("Metadata"), default=dict, blank=True)
    ip_address = models.GenericIPAddressField(_("IP Address"), null=True, blank=True)
    user_agent = models.TextField(_("User Agent"), blank=True)
    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)

    class Meta:
        db_table = "user_activity_logs"
        verbose_name = _("User Activity Log")
        verbose_name_plural = _("User Activity Logs")
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "created_at"]),
            models.Index(fields=["action", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.user} - {self.action} at {self.created_at}"
