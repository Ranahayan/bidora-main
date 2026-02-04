from django.db.models import Count, Q
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsAdmin
from .models import AffiliateApplication
from .serializers import (
    AffiliateApplicationSerializer,
    AffiliateStatusCheckSerializer,
    AffiliateStatusResponseSerializer,
    AdminAffiliateListSerializer,
    AdminAffiliateDetailSerializer,
    AffiliateReviewSerializer,
)


# Public Views

class AffiliateApplyView(generics.CreateAPIView):
    """Submit affiliate application."""

    permission_classes = [AllowAny]
    serializer_class = AffiliateApplicationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        application = serializer.save()

        return Response({
            'message': 'Application submitted successfully! We will review your application and get back to you soon.',
            'application_id': str(application.id),
            'email': application.email,
        }, status=status.HTTP_201_CREATED)


class AffiliateStatusCheckView(APIView):
    """Check affiliate application status by email."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = AffiliateStatusCheckSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email'].lower()

        try:
            application = AffiliateApplication.objects.get(email=email)
            response_serializer = AffiliateStatusResponseSerializer(application)
            return Response(response_serializer.data)
        except AffiliateApplication.DoesNotExist:
            return Response(
                {'detail': 'No application found with this email.'},
                status=status.HTTP_404_NOT_FOUND
            )


# Admin Views

class AdminAffiliateListView(generics.ListAPIView):
    """Admin: List all affiliate applications."""

    permission_classes = [IsAdmin]
    serializer_class = AdminAffiliateListSerializer

    def get_queryset(self):
        queryset = AffiliateApplication.objects.all()

        # Filter by status
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        # Filter by tier
        tier = self.request.query_params.get('tier')
        if tier:
            queryset = queryset.filter(follower_tier=tier)

        # Filter by niche
        niche = self.request.query_params.get('niche')
        if niche:
            queryset = queryset.filter(niche=niche)

        # Search
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(full_name__icontains=search) |
                Q(email__icontains=search) |
                Q(instagram_handle__icontains=search) |
                Q(tiktok_handle__icontains=search)
            )

        return queryset.order_by('-created_at')


class AdminAffiliateDetailView(generics.RetrieveAPIView):
    """Admin: Get affiliate application details."""

    permission_classes = [IsAdmin]
    serializer_class = AdminAffiliateDetailSerializer
    queryset = AffiliateApplication.objects.all()


class AdminAffiliateReviewView(APIView):
    """Admin: Approve or reject affiliate application."""

    permission_classes = [IsAdmin]

    def patch(self, request, pk):
        try:
            application = AffiliateApplication.objects.get(pk=pk)
        except AffiliateApplication.DoesNotExist:
            return Response(
                {'detail': 'Application not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        if application.status != AffiliateApplication.Status.PENDING:
            return Response(
                {'detail': 'Application has already been reviewed.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = AffiliateReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        application = serializer.save(application, request.user)

        return Response({
            'message': f'Application {application.status}.',
            'application': AdminAffiliateDetailSerializer(application).data
        })


class AdminAffiliateStatsView(APIView):
    """Admin: Get affiliate statistics."""

    permission_classes = [IsAdmin]

    def get(self, request):
        stats = AffiliateApplication.objects.aggregate(
            total=Count('id'),
            pending=Count('id', filter=Q(status='pending')),
            approved=Count('id', filter=Q(status='approved')),
            rejected=Count('id', filter=Q(status='rejected')),
        )

        # Tier distribution
        tier_stats = AffiliateApplication.objects.filter(
            status='approved'
        ).values('follower_tier').annotate(
            count=Count('id')
        )

        stats['tier_distribution'] = {
            item['follower_tier']: item['count']
            for item in tier_stats if item['follower_tier']
        }

        return Response(stats)
