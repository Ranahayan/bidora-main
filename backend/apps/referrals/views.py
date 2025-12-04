from django.conf import settings
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsAdmin
from .models import ReferralCode, ReferralPerson, ReferralUsage
from .serializers import (
    ReferralApplySerializer,
    ReferralCodeCreateSerializer,
    ReferralCodeSerializer,
    ReferralCodeUpdateSerializer,
    ReferralPersonCreateUpdateSerializer,
    ReferralPersonSerializer,
    ReferralPersonStatsSerializer,
    ReferralUsageSerializer,
    ReferralValidateSerializer,
)


class ReferralValidateView(APIView):
    """Validate a referral code."""

    permission_classes = [AllowAny]

    def get(self, request, code):
        try:
            referral_code = ReferralCode.objects.select_related(
                'referral_person'
            ).get(code=code.upper())
        except ReferralCode.DoesNotExist:
            return Response(
                {'valid': False, 'error': 'Referral code not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if not referral_code.is_valid:
            return Response({
                'valid': False,
                'error': 'Referral code is expired or inactive.'
            })

        return Response({
            'valid': True,
            'code': referral_code.code,
            'discount_type': referral_code.discount_type,
            'discount_value': str(referral_code.discount_value),
            'minimum_order_value': str(referral_code.minimum_order_value) if referral_code.minimum_order_value else None,
            'referral_person': referral_code.referral_person.name,
        })


class ReferralApplyView(APIView):
    """Apply a referral code to the session."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ReferralApplySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        code = serializer.validated_data['code'].upper()

        try:
            referral_code = ReferralCode.objects.get(code=code)
        except ReferralCode.DoesNotExist:
            return Response(
                {'detail': 'Referral code not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if not referral_code.is_valid:
            return Response(
                {'detail': 'Referral code is expired or inactive.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        response = Response({
            'detail': 'Referral code applied successfully.',
            'code': code
        })

        # Set referral code in cookie
        response.set_cookie(
            settings.REFERRAL_COOKIE_NAME,
            code,
            max_age=settings.REFERRAL_COOKIE_MAX_AGE,
            httponly=True,
            samesite='Lax'
        )

        return response


# Admin Views
class AdminReferralPersonListCreateView(generics.ListCreateAPIView):
    """Admin: List all referral persons or create a new one."""

    queryset = ReferralPerson.objects.all().order_by('-created_at')
    permission_classes = [IsAdmin]
    filterset_fields = ['status', 'type']
    search_fields = ['name', 'email']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ReferralPersonCreateUpdateSerializer
        return ReferralPersonSerializer


class AdminReferralPersonDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin: Get, update, or delete a referral person."""

    queryset = ReferralPerson.objects.all()
    permission_classes = [IsAdmin]

    def get_serializer_class(self):
        if self.request.method in ['PATCH', 'PUT']:
            return ReferralPersonCreateUpdateSerializer
        return ReferralPersonSerializer

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.referral_usages.exists():
            return Response(
                {'detail': 'Cannot delete referral person with existing usage history.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().destroy(request, *args, **kwargs)


class AdminReferralPersonStatsView(APIView):
    """Admin: Get statistics for a referral person."""

    permission_classes = [IsAdmin]

    def get(self, request, pk):
        try:
            person = ReferralPerson.objects.get(pk=pk)
        except ReferralPerson.DoesNotExist:
            return Response(
                {'detail': 'Referral person not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        recent_usages = ReferralUsage.objects.filter(
            referral_person=person
        ).select_related(
            'order', 'customer', 'referral_code'
        ).order_by('-created_at')[:10]

        data = {
            'total_orders': person.total_orders,
            'total_discount_given': person.total_discount_given,
            'total_sales': person.total_sales,
            'active_codes': person.referral_codes.filter(status='active').count(),
            'total_codes': person.referral_codes.count(),
            'recent_usages': ReferralUsageSerializer(recent_usages, many=True).data
        }

        return Response(data)


class AdminReferralCodeListCreateView(generics.ListCreateAPIView):
    """Admin: List all referral codes or create a new one."""

    queryset = ReferralCode.objects.select_related('referral_person').order_by('-created_at')
    permission_classes = [IsAdmin]
    filterset_fields = ['status', 'referral_person', 'discount_type']
    search_fields = ['code', 'referral_person__name']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ReferralCodeCreateSerializer
        return ReferralCodeSerializer


class AdminReferralCodeDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Admin: Get, update, or delete a referral code."""

    queryset = ReferralCode.objects.select_related('referral_person')
    permission_classes = [IsAdmin]

    def get_serializer_class(self):
        if self.request.method in ['PATCH', 'PUT']:
            return ReferralCodeUpdateSerializer
        return ReferralCodeSerializer

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.usages.exists():
            return Response(
                {'detail': 'Cannot delete referral code with existing usage history.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().destroy(request, *args, **kwargs)


class AdminReferralCodeUsageView(generics.ListAPIView):
    """Admin: Get usage history for a referral code."""

    serializer_class = ReferralUsageSerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        code_id = self.kwargs['pk']
        return ReferralUsage.objects.filter(
            referral_code_id=code_id
        ).select_related(
            'order', 'customer', 'referral_code'
        ).order_by('-created_at')
