import os
import uuid

from django.conf import settings
from django.db import models

from apps.categories.models import Category, SubCategory
from core.models import BaseModel
from core.utils import generate_unique_slug


def product_image_upload_path(instance, filename):
    """Generate upload path for product images."""
    ext = filename.split('.')[-1]
    filename = f'{uuid.uuid4()}.{ext}'
    return os.path.join('products', str(instance.product.id), filename)


class Tag(BaseModel):
    """Product tag model."""

    class TagName(models.TextChoices):
        SOLD_OUT = 'sold_out', 'Sold Out'
        PREMIUM = 'premium', 'Premium'
        REFERRAL_ONLY = 'referral_only', 'Referral Only'
        BIDDING_ENABLED = 'bidding_enabled', 'Bidding Enabled'

    name = models.CharField(max_length=50, unique=True, choices=TagName.choices)
    is_system = models.BooleanField(
        default=False,
        help_text='System tags cannot be manually added/removed'
    )

    class Meta:
        db_table = 'tags'
        verbose_name = 'Tag'
        verbose_name_plural = 'Tags'

    def __str__(self):
        return self.get_name_display()


class Product(BaseModel):
    """Product model."""

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        INACTIVE = 'inactive', 'Inactive'

    class Gender(models.TextChoices):
        MEN = 'men', 'Men'
        WOMEN = 'women', 'Women'
        UNISEX = 'unisex', 'Unisex'

    SIZE_CHOICES = [
        ('36', '36'),
        ('37', '37'),
        ('38', '38'),
        ('39', '39'),
        ('40', '40'),
        ('41', '41'),
        ('42', '42'),
        ('43', '43'),
        ('44', '44'),
        ('45', '45'),
        ('46', '46'),
    ]

    sku = models.CharField(max_length=50, unique=True, blank=True)
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='products'
    )
    sub_category = models.ForeignKey(
        SubCategory,
        on_delete=models.PROTECT,
        related_name='products'
    )
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=0)
    gender = models.CharField(max_length=10, choices=Gender.choices, default=Gender.MEN)
    size = models.CharField(max_length=5, choices=SIZE_CHOICES, default='42')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    tags = models.ManyToManyField(Tag, through='ProductTag', related_name='products', blank=True)

    class Meta:
        db_table = 'products'
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.sku:
            self.sku = f'SKU-{uuid.uuid4().hex[:8].upper()}'
        if not self.slug:
            self.slug = generate_unique_slug(Product, self.name)
        super().save(*args, **kwargs)

    @property
    def is_sold_out(self):
        return self.quantity == 0

    @property
    def is_active(self):
        return (
            self.status == self.Status.ACTIVE
            and self.category.is_active
            and self.sub_category.is_active
        )

    @property
    def primary_image(self):
        return self.images.filter(is_primary=True).first()

    @property
    def is_bidding_enabled(self):
        return self.tags.filter(name=Tag.TagName.BIDDING_ENABLED).exists()

    @property
    def is_premium(self):
        return self.tags.filter(name=Tag.TagName.PREMIUM).exists()

    @property
    def is_referral_only(self):
        return self.tags.filter(name=Tag.TagName.REFERRAL_ONLY).exists()


class ProductImage(BaseModel):
    """Product image model."""

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images'
    )
    image = models.ImageField(upload_to=product_image_upload_path)
    is_primary = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'product_images'
        verbose_name = 'Product Image'
        verbose_name_plural = 'Product Images'
        ordering = ['sort_order', 'created_at']

    def __str__(self):
        return f'Image for {self.product.name}'

    def save(self, *args, **kwargs):
        # If this is being set as primary, unset other primaries
        if self.is_primary:
            ProductImage.objects.filter(
                product=self.product,
                is_primary=True
            ).exclude(pk=self.pk).update(is_primary=False)
        # If no primary exists and this is first image, make it primary
        elif not self.pk and not ProductImage.objects.filter(product=self.product, is_primary=True).exists():
            self.is_primary = True
        super().save(*args, **kwargs)


class ProductTag(BaseModel):
    """Through model for Product-Tag relationship."""

    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE)

    class Meta:
        db_table = 'product_tags'
        verbose_name = 'Product Tag'
        verbose_name_plural = 'Product Tags'
        unique_together = ['product', 'tag']

    def __str__(self):
        return f'{self.product.name} - {self.tag.name}'
