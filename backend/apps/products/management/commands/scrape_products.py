import json
import re
import time
import requests
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from apps.categories.models import Category, SubCategory
from apps.products.models import Product, ProductImage, Tag


class Command(BaseCommand):
    help = 'Scrape products from khazanay.pk and import into database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--pages',
            type=int,
            default=5,
            help='Number of pages to scrape (default: 5)'
        )
        parser.add_argument(
            '--start-page',
            type=int,
            default=1,
            help='Starting page number (default: 1)'
        )
        parser.add_argument(
            '--bidding',
            action='store_true',
            help='Enable bidding for scraped products'
        )
        parser.add_argument(
            '--subcategory',
            type=str,
            default='Running Shoes',
            help='Subcategory name (default: Running Shoes)'
        )

    def handle(self, *args, **options):
        pages = options['pages']
        start_page = options['start_page']
        enable_bidding = options['bidding']
        subcategory_name = options['subcategory']

        # Create or get category and subcategory
        category, _ = Category.objects.get_or_create(
            name="Footwear",
            defaults={'status': 'active'}
        )
        subcategory, _ = SubCategory.objects.get_or_create(
            category=category,
            name=subcategory_name,
            defaults={'status': 'active'}
        )

        # Get or create bidding tag if needed
        bidding_tag = None
        if enable_bidding:
            bidding_tag, _ = Tag.objects.get_or_create(
                name=Tag.TagName.BIDDING_ENABLED,
                defaults={'is_system': True}
            )

        self.stdout.write(f"Using category: {category.name} > {subcategory.name}")
        if enable_bidding:
            self.stdout.write(self.style.WARNING("Bidding ENABLED for these products"))

        total_products = 0

        for page in range(start_page, start_page + pages):
            self.stdout.write(f"\nScraping page {page}...")
            products = self.scrape_page(page)

            for product_data in products:
                try:
                    product = self.create_product(product_data, category, subcategory, bidding_tag)
                    if product:
                        total_products += 1
                        tag_info = " [BIDDING]" if bidding_tag else ""
                        self.stdout.write(self.style.SUCCESS(f"  Created: {product.name}{tag_info}"))
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"  Error creating product: {e}"))

        self.stdout.write(self.style.SUCCESS(f"\nTotal products imported: {total_products}"))

    def scrape_page(self, page_num):
        """Scrape a single page and extract product data."""
        url = f"https://www.khazanay.pk/collections/mens-running-shoes?page={page_num}"

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            html = response.text

            products = self.extract_products_from_html(html)
            return products

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error fetching page {page_num}: {e}"))
            return []

    def extract_products_from_html(self, html):
        """Extract product data from HTML content."""
        products = []
        seen_names = set()

        # Find all script tags
        all_scripts = re.findall(r'<script[^>]*>([\s\S]*?)</script>', html)

        for script in all_scripts:
            # Find product variant objects with price data
            price_objects = re.findall(
                r'\{"id":(\d+),"price":(\d+),"name":"([^"]+)","public_title":"[^"]*","sku":"([^"]*)"\}',
                script
            )

            for match in price_objects:
                variant_id, price_paisa, full_name, sku = match

                # Parse name: "NIKE AIR MAX THEA - EUR 40.5 / Excellent / Black"
                base_name = full_name.split(' - ')[0].strip() if ' - ' in full_name else full_name

                # Skip if we've seen this product
                if base_name in seen_names:
                    continue
                seen_names.add(base_name)

                # Convert price from paisa to rupees
                price = Decimal(price_paisa) / 100

                products.append({
                    'name': base_name,
                    'price': price,
                    'sku': sku,
                })

        # Get product handles for images
        handles = re.findall(r'"handle"\s*:\s*"([^"]+)"', html)

        # Match products with handles (by index, they should align)
        for i, product in enumerate(products):
            if i < len(handles):
                product['handle'] = handles[i]
                product['url'] = f"https://www.khazanay.pk/products/{handles[i]}"

        return products

    def get_product_images(self, product_url):
        """Fetch product page to get multiple image URLs."""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        images = []

        try:
            response = requests.get(product_url, headers=headers, timeout=15)
            response.raise_for_status()
            html = response.text

            # Look for srcset images (product images)
            srcset_matches = re.findall(r'srcset="([^"]+)"', html)
            for srcset in srcset_matches:
                # Get highest resolution from srcset
                parts = srcset.split(',')
                if parts:
                    highest = parts[-1].strip().split(' ')[0]
                    # Filter for product images (shoes)
                    if 'shoe' in highest.lower() or 'product' in highest.lower():
                        if highest.startswith('//'):
                            highest = 'https:' + highest
                        if highest not in images:
                            images.append(highest)

            # Look for og:image meta tag as primary
            og_image = re.search(r'<meta[^>]*property="og:image"[^>]*content="([^"]+)"', html)
            if og_image:
                img_url = og_image.group(1)
                if img_url.startswith('//'):
                    img_url = 'https:' + img_url
                if img_url not in images:
                    images.insert(0, img_url)  # Primary image first

            # Also look for data-src attributes
            data_src_images = re.findall(r'data-src="([^"]+(?:shoe|product)[^"]*\.(?:jpg|png|webp))"', html, re.IGNORECASE)
            for img in data_src_images:
                if img.startswith('//'):
                    img = 'https:' + img
                if img not in images:
                    images.append(img)

        except Exception as e:
            self.stdout.write(self.style.WARNING(f"    Could not fetch product page: {e}"))

        return images[:5]  # Return up to 5 images

    def create_product(self, product_data, category, subcategory, bidding_tag=None):
        """Create a product in the database."""
        name = product_data.get('name', '').strip()
        if not name or len(name) < 3:
            return None

        # Clean up name
        name = re.sub(r'\s+', ' ', name)  # Remove extra spaces
        name = name.replace(' .', '').strip()  # Remove trailing dots

        # Check if product already exists
        if Product.objects.filter(name=name).exists():
            self.stdout.write(f"  Skipping (exists): {name}")
            return None

        price = product_data.get('price', Decimal('5999'))

        # Create product
        product = Product.objects.create(
            name=name,
            description=f"Premium {name} - Quality footwear for your active lifestyle. Authentic branded product.",
            category=category,
            sub_category=subcategory,
            price=price,
            quantity=10,
            status='active'
        )

        # Add bidding tag if provided
        if bidding_tag:
            product.tags.add(bidding_tag)

        # Try to get and save images
        product_url = product_data.get('url')
        if product_url:
            time.sleep(0.5)  # Be respectful to the server
            image_urls = self.get_product_images(product_url)
            for i, image_url in enumerate(image_urls):
                is_primary = (i == 0)
                self.download_and_save_image(product, image_url, is_primary=is_primary, sort_order=i)
                time.sleep(0.2)  # Small delay between image downloads

        return product

    def download_and_save_image(self, product, image_url, is_primary=True, sort_order=0):
        """Download image from URL and save to product."""
        try:
            # Fix URL if needed
            if image_url.startswith('//'):
                image_url = 'https:' + image_url

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(image_url, headers=headers, timeout=15)
            response.raise_for_status()

            # Determine file extension
            content_type = response.headers.get('content-type', '')
            if 'jpeg' in content_type or 'jpg' in content_type:
                ext = 'jpg'
            elif 'png' in content_type:
                ext = 'png'
            elif 'webp' in content_type:
                ext = 'webp'
            else:
                ext = 'jpg'

            import uuid
            filename = f"{product.slug}_{uuid.uuid4().hex[:8]}.{ext}"

            # Create ProductImage
            product_image = ProductImage(
                product=product,
                is_primary=is_primary,
                sort_order=sort_order
            )
            product_image.image.save(filename, ContentFile(response.content), save=True)
            self.stdout.write(f"    Image {sort_order + 1} saved for {product.name}")

        except Exception as e:
            self.stdout.write(self.style.WARNING(f"    Could not download image: {e}"))
