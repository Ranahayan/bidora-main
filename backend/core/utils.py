import random
import string
from django.utils.text import slugify


def generate_unique_slug(model_class, value, slug_field='slug'):
    """Generate a unique slug for a model."""
    slug = slugify(value)
    unique_slug = slug
    counter = 1

    while model_class.objects.filter(**{slug_field: unique_slug}).exists():
        unique_slug = f'{slug}-{counter}'
        counter += 1

    return unique_slug


def generate_order_number():
    """Generate a unique order number."""
    prefix = 'ORD'
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    return f'{prefix}-{random_part}'


def generate_referral_code(length=8):
    """Generate a random referral code."""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))


def get_client_ip(request):
    """Get the client IP address from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip
