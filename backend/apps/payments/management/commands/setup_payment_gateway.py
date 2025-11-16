"""
Management command to set up payment gateways.

Usage:
    # Setup mock gateway for testing
    python manage.py setup_payment_gateway mock

    # Setup Stripe gateway
    python manage.py setup_payment_gateway stripe --secret-key sk_test_xxx --public-key pk_test_xxx

    # Setup Stripe with webhook secret
    python manage.py setup_payment_gateway stripe --secret-key sk_test_xxx --public-key pk_test_xxx --webhook-secret whsec_xxx
"""

from django.core.management.base import BaseCommand, CommandError
from django.conf import settings

from apps.payments.models import PaymentGatewayConfig, GatewayType


class Command(BaseCommand):
    help = 'Set up a payment gateway configuration'

    def add_arguments(self, parser):
        parser.add_argument(
            'gateway_type',
            type=str,
            choices=['stripe', 'mock'],
            help='Type of payment gateway to set up'
        )
        parser.add_argument(
            '--name',
            type=str,
            help='Unique name for this gateway config (default: gateway_type)'
        )
        parser.add_argument(
            '--display-name',
            type=str,
            help='Display name shown to customers'
        )
        parser.add_argument(
            '--secret-key',
            type=str,
            help='API secret key (for Stripe)'
        )
        parser.add_argument(
            '--public-key',
            type=str,
            help='API public key (for Stripe)'
        )
        parser.add_argument(
            '--webhook-secret',
            type=str,
            help='Webhook secret (for Stripe)'
        )
        parser.add_argument(
            '--default',
            action='store_true',
            help='Set as default gateway'
        )
        parser.add_argument(
            '--update',
            action='store_true',
            help='Update existing gateway if it exists'
        )

    def handle(self, *args, **options):
        gateway_type = options['gateway_type']
        name = options['name'] or gateway_type
        display_name = options['display_name']
        is_default = options['default']
        update = options['update']

        # Check if gateway already exists
        existing = PaymentGatewayConfig.objects.filter(name=name).first()
        if existing and not update:
            raise CommandError(
                f"Gateway '{name}' already exists. Use --update to modify it."
            )

        if gateway_type == 'mock':
            config = self._setup_mock(name, display_name, is_default, existing)
        elif gateway_type == 'stripe':
            config = self._setup_stripe(name, display_name, is_default, existing, options)
        else:
            raise CommandError(f"Unknown gateway type: {gateway_type}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully {'updated' if existing else 'created'} "
                f"gateway: {config.display_name} ({config.name})"
            )
        )

        if config.is_default:
            self.stdout.write(
                self.style.SUCCESS(f"  -> Set as default gateway")
            )

    def _setup_mock(self, name, display_name, is_default, existing):
        """Set up mock gateway for testing."""
        defaults = {
            'display_name': display_name or 'Test Payment',
            'gateway_type': GatewayType.MOCK,
            'is_active': True,
            'is_default': is_default,
            'credentials': {},
            'settings': {
                'simulate_success': True,
                'simulate_delay': 1,  # seconds
            },
            'supported_currencies': ['USD', 'EUR', 'GBP'],
            'supported_countries': ['US', 'CA', 'GB', 'DE', 'FR'],
        }

        if existing:
            for key, value in defaults.items():
                if key == 'is_default' and not is_default:
                    continue  # Don't override default unless explicitly set
                setattr(existing, key, value)
            existing.save()
            return existing
        else:
            return PaymentGatewayConfig.objects.create(name=name, **defaults)

    def _setup_stripe(self, name, display_name, is_default, existing, options):
        """Set up Stripe gateway."""
        # Get credentials from options or settings
        secret_key = options.get('secret_key') or getattr(settings, 'STRIPE_SECRET_KEY', '')
        public_key = options.get('public_key') or getattr(settings, 'STRIPE_PUBLIC_KEY', '')
        webhook_secret = options.get('webhook_secret') or getattr(settings, 'STRIPE_WEBHOOK_SECRET', '')

        if not secret_key:
            raise CommandError(
                "Stripe secret key is required. "
                "Provide via --secret-key or STRIPE_SECRET_KEY environment variable."
            )

        defaults = {
            'display_name': display_name or 'Credit/Debit Card (Stripe)',
            'gateway_type': GatewayType.STRIPE,
            'is_active': True,
            'is_default': is_default,
            'credentials': {
                'secret_key': secret_key,
                'public_key': public_key,
                'webhook_secret': webhook_secret,
            },
            'settings': {
                'capture_method': 'automatic',
                'payment_method_types': ['card'],
            },
            'supported_currencies': ['USD', 'EUR', 'GBP', 'CAD', 'AUD', 'JPY'],
            'supported_countries': ['US', 'CA', 'GB', 'DE', 'FR', 'AU', 'JP'],
        }

        if existing:
            for key, value in defaults.items():
                if key == 'is_default' and not is_default:
                    continue
                setattr(existing, key, value)
            existing.save()
            return existing
        else:
            return PaymentGatewayConfig.objects.create(name=name, **defaults)
