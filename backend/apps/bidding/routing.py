from django.urls import re_path

from .consumers import BiddingConsumer

websocket_urlpatterns = [
    re_path(r'ws/bidding/(?P<product_id>[0-9a-f-]+)/$', BiddingConsumer.as_asgi()),
]
