"""
Serializers for user authentication and profile management
"""
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, CustomerProfile, DeliveryPartnerProfile


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration
    """
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            'email',
            'password',
            'password_confirm',
            'full_name',
            'phone_number',
            'role'
        ]

    def validate(self, attrs):
        """Validate passwords match"""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({
                'password': 'Passwords do not match'
            })
        return attrs

    def validate_role(self, value):
        allowed_roles = ['CUSTOMER', 'DELIVERY_PARTNER']
        if value not in allowed_roles:
            raise serializers.ValidationError(
                'Invalid role. Use CUSTOMER or DELIVERY PARTNER')
        return value

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserLoginSerializer(serializers.Serializer):
    """
    Serializer for user login
    """

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        """
        Authenticate user credentials
        """
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            user = authenticate(
                request=self.context.get('request'),
                username=email,
                password=password
            )

            if not user:
                raise serializers.ValidationError(
                    'Invalid email or password',
                    code='authorization'
                )

            if not user.is_active:
                raise serializers.ValidationError(
                    'User account is disabled',
                    code='authorization'
                )

        else:
            raise serializers.ValidationError(
                'Must include email and password',
                code='authorization'
            )

        attrs['user'] = user
        return attrs


class UserSerializer(serializers.ModelSerializer):
    avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id',
            'email',
            'full_name',
            'phone_number',
            'profile_picture',
            'avatar_url',
            'role',
            'is_verified',
            'created_at'
        ]

        read_only_fields = ['id', 'email', 'role', 'avatar_url', 'created_at']

    def get_avatar_url(self, obj):
        """Get profile picture or generate default avatar"""
        return obj.get_avatar_url()


class CustomerProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = CustomerProfile
        fields = [
            'user',
            'default_address',
            'default_latitude',
            'default_longitude',
            'prefered_payment_method',
            'total_orders',
            'total_spent',
        ]

        read_only_fields = ['total_orders', 'total_spent']


class DeliveryPartnerProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    success_rate = serializers.ReadOnlyField()

    class Meta:
        model = DeliveryPartnerProfile
        fields = [
            'user',
            'vehicle_type',
            'vehicle_number',
            'status',
            'current_latitude',
            'current_longitude',
            'total_deliveries',
            'success_deliveries',
            'success_rate',
            'rating',
            'total_earnings',
            'is_available'
        ]

        read_only_fields = [
            'total_deliveries',
            'success_deliveries',
            'rating',
            'total_earnings'
        ]
