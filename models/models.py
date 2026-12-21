from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.hashers import make_password
# Create your models here.
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator

class Category(models.Model):
    name = models.CharField(max_length=20, null=True)

    class Meta:
        db_table = 'category'
        verbose_name = 'category'
        verbose_name_plural = 'categories'


class User(AbstractUser):
    db_table = 'Users'
    # this comes and wel
    stripe_account_id = models.CharField(
        max_length=255,
        unique=True,null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    gender = models.CharField(max_length=10, blank=True, null=True)
    birthdate = models.DateField(blank=True, null=True)

    class Meta:
        db_table = 'users'
        ordering = ['created_at']  # this creates
        verbose_name = 'users'
        verbose_name_plural = 'users'
        # unique_together = ('firstname', 'lastname'♦


class Webinar(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    title_image = models.ImageField(upload_to='webinar_images/', null=False)
    hosted_at = models.DateTimeField(null=False)
    link = models.URLField(null=False)
    stripe_price_id = models.CharField(
        max_length=255,
        unique=True,null=True
    )
    stripe_product_id = models.CharField(
        max_length=255,
        unique=True,null=True
    )
    ticket_expiration = models.DateTimeField(null=False)
    type = models.CharField(max_length=20, choices=[('public', 'Public'), ('private', 'Private')], null=False)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)
    stock = models.PositiveIntegerField(blank=False, null=False)
    category = models.ManyToManyField(Category)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'webinar'
        ordering = ['created_at']  # this creates
        verbose_name = 'webinar'
        verbose_name_plural = 'webinars'


class Site_Settings(models.Model):
    key = models.CharField(max_length=100, unique=True)
    value = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'site_settings'
        ordering = ['created_at']  # this creates
        verbose_name = 'site_settings'
        verbose_name_plural = 'site_settings'


# Create your models here.
class Ticket(models.Model):
    user_id = models.ForeignKey(User, on_delete=models.CASCADE)
    webinar_id = models.ForeignKey(Webinar, on_delete=models.CASCADE)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    webinar_hosted = models.BooleanField(null=True)
    class Meta:
        db_table = 'ticket'
        ordering = ['created_at']  # this creates
        verbose_name = 'ticket'
        verbose_name_plural = 'tickets'


from enum import Enum


class Type(models.Model):
    name = models.CharField(max_length=20)

    class Meta:
        db_table = 'type'
        verbose_name = 'type'
        verbose_name_plural = 'types'


class Role_webinar(Enum):
    PARTICIPANT = 'PARTICIPANT'
    HOST = 'HOST'
    SPEAKER = 'SPEAKER'
    HOST_SPEAKER = 'HOST_SPEAKER'

    @classmethod
    def choices(cls):
        return [(key.value, key.name.capitalize()) for key in cls]


class Webinar_User(models.Model):
    user_id = models.ForeignKey(User, on_delete=models.CASCADE)
    webinar_id = models.ForeignKey(Webinar, on_delete=models.CASCADE)
    role = models.CharField(
        max_length=20,
        choices=Role_webinar.choices(),
        default=Role_webinar.PARTICIPANT.value,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user_id', 'webinar_id'], name='unique_webinar_user')
        ]
        db_table = 'webinar_user'
        verbose_name = 'webinar_user'
        verbose_name_plural = 'webinar_users'


class Plan(models.Model):
    INTERVAL_CHOICES = (
        ("month", "Monthly"),
        ("year", "Yearly"),
    )

    name = models.CharField(max_length=100)
    look_up_key = models.CharField(max_length=100,unique=True,null=True)
    description = models.TextField(blank=True)

    # Stripe Price ID (created in Stripe Dashboard)
    stripe_price_id = models.CharField(
        max_length=255,
        unique=True
    )
    stripe_product_id = models.CharField(
        max_length=255,
        unique=True,null=True
    )
    benefit = models.TextField()
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    currency = models.CharField(
        max_length=10,
        default="usd"
    )

    interval = models.CharField(
        max_length=20,
        choices=INTERVAL_CHOICES,
        default="month"
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.name


    class Meta:
        db_table = 'plan'
        verbose_name = 'plan'
        verbose_name_plural = 'plan'
class Subscription(models.Model):
    STATUS_CHOICES = (
        ("active", "Active"),
        ("trialing", "Trialing"),
        ("past_due", "Past Due"),
        ("canceled", "Canceled"),
        ("unpaid", "Unpaid"),
        ("incomplete", "Incomplete"),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="subscriptions"
    )

    plan = models.ForeignKey(
        Plan,
        on_delete=models.PROTECT,
        related_name="subscriptions"
    )

    # Stripe objects
    stripe_customer_id = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    stripe_subscription_id = models.CharField(
        max_length=255,
        unique=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES
    )

    current_period_start = models.DateTimeField(
        null=False,
        blank=False
    )

    current_period_end = models.DateTimeField(
        null=False,
        blank=False
    )

    cancel_at_period_end = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.user} - {self.plan}"

    class Meta:
        db_table = 'subscription'
        verbose_name = 'subscription'
        verbose_name_plural = 'subscription'

class Category_Webinar(models.Model):
    category = models.ForeignKey(Type, on_delete=models.CASCADE)
    webinar = models.ForeignKey(Webinar, on_delete=models.CASCADE)

    class Meta:
        db_table = 'category_webinar'
        verbose_name = 'category_webinar'
        verbose_name_plural = 'category_webinars'
