"""
user models
"""

from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.utils import timezone
from .managers import UserManager

# Create your models here.


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom user model with role-based access control
    Supports: Customer Delivery Partner and Admin roles
    """

    ROLE_CHOICES = [
        ('CUSTOMER', 'Customer'),
        ('DELIVERY_PARTNER', 'Delivery Partner'),
        ('ADMIN', 'Admin')
    ]

    # Authentication fields
    email = models.EmailField(
        verbose_name='Email Address',
        max_length=255,
        unique=True,
        db_index=True
    )

    # Personal Information
    full_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=15, blank=True)
    profile_picture = models.URLField(
        max_length=500, blank=True, default='https://avatar.iran.liara.run/public/6', help_text='URL for profile picture')

    # Role and Permission
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='CUSTOMER',
        db_index=True
    )

    # Status fields
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login = models.DateTimeField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    def __str__(self):
        return f"{self.email} - {self.full_name}"

    def get_full_name(self):
        return self.full_name

    def get_short_name(self):
        return self.full_name.split()[0] if self.full_name else self.email

    def get_avatar_url(self):
        if self.profile_picture:
            return self.profile_picture

        name = self.full_name.split('', '+')
        return f'https://ui-avatars.com/api/?name={name}&size=200&background=random'


class CustomerProfile(models.Model):
    """
    Extended profile for customers with delivery preferences
    """

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='customer_profile',
        limit_choices_to={'role': 'CUSTOMER'}
    )

    # Default delivery location
    default_address = models.TextField(blank=True)
    default_latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )
    default_longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )

    # Preferences
    prefered_payment_method = models.CharField(max_length=50, blank=True)

    # Statistics
    total_orders = models.IntegerField(default=0)
    total_spent = models.DecimalField(
        max_digits=10, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'customer_profiles'
        verbose_name = 'Customer Profile'
        verbose_name_plural = 'Customer Profiles'

    def __str__(self):
        return f"Customer Profile: {self.user.email}"


class DeliveryPartnerProfile(models.Model):
    """
    Extended profile for delivery partners with vehicals and availability info
    """

    STATUS_CHOICES = [
        ('AVAILABLE', 'Available'),
        ('BUSY', 'Busy'),
        ('OFFLINE', 'Offline')
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='delivery_profile',
        limit_choices_to={'role': 'DELIVERY_PARTNER'}
    )

    # Vehicle information
    vehicle_type = models.CharField(
        max_length=50,
        blank=True,
        help_text='e.g., Scooter, Bike, Electric'
    )

    vehicle_number = models.CharField(max_length=20, blank=True)

    # Current status and location
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='OFFLINE',
        db_index=True
    )
    current_latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )
    current_longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True
    )

    # Statistics
    total_deliveries = models.IntegerField(default=0)
    success_deliveries = models.IntegerField(default=0)
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=5.0,
        help_text='Average rating out of 5'
    )
    total_earnings = models.DecimalField(
        max_digits=10, decimal_places=2, default=0)

    # Availability
    is_available = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'delivery_partner_profiles'
        verbose_name = 'Delivery Partner Profile'
        verbose_name_plural = 'Delivery Partner Profiles'

    def __str__(self):
        return f"Delivery Partner: {self.user.full_name} ({self.status})"

    @property
    def success_rate(self):
        """
        Calculate delivery success rate as percentage
        """
        if self.total_deliveries == 0:
            return 0

        return (self.success_deliveries / self.total_deliveries) * 100
