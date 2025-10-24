from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone
from .models import User, CustomerProfile, DeliveryPartnerProfile
from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserSerializer,
    CustomerProfileSerializer,
    DeliveryPartnerProfileSerializer
)


class UserRegistrationView(generics.CreateAPIView):
    # API endpoint for user registration
    # POST /api/auth/register
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        # # Create profile basedon the role
        # if user.role == 'CUSTOMER':
        #     CustomerProfile.objects.create(user=user)
        # elif user.role == 'DELIVERY_PARTNER':
        #     DeliveryPartnerProfile.objects.create(user=user)

        # JWT tokens
        refresh = RefreshToken.for_user(user)

        return Response({
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token)
            },
            'message': 'Registration successful'
        }, status=status.HTTP_201_CREATED)


class UserLoginView(generics.GenericAPIView):
    # API endpoint for user login. POST: /api/auth/login
    permission_classes = [permissions.AllowAny]
    serializer_class = UserLoginSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])

        refresh = RefreshToken.for_user(user)

        return Response({
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token)
            },
            'message': 'Login successful'
        }, status=status.HTTP_200_OK)


class UserProfileView(generics.RetrieveUpdateAPIView):
    # API endpoint to get/update current user profile
    # GET/PUT /api/auth/profile
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class CustomerProfileView(generics.RetrieveUpdateAPIView):
    # API endpoint for customer profile
    # GET/PUT /api/auth/customer-profile
    serializer_class = CustomerProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request, *args, **kwargs):
        return Response(
            {'detail': 'PUT not allowed. Use PATCH for updates.'},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )

    def get_object(self):
        user = self.request.user
        if user.role != 'CUSTOMER':
            raise PermissionDenied(
                'Only customer can access this endpoint')

        profile, created = CustomerProfile.objects.get_or_create(user=user)
        return profile


class DeliveryPartnerProfileView(generics.RetrieveUpdateAPIView):
    # API endpoint for delivery partner profile
    # GET/PUT /api/auth/delivery-profile
    serializer_class = DeliveryPartnerProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request, *args, **kwargs):
        return Response(
            {'detail': 'PUT not allowed. Use PATCH for updates.'},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )

    def get_object(self):
        user = self.request.user
        if user.role != 'DELIVERY_PARTNER':
            raise PermissionDenied(
                'Only delivery partners can access this endpoint'
            )

        profile, created = DeliveryPartnerProfile.objects.get_or_create(
            user=user)
        return profile
