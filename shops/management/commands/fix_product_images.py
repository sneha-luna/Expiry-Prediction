from django.core.management.base import BaseCommand
from products.models import Product


class Command(BaseCommand):
    help = "Fix product image URLs using product names and predefined image mappings."

    IMAGE_MAP = {
        "paneer": "https://images.unsplash.com/photo-1552767059-ce182ead6c1b?auto=format&fit=crop&w=800&q=60",
        "milk": "https://images.unsplash.com/photo-1550583724-12558197670e?auto=format&fit=crop&w=800&q=60",
        "cheese": "https://images.unsplash.com/photo-1552767059-ce182ead6c1b?auto=format&fit=crop&w=800&q=60",
        "curd": "https://images.unsplash.com/photo-1485962307416-993e145b0d0d?auto=format&fit=crop&w=800&q=60",
        "yogurt": "https://images.unsplash.com/photo-1485962307416-993e145b0d0d?auto=format&fit=crop&w=800&q=60",
        "peas": "https://images.unsplash.com/photo-1546850854-3487f8725807?auto=format&fit=crop&w=800&q=60",
        "fish": "https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?auto=format&fit=crop&w=800&q=60",
        "chicken": "https://images.unsplash.com/photo-1587593810167-a84920ea0781?auto=format&fit=crop&w=800&q=60",
        "onion": "https://images.unsplash.com/photo-1508747703725-719777637510?auto=format&fit=crop&w=800&q=60",
        "tomato": "https://images.unsplash.com/photo-1518977676601-b53f02bad673?auto=format&fit=crop&w=800&q=60",
        "lettuce": "https://images.unsplash.com/photo-1622206141540-581306f9e607?auto=format&fit=crop&w=800&q=60",
        "carrot": "https://images.unsplash.com/photo-1598170845058-32b9d6a5da37?auto=format&fit=crop&w=800&q=60",
        "broccoli": "https://images.unsplash.com/photo-1584270354949-c26b0d5b4a0c?auto=format&fit=crop&w=800&q=60",
        "spinach": "https://images.unsplash.com/photo-1576045057995-568f588f82fb?auto=format&fit=crop&w=800&q=60",
        "cucumber": "https://images.unsplash.com/photo-1449339043519-7d3a95baf5f1?auto=format&fit=crop&w=800&q=60",
        "potato": "https://images.unsplash.com/photo-1518977676601-b53f02bad673?auto=format&fit=crop&w=800&q=60",
        "egg": "https://images.unsplash.com/photo-1582722472251-89359e1966a3?auto=format&fit=crop&w=800&q=60",
        "butter": "https://images.unsplash.com/photo-1589985270826-4b7bf0a35c18?auto=format&fit=crop&w=800&q=60",
        "bread": "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=800&q=60",
        "rice": "https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=800&q=60",
        "flour": "https://images.unsplash.com/photo-1627485750581-58a032429b98?auto=format&fit=crop&w=800&q=60",
        "apple": "https://images.unsplash.com/photo-1560806887-1e4cd0b6bcd6?auto=format&fit=crop&w=800&q=60",
        "banana": "https://images.unsplash.com/photo-1571771894821-ad990241274d?auto=format&fit=crop&w=800&q=60",
    }

    def get_expected_image(self, name: str) -> str:
        if not name:
            return ""
        name_lower = name.lower()
        for key, url in self.IMAGE_MAP.items():
            if key in name_lower:
                return url
        return ""

    def handle(self, *args, **options):
        products = Product.objects.all()
        updated = 0
        skipped = 0
        for product in products:
            expected_url = self.get_expected_image(product.name)
            if not expected_url:
                skipped += 1
                continue
            current_image = (product.image or "").strip()
            if current_image != expected_url:
                product.image = expected_url
                product.save(update_fields=["image"])
                updated += 1
        self.stdout.write(self.style.SUCCESS(
            f"Product image fix complete. Updated: {updated}, skipped (no match): {skipped}."
        ))
