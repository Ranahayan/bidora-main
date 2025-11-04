from typing import Type, Optional

from .base import BasePaymentGateway
from .stripe import StripeGateway
from .mock import MockGateway


# Registry of available payment gateways
# To add a new gateway:
# 1. Create the gateway class implementing BasePaymentGateway
# 2. Import it here
# 3. Add it to GATEWAY_REGISTRY
GATEWAY_REGISTRY: dict[str, Type[BasePaymentGateway]] = {
    'stripe': StripeGateway,
    'mock': MockGateway,
    # Add new gateways here:
    # 'unionpay': UnionPayGateway,
    # 'visa_direct': VisaDirectGateway,
    # 'paypal': PayPalGateway,
}


class PaymentGatewayFactory:
    """
    Factory for creating payment gateway instances.

    Usage:
        # Get gateway from config
        gateway = PaymentGatewayFactory.get_gateway(config)

        # Get default gateway
        gateway = PaymentGatewayFactory.get_default_gateway()

        # Get gateway by name
        gateway = PaymentGatewayFactory.get_gateway_by_name('stripe_us')
    """

    @staticmethod
    def get_gateway(config) -> BasePaymentGateway:
        """
        Create a gateway instance from configuration.

        Args:
            config: PaymentGatewayConfig model instance

        Returns:
            Configured gateway instance

        Raises:
            ValueError: If gateway type is not registered
        """
        gateway_class = GATEWAY_REGISTRY.get(config.gateway_type)
        if not gateway_class:
            available = ', '.join(GATEWAY_REGISTRY.keys())
            raise ValueError(
                f"Unknown gateway type: {config.gateway_type}. "
                f"Available types: {available}"
            )
        return gateway_class(config)

    @staticmethod
    def get_default_gateway() -> BasePaymentGateway:
        """
        Get the default payment gateway.

        Returns:
            Default gateway instance

        Raises:
            ValueError: If no default gateway is configured
        """
        from apps.payments.models import PaymentGatewayConfig

        config = PaymentGatewayConfig.objects.filter(
            is_active=True,
            is_default=True
        ).first()

        if not config:
            raise ValueError(
                "No default payment gateway configured. "
                "Please configure a gateway in the admin panel."
            )

        return PaymentGatewayFactory.get_gateway(config)

    @staticmethod
    def get_gateway_by_name(name: str) -> BasePaymentGateway:
        """
        Get a gateway by its configuration name.

        Args:
            name: Gateway config name (e.g., 'stripe_us')

        Returns:
            Gateway instance

        Raises:
            ValueError: If gateway config not found or inactive
        """
        from apps.payments.models import PaymentGatewayConfig

        config = PaymentGatewayConfig.objects.filter(
            name=name,
            is_active=True
        ).first()

        if not config:
            raise ValueError(f"Gateway config '{name}' not found or inactive")

        return PaymentGatewayFactory.get_gateway(config)

    @staticmethod
    def get_gateway_for_currency(currency: str) -> Optional[BasePaymentGateway]:
        """
        Get the best gateway for a specific currency.

        Args:
            currency: ISO currency code (e.g., 'USD')

        Returns:
            Gateway instance or None if no matching gateway
        """
        from apps.payments.models import PaymentGatewayConfig

        config = PaymentGatewayConfig.objects.filter(
            is_active=True,
            supported_currencies__contains=[currency.upper()]
        ).order_by('-priority', '-is_default').first()

        if config:
            return PaymentGatewayFactory.get_gateway(config)
        return None

    @staticmethod
    def get_available_gateways() -> list[str]:
        """Get list of registered gateway types."""
        return list(GATEWAY_REGISTRY.keys())

    @staticmethod
    def is_gateway_registered(gateway_type: str) -> bool:
        """Check if a gateway type is registered."""
        return gateway_type in GATEWAY_REGISTRY
