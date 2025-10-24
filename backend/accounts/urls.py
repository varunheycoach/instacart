from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    UserRegistrationView,
    UserLoginView,
    UserProfileView,
    CustomerProfileView,
    DeliveryPartnerProfileView
)

app_name = 'accounts'

urlpatterns = [
    # Authentication
    path('register/', UserRegistrationView.as_view(), name='register'),
    path('login/', UserLoginView.as_view(), name='login'),
    path('token/refresh', TokenRefreshView.as_view(), name='token_refresh'),

    # Profiles
    path('profile/', UserProfileView.as_view(), name='profile'),
    path('customer-profile/', CustomerProfileView.as_view(),
         name='customer-profile'),
    path('delivery-profile/', DeliveryPartnerProfileView.as_view(),
         name='delivery-profile')
]
