from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import User, CustomerProfile, DeliveryPartnerProfile

# Register your models here.


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin configuration for User model"""

    list_display = ['email', 'full_name', 'profile_pic_link', 'role',
                    'is_active', 'is_verified', 'created_at']
    list_filter = ['role', 'is_active', 'is_verified', 'created_at']
    search_fields = ['email', 'full_name', 'phone_number']
    ordering = ['-created_at']

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('full_name', 'phone_number')}),
        ('Permissions', {'fields': ('role', 'is_active',
         'is_staff', 'is_superuser', 'is_verified')}),
        ('Important dates', {
         'fields': ('last_login', 'created_at', 'updated_at')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'full_name', 'role', 'password1', 'password2'),
        }),
    )

    readonly_fields = ['created_at', 'updated_at', 'last_login']

    @admin.display(description='Pic', ordering='profile picture')
    def profile_pic_link(self, obj):
        if obj.profile_picture:
            return format_html(
                '<a href="{}" target="_blank" rel="noopener noreferrer">link</a>',
                obj.get_avatar_url()
            )
        return '-'


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    """Admin configuration for CustomerProfile model"""

    list_display = ['email', 'full_name', 'profile_pic_link', 'total_orders',
                    'total_spent', 'created_at']
    search_fields = ['user__email', 'user__full_name']
    readonly_fields = ['total_orders',
                       'total_spent', 'created_at', 'updated_at']

    fieldsets = (
        ('User', {'fields': ('user',)}),
        ('Delivery Info', {'fields': ('default_address',
         'default_latitude', 'default_longitude')}),
        ('Preferences', {'fields': ('prefered_payment_method',)}),
        ('Statistics', {'fields': ('total_orders', 'total_spent')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )

    @admin.display(description='Email', ordering='user__email')
    def email(self, obj):
        return obj.user.email

    @admin.display(description='Full Name', ordering='user__full_name')
    def full_name(self, obj):
        return obj.user.full_name

    @admin.display(description='Pic')
    def profile_pic_link(self, obj):
        """Display clickable link to profile picture"""
        if obj.user.profile_picture:
            return format_html(
                '<a href="{}" target="_blank" rel="noopener noreferrer">link</a>',
                obj.user.get_avatar_url()
            )
        return '-'


@admin.register(DeliveryPartnerProfile)
class DeliveryPartnerProfileAdmin(admin.ModelAdmin):
    """Admin configuration for DeliveryPartnerProfile model"""

    list_display = [
        'email',
        'full_name',
        'profile_pic_link',
        'status',
        'total_deliveries',
        'rating',
        'is_available',
        'created_at'
    ]
    list_filter = ['status', 'is_available', 'created_at']
    search_fields = ['user__email', 'user__full_name', 'vehicle_number']
    readonly_fields = [
        'total_deliveries',
        'success_deliveries',
        'rating',
        'total_earnings',
        'created_at',
        'updated_at'
    ]

    fieldsets = (
        ('User', {'fields': ('user',)}),
        ('Vehicle Info', {'fields': ('vehicle_type', 'vehicle_number')}),
        ('Status', {'fields': ('status', 'is_available')}),
        ('Location', {'fields': ('current_latitude', 'current_longitude')}),
        ('Statistics', {
            'fields': (
                'total_deliveries',
                'success_deliveries',
                'rating',
                'total_earnings'
            )
        }),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )

    @admin.display(description='Email', ordering='user__email')
    def email(self, obj):
        return obj.user.email

    @admin.display(description='Full Name', ordering='user__full_name')
    def full_name(self, obj):
        return obj.user.full_name

    @admin.display(description='Pic')
    def profile_pic_link(self, obj):
        """Display clickable link to profile picture"""
        if obj.user.profile_picture:
            return format_html(
                '<a href="{}" target="_blank" rel="noopener noreferrer">link</a>',
                obj.user.get_avatar_url()
            )
        return '-'
