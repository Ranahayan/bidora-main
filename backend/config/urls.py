from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # API v1
    path('api/v1/auth/', include('apps.users.urls')),
    path('api/v1/categories/', include('apps.categories.urls')),
    path('api/v1/subcategories/', include('apps.categories.urls_subcategories')),
    path('api/v1/products/', include('apps.products.urls')),
    path('api/v1/tags/', include('apps.products.urls_tags')),
    path('api/v1/bidding/', include('apps.bidding.urls')),
    path('api/v1/referral/', include('apps.referrals.urls')),
    path('api/v1/orders/', include('apps.orders.urls')),
    path('api/v1/payments/', include('apps.payments.urls')),
    path('api/v1/affiliates/', include('apps.affiliates.urls')),
    path('api/v1/lottery/', include('apps.lottery.urls')),

    # Admin API endpoints
    path('api/v1/admin/', include('apps.users.urls_admin')),
    path('api/v1/admin/', include('apps.bidding.urls_admin')),
    path('api/v1/admin/', include('apps.referrals.urls_admin')),
    path('api/v1/admin/', include('apps.orders.urls_admin')),
    path('api/v1/admin/', include('apps.payments.urls_admin')),
    path('api/v1/admin/', include('apps.audit.urls')),
    path('api/v1/admin/', include('apps.lottery.urls_admin')),

    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

    # Debug toolbar
    import debug_toolbar
    urlpatterns = [
        path('__debug__/', include(debug_toolbar.urls)),
    ] + urlpatterns
