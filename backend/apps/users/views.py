from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.middleware.csrf import get_token
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.exceptions import TokenError

from core.permissions import IsAdmin
from .serializers import (
    AdminUserSerializer,
    CustomTokenObtainPairSerializer,
    PasswordChangeSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    UserAddressSerializer,
    UserRegistrationSerializer,
    UserSerializer,
    UserUpdateSerializer,
)
from .models import UserAddress, WalletTransaction

User = get_user_model()


def set_auth_cookies(response, access_token, refresh_token):
    """Helper to set HTTP-Only cookies for JWT tokens."""
    response.set_cookie(
        key=getattr(settings, 'JWT_COOKIE_NAME', 'access_token'),
        value=str(access_token),
        httponly=getattr(settings, 'JWT_COOKIE_HTTPONLY', True),
        secure=getattr(settings, 'JWT_COOKIE_SECURE', False),
        samesite=getattr(settings, 'JWT_COOKIE_SAMESITE', 'Lax'),
        path=getattr(settings, 'JWT_COOKIE_PATH', '/'),
        max_age=int(settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'].total_seconds()),
    )
    response.set_cookie(
        key=getattr(settings, 'JWT_REFRESH_COOKIE_NAME', 'refresh_token'),
        value=str(refresh_token),
        httponly=getattr(settings, 'JWT_COOKIE_HTTPONLY', True),
        secure=getattr(settings, 'JWT_COOKIE_SECURE', False),
        samesite=getattr(settings, 'JWT_COOKIE_SAMESITE', 'Lax'),
        path=getattr(settings, 'JWT_REFRESH_COOKIE_PATH', '/api/auth/'),
        max_age=int(settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'].total_seconds()),
    )
    return response


def clear_auth_cookies(response):
    """Helper to clear JWT cookies on logout."""
    response.delete_cookie(
        key=getattr(settings, 'JWT_COOKIE_NAME', 'access_token'),
        path=getattr(settings, 'JWT_COOKIE_PATH', '/'),
    )
    response.delete_cookie(
        key=getattr(settings, 'JWT_REFRESH_COOKIE_NAME', 'refresh_token'),
        path=getattr(settings, 'JWT_REFRESH_COOKIE_PATH', '/api/auth/'),
    )
    return response


class CustomTokenObtainPairView(TokenObtainPairView):
    """Custom login view with user info in response and HTTP-Only cookies."""

    serializer_class = CustomTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            data = response.data
            # Set HTTP-Only cookies
            set_auth_cookies(response, data['access'], data['refresh'])
            # Return user data but not tokens (they're in cookies now)
            response.data = {
                'user': data.get('user'),
                'detail': 'Login successful',
            }
            # Set CSRF token cookie
            get_token(request)
        return response


class RegisterView(generics.CreateAPIView):
    """User registration endpoint with HTTP-Only cookies."""

    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = UserRegistrationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        refresh = RefreshToken.for_user(user)
        response = Response({
            'user': UserSerializer(user).data,
            'detail': 'Registration successful',
        }, status=status.HTTP_201_CREATED)

        # Set HTTP-Only cookies
        set_auth_cookies(response, str(refresh.access_token), str(refresh))
        # Set CSRF token cookie
        get_token(request)
        return response


class LogoutView(APIView):
    """Logout endpoint - blacklists refresh token and clears cookies."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Get refresh token from cookie or request body
        refresh_cookie_name = getattr(settings, 'JWT_REFRESH_COOKIE_NAME', 'refresh_token')
        refresh_token = request.COOKIES.get(refresh_cookie_name) or request.data.get('refresh')

        response = Response({'detail': 'Successfully logged out.'}, status=status.HTTP_200_OK)

        # Blacklist the refresh token
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except TokenError:
                pass  # Token already blacklisted or invalid

        # Clear cookies
        clear_auth_cookies(response)
        return response


class MeView(generics.RetrieveUpdateAPIView):
    """Current user profile endpoint with Cache-Control for security."""

    permission_classes = [IsAuthenticated]
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user

    def get_serializer_class(self):
        if self.request.method == 'PATCH':
            return UserUpdateSerializer
        return UserSerializer

    def retrieve(self, request, *args, **kwargs):
        response = super().retrieve(request, *args, **kwargs)
        # Prevent caching of user data
        response['Cache-Control'] = 'no-store, no-cache, must-revalidate, private'
        return response


class CookieTokenRefreshView(APIView):
    """Refresh access token using refresh token from HTTP-Only cookie."""

    permission_classes = [AllowAny]

    def post(self, request):
        # Get refresh token from cookie
        refresh_cookie_name = getattr(settings, 'JWT_REFRESH_COOKIE_NAME', 'refresh_token')
        refresh_token = request.COOKIES.get(refresh_cookie_name)

        if not refresh_token:
            return Response(
                {'detail': 'Refresh token not found.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        try:
            refresh = RefreshToken(refresh_token)
            access_token = str(refresh.access_token)

            response = Response({'detail': 'Token refreshed successfully.'})

            # If rotation is enabled, we get a new refresh token
            if settings.SIMPLE_JWT.get('ROTATE_REFRESH_TOKENS', False):
                # Blacklist old token
                if settings.SIMPLE_JWT.get('BLACKLIST_AFTER_ROTATION', False):
                    refresh.blacklist()
                # Create new refresh token for user
                user = User.objects.get(pk=refresh.payload.get('user_id'))
                new_refresh = RefreshToken.for_user(user)
                set_auth_cookies(response, str(new_refresh.access_token), str(new_refresh))
            else:
                # Just update access token
                response.set_cookie(
                    key=getattr(settings, 'JWT_COOKIE_NAME', 'access_token'),
                    value=access_token,
                    httponly=getattr(settings, 'JWT_COOKIE_HTTPONLY', True),
                    secure=getattr(settings, 'JWT_COOKIE_SECURE', False),
                    samesite=getattr(settings, 'JWT_COOKIE_SAMESITE', 'Lax'),
                    path=getattr(settings, 'JWT_COOKIE_PATH', '/'),
                    max_age=int(settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'].total_seconds()),
                )

            return response

        except TokenError as e:
            response = Response(
                {'detail': 'Invalid or expired refresh token.'},
                status=status.HTTP_401_UNAUTHORIZED
            )
            # Clear invalid cookies
            clear_auth_cookies(response)
            return response


class PasswordChangeView(APIView):
    """Change password endpoint."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PasswordChangeSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)

        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()

        return Response({'detail': 'Password changed successfully.'}, status=status.HTTP_200_OK)


class PasswordResetRequestView(APIView):
    """Request password reset endpoint."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']

        try:
            user = User.objects.get(email=email)
            # Generate token
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))

            # Build reset URL (frontend URL)
            frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:3001')
            reset_url = f"{frontend_url}/auth/reset-password?uid={uid}&token={token}"

            # Send email
            subject = 'Password Reset Request - Bidora'
            message = f"""
Hello {user.first_name or user.email},

You requested a password reset for your Bidora account.

Click the link below to reset your password:
{reset_url}

This link will expire in 24 hours.

If you didn't request this, please ignore this email.

Best regards,
Bidora Team
            """

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )

        except User.DoesNotExist:
            # Don't reveal that the user doesn't exist
            pass
        except Exception as e:
            # Log the error but don't reveal it to the user
            print(f"Password reset email error: {e}")

        # Always return success to prevent email enumeration
        return Response({
            'detail': 'If an account exists with this email, you will receive password reset instructions.'
        }, status=status.HTTP_200_OK)


class PasswordResetConfirmView(APIView):
    """Confirm password reset endpoint."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        token = serializer.validated_data['token']
        new_password = serializer.validated_data['new_password']
        uid = request.data.get('uid', '')

        try:
            # Decode the user ID
            user_id = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=user_id)

            # Verify the token
            if not default_token_generator.check_token(user, token):
                return Response({
                    'detail': 'Invalid or expired reset link. Please request a new password reset.'
                }, status=status.HTTP_400_BAD_REQUEST)

            # Set new password
            user.set_password(new_password)
            user.save()

            return Response({
                'detail': 'Password has been reset successfully. You can now log in with your new password.'
            }, status=status.HTTP_200_OK)

        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response({
                'detail': 'Invalid or expired reset link. Please request a new password reset.'
            }, status=status.HTTP_400_BAD_REQUEST)


class UserAddressListCreateView(generics.ListCreateAPIView):
    """List and create user addresses."""

    permission_classes = [IsAuthenticated]
    serializer_class = UserAddressSerializer

    def get_queryset(self):
        return UserAddress.objects.filter(user=self.request.user)


class UserAddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, delete user address."""

    permission_classes = [IsAuthenticated]
    serializer_class = UserAddressSerializer

    def get_queryset(self):
        return UserAddress.objects.filter(user=self.request.user)


# Admin Views
class AdminUserListView(generics.ListAPIView):
    """Admin: List all users."""

    queryset = User.objects.all().order_by('-created_at')
    permission_classes = [IsAdmin]
    serializer_class = AdminUserSerializer
    filterset_fields = ['role', 'is_active', 'is_blocked']
    search_fields = ['email', 'first_name', 'last_name']


class AdminUserDetailView(generics.RetrieveUpdateAPIView):
    """Admin: Get/update user details."""

    queryset = User.objects.all()
    permission_classes = [IsAdmin]
    serializer_class = AdminUserSerializer


class AdminUserBlockView(APIView):
    """Admin: Block user from bidding."""

    permission_classes = [IsAdmin]

    def post(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
            user.is_blocked = True
            user.save()
            return Response({'detail': f'User {user.email} has been blocked from bidding.'})
        except User.DoesNotExist:
            return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)


class AdminUserUnblockView(APIView):
    """Admin: Unblock user for bidding."""

    permission_classes = [IsAdmin]

    def post(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
            user.is_blocked = False
            user.save()
            return Response({'detail': f'User {user.email} has been unblocked.'})
        except User.DoesNotExist:
            return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)


# Wallet Views

class WalletBalanceView(APIView):
    """Get current user's wallet balance and recent transactions."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        transactions = WalletTransaction.objects.filter(user=user)[:10]

        return Response({
            'balance': str(user.wallet_balance),
            'transactions': [
                {
                    'id': str(t.id),
                    'type': t.transaction_type,
                    'amount': str(t.amount),
                    'balance_after': str(t.balance_after),
                    'description': t.description,
                    'created_at': t.created_at.isoformat(),
                }
                for t in transactions
            ]
        })


class AdminWalletTopupView(APIView):
    """Admin: Top up a user's wallet balance."""

    permission_classes = [IsAdmin]

    def post(self, request, pk):
        from decimal import Decimal

        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        amount = request.data.get('amount')
        description = request.data.get('description', 'Admin top-up')

        if not amount:
            return Response({'detail': 'Amount is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            amount = Decimal(str(amount))
            if amount <= 0:
                return Response({'detail': 'Amount must be positive.'}, status=status.HTTP_400_BAD_REQUEST)
        except:
            return Response({'detail': 'Invalid amount.'}, status=status.HTTP_400_BAD_REQUEST)

        # Update balance
        user.wallet_balance += amount
        user.save(update_fields=['wallet_balance'])

        # Create transaction record
        WalletTransaction.objects.create(
            user=user,
            transaction_type=WalletTransaction.TransactionType.TOPUP,
            amount=amount,
            balance_after=user.wallet_balance,
            description=description,
            processed_by=request.user
        )

        return Response({
            'detail': f'Successfully added Rs. {amount} to {user.email}\'s wallet.',
            'new_balance': str(user.wallet_balance)
        })
