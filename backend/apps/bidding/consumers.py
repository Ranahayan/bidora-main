import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer


class BiddingConsumer(AsyncJsonWebsocketConsumer):
    """WebSocket consumer for real-time bidding updates."""

    async def connect(self):
        self.product_id = self.scope['url_route']['kwargs']['product_id']
        self.room_group_name = f'bidding_{self.product_id}'

        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

        # Send current bidding state
        bidding_data = await self.get_bidding_state()
        if bidding_data:
            await self.send_json({
                'type': 'bidding_state',
                'data': bidding_data
            })

    async def disconnect(self, close_code):
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive_json(self, content):
        """Handle incoming WebSocket messages."""
        message_type = content.get('type')

        if message_type == 'ping':
            await self.send_json({'type': 'pong'})

    async def bid_update(self, event):
        """Send bid update to WebSocket clients."""
        await self.send_json({
            'type': 'bid_update',
            'data': event['data']
        })

    async def bidding_ended(self, event):
        """Notify clients that bidding has ended."""
        await self.send_json({
            'type': 'bidding_ended',
            'data': event['data']
        })

    @database_sync_to_async
    def get_bidding_state(self):
        """Get current bidding state from database."""
        from .models import BiddingConfig

        try:
            bidding_config = BiddingConfig.objects.select_related('product').get(
                product_id=self.product_id
            )
            return {
                'status': bidding_config.status,
                'current_price': str(bidding_config.current_price),
                'minimum_next_bid': str(bidding_config.minimum_next_bid),
                'time_remaining': bidding_config.time_remaining,
                'bid_count': bidding_config.bid_count,
            }
        except BiddingConfig.DoesNotExist:
            return None


def send_bid_update(product_id, bid_data):
    """Helper function to send bid update to WebSocket group."""
    from asgiref.sync import async_to_sync
    from channels.layers import get_channel_layer

    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f'bidding_{product_id}',
        {
            'type': 'bid_update',
            'data': bid_data
        }
    )


def send_bidding_ended(product_id, winner_data):
    """Helper function to notify bidding ended."""
    from asgiref.sync import async_to_sync
    from channels.layers import get_channel_layer

    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f'bidding_{product_id}',
        {
            'type': 'bidding_ended',
            'data': winner_data
        }
    )
