# Adding a New Payment Gateway

This guide explains how to add a new payment gateway (e.g., UnionPay, PayPal, Visa Direct) to the Bidora payment system.

## Overview

The payment system uses the **Factory Pattern** to make adding new gateways simple. Each gateway implements a common interface (`BasePaymentGateway`), allowing the system to work with any gateway without changing the core payment logic.

## Steps to Add a New Gateway

### Step 1: Add Gateway Type to Models

Edit `apps/payments/models.py` and add your gateway to the `GatewayType` enum:

```python
class GatewayType(models.TextChoices):
    """Supported payment gateway types."""
    STRIPE = 'stripe', 'Stripe'
    MOCK = 'mock', 'Mock (Testing)'
    # Add your new gateway here:
    UNIONPAY = 'unionpay', 'UnionPay'
    PAYPAL = 'paypal', 'PayPal'
    VISA_DIRECT = 'visa_direct', 'Visa Direct'
```

### Step 2: Create Gateway Implementation

Create a new file `apps/payments/gateways/your_gateway.py`:

```python
"""
UnionPay payment gateway implementation.
"""
from decimal import Decimal
from typing import Optional

from .base import BasePaymentGateway, PaymentResult, RefundResult


class UnionPayGateway(BasePaymentGateway):
    """UnionPay payment gateway implementation."""

    def __init__(self, config):
        super().__init__(config)
        # Initialize your gateway SDK here
        # self.merchant_id = self.credentials.get('merchant_id')
        # self.api_key = self.credentials.get('api_key')

    def create_payment_intent(
        self,
        amount: Decimal,
        currency: str,
        order_id: str,
        metadata: dict = None
    ) -> PaymentResult:
        """
        Create a payment intent/session.

        Args:
            amount: Payment amount
            currency: Currency code (e.g., 'USD', 'CNY')
            order_id: Your internal order ID
            metadata: Additional data to store with payment

        Returns:
            PaymentResult with payment details
        """
        try:
            # Call UnionPay API to create payment
            # response = unionpay_sdk.create_payment(...)

            return PaymentResult(
                success=True,
                payment_id='unionpay_payment_id',  # Gateway's payment ID
                status='pending',
                client_secret='secret_for_frontend',  # If needed
                redirect_url='https://unionpay.com/pay/...',  # For redirect flow
                raw_response={'gateway_response': 'data'}
            )
        except Exception as e:
            return PaymentResult(
                success=False,
                payment_id=None,
                status='failed',
                error_message=str(e)
            )

    def confirm_payment(self, payment_id: str) -> PaymentResult:
        """
        Confirm/capture a payment after user completes it.

        Args:
            payment_id: Gateway's payment ID

        Returns:
            PaymentResult with current status
        """
        try:
            # Check payment status with UnionPay
            # status = unionpay_sdk.get_payment(payment_id)

            return PaymentResult(
                success=True,  # True if payment succeeded
                payment_id=payment_id,
                status='completed',  # or 'pending', 'failed'
                raw_response={}
            )
        except Exception as e:
            return PaymentResult(
                success=False,
                payment_id=payment_id,
                status='failed',
                error_message=str(e)
            )

    def refund_payment(
        self,
        payment_id: str,
        amount: Decimal,
        reason: str = None
    ) -> RefundResult:
        """
        Refund a payment (full or partial).

        Args:
            payment_id: Gateway's payment ID
            amount: Amount to refund
            reason: Reason for refund

        Returns:
            RefundResult with refund details
        """
        try:
            # Call UnionPay refund API
            # refund = unionpay_sdk.refund(payment_id, amount)

            return RefundResult(
                success=True,
                refund_id='unionpay_refund_id',
                status='completed'
            )
        except Exception as e:
            return RefundResult(
                success=False,
                refund_id=None,
                status='failed',
                error_message=str(e)
            )

    def handle_webhook(self, payload: bytes, signature: str) -> dict:
        """
        Process webhook/callback from UnionPay.

        Args:
            payload: Raw request body
            signature: Signature header for verification

        Returns:
            Parsed event data
        """
        # Verify webhook signature
        # Parse webhook payload
        # Return standardized event data

        return {
            'event_type': 'payment.completed',  # or 'payment.failed', 'refund.completed'
            'payment_id': 'unionpay_payment_id',
            'status': 'completed',
            'data': {}
        }

    def get_payment_status(self, payment_id: str) -> str:
        """
        Check current payment status.

        Args:
            payment_id: Gateway's payment ID

        Returns:
            Status string: 'pending', 'completed', 'failed', etc.
        """
        # Query UnionPay for current status
        return 'completed'
```

### Step 3: Register Gateway in Factory

Edit `apps/payments/gateways/factory.py`:

```python
from .base import BasePaymentGateway
from .stripe import StripeGateway
from .mock import MockGateway
from .unionpay import UnionPayGateway  # Import your gateway

GATEWAY_REGISTRY = {
    'stripe': StripeGateway,
    'mock': MockGateway,
    'unionpay': UnionPayGateway,  # Register it here
}
```

### Step 4: Run Migrations (if needed)

If you only added a new choice to `GatewayType`, no migration is needed. But run this to verify:

```bash
python manage.py makemigrations payments
python manage.py migrate
```

### Step 5: Configure the Gateway

Use the management command to set up your gateway:

```bash
# Basic setup
python manage.py setup_payment_gateway unionpay --default

# Or create via Django admin / shell
python manage.py shell
```

```python
from apps.payments.models import PaymentGatewayConfig, GatewayType

PaymentGatewayConfig.objects.create(
    name='unionpay_cn',
    display_name='UnionPay (China)',
    gateway_type=GatewayType.UNIONPAY,
    is_active=True,
    is_default=True,
    credentials={
        'merchant_id': 'your_merchant_id',
        'api_key': 'your_api_key',
        'api_secret': 'your_api_secret',
    },
    settings={
        'environment': 'sandbox',  # or 'production'
    },
    supported_currencies=['CNY', 'USD'],
    supported_countries=['CN', 'US'],
)
```

## Gateway Interface Reference

### PaymentResult

```python
@dataclass
class PaymentResult:
    success: bool                    # Whether the operation succeeded
    payment_id: Optional[str]        # Gateway's payment ID
    status: str                      # Payment status
    client_secret: Optional[str]     # Secret for frontend (Stripe-style)
    redirect_url: Optional[str]      # URL for redirect-based payments
    error_message: Optional[str]     # Error message if failed
    raw_response: dict               # Full gateway response for debugging
```

### RefundResult

```python
@dataclass
class RefundResult:
    success: bool                    # Whether refund succeeded
    refund_id: Optional[str]         # Gateway's refund ID
    status: str                      # Refund status
    error_message: Optional[str]     # Error message if failed
    raw_response: dict               # Full gateway response
```

### Required Methods

| Method | Purpose |
|--------|---------|
| `create_payment_intent()` | Start a new payment |
| `confirm_payment()` | Verify payment completed |
| `refund_payment()` | Process refunds |
| `handle_webhook()` | Handle gateway callbacks |
| `get_payment_status()` | Check payment status |

## Frontend Integration

If your gateway requires special frontend handling (like UnionPay's redirect flow), create a component:

```
frontend/components/payments/UnionPayPayment.vue
```

Update the checkout page to handle different gateway types:

```vue
<template>
  <PaymentsStripePayment v-if="gatewayType === 'stripe'" ... />
  <PaymentsUnionPayPayment v-else-if="gatewayType === 'unionpay'" ... />
  <PaymentsMockPayment v-else-if="gatewayType === 'mock'" ... />
</template>
```

## Webhook Setup

Register your webhook URL with the payment provider:

```
https://your-domain.com/api/v1/payments/webhook/unionpay/
```

The webhook handler will:
1. Verify the signature
2. Parse the event
3. Update payment/order status

## Testing

1. **Use Mock Gateway First**: Test the flow with the mock gateway
2. **Sandbox/Test Mode**: Use the gateway's test environment
3. **Test Cases**:
   - Successful payment
   - Failed payment
   - Payment requiring 3D Secure/redirect
   - Full refund
   - Partial refund
   - Webhook handling

## Example: Complete UnionPay Integration

```bash
# 1. Add to models.py GatewayType
# 2. Create gateways/unionpay.py
# 3. Register in gateways/factory.py
# 4. Run migrations (if any)
python manage.py makemigrations payments
python manage.py migrate

# 5. Set up gateway config
python manage.py shell -c "
from apps.payments.models import PaymentGatewayConfig, GatewayType
PaymentGatewayConfig.objects.create(
    name='unionpay',
    display_name='UnionPay',
    gateway_type='unionpay',
    is_active=True,
    is_default=False,
    credentials={'merchant_id': 'test', 'api_key': 'test'},
    supported_currencies=['CNY', 'USD'],
    supported_countries=['CN'],
)
print('UnionPay gateway created!')
"

# 6. Test
python manage.py runserver
```

## File Structure

```
apps/payments/
├── gateways/
│   ├── __init__.py
│   ├── base.py          # Abstract interface
│   ├── factory.py       # Gateway registry
│   ├── stripe.py        # Stripe implementation
│   ├── mock.py          # Mock for testing
│   └── unionpay.py      # Your new gateway
├── models.py            # GatewayType enum
├── services.py          # Payment orchestration
├── views.py             # API endpoints
└── ADDING_NEW_GATEWAY.md
```
