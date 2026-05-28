from datetime import date, timedelta
import random
import pandas as pd
from django.core.management.base import BaseCommand
from accounts.models import User
from shops.models import Shop
from products.models import Product
from ml_engine.services import DATASET_PATH


class Command(BaseCommand):
    help = "Seed multiple shops and products using ML dataset"

    def handle(self, *args, **options):
        owners = []
        owner_specs = [
            ("blinkit.owner@freshtrack.ai", "Blinkit Fresh Hub"),
            ("swiggy.owner@freshtrack.ai", "Swiggy Instamart"),
            ("amazon.owner@freshtrack.ai", "Amazon Fresh"),
        ]
        for email, name in owner_specs:
            owner, _ = User.objects.get_or_create(
                email=email,
                defaults={
                    "name": name,
                    "phone_number": "9000000000",
                    "role": "owner",
                },
            )
            if not owner.has_usable_password():
                owner.set_password("owner@123")
                owner.save(update_fields=["password"])
            owners.append(owner)

        shops = []
        for idx, owner in enumerate(owners):
            shop, _ = Shop.objects.get_or_create(
                owner=owner,
                name=owner.name,
                defaults={"location": ["Bengaluru", "Mysuru", "Hyderabad"][idx]},
            )
            shops.append(shop)

        dataset = pd.read_csv(DATASET_PATH)
        image_map = {
            "Milk": "https://images.unsplash.com/photo-1550583724-12558197670e?auto=format&fit=crop&w=800&q=60",
            "Tomato": "https://images.unsplash.com/photo-1518977676601-b53f02bad673?auto=format&fit=crop&w=800&q=60",
            "Paneer": "https://images.unsplash.com/photo-1552767059-ce182ead6c1b?auto=format&fit=crop&w=800&q=60",
            "Lettuce": "https://images.unsplash.com/photo-1622206141540-581306f9e607?auto=format&fit=crop&w=800&q=60",
            "Chicken": "https://images.unsplash.com/photo-1587593810167-a84920ea0781?auto=format&fit=crop&w=800&q=60",
            "Peas": "https://images.unsplash.com/photo-1546850854-3487f8725807?auto=format&fit=crop&w=800&q=60",
            "Fish": "https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?auto=format&fit=crop&w=800&q=60",
            "Onion": "https://images.unsplash.com/photo-1508747703725-719777637510?auto=format&fit=crop&w=800&q=60",
        }

        catalog = {
            "Fruits": [
                ("Apple", "https://images.unsplash.com/photo-1560806887-1e4cd0b6bcd6?auto=format&fit=crop&w=800&q=60", "room_temperature", 14),
                ("Banana", "https://images.unsplash.com/photo-1571771894821-ad990241274d?auto=format&fit=crop&w=800&q=60", "room_temperature", 6),
                ("Orange", "https://images.unsplash.com/photo-1547514701-42782101795e?auto=format&fit=crop&w=800&q=60", "room_temperature", 10),
            ],
            "Milk Products": [
                ("Milk", image_map["Milk"], "fridge", 7),
                ("Curd", "https://images.unsplash.com/photo-1485962307416-993e145b0d0d?auto=format&fit=crop&w=800&q=60", "fridge", 7),
                ("Cheese", "https://images.unsplash.com/photo-1552767059-ce182ead6c1b?auto=format&fit=crop&w=800&q=60", "fridge", 21),
                ("Paneer", image_map["Paneer"], "fridge", 6),
            ],
            "Vegetables": [
                ("Tomato", image_map["Tomato"], "room_temperature", 5),
                ("Lettuce", image_map["Lettuce"], "fridge", 4),
                ("Peas", image_map["Peas"], "freezer", 25),
                ("Onion", image_map["Onion"], "room_temperature", 30),
            ],
            "Meat & Frozen": [
                ("Chicken", image_map["Chicken"], "freezer", 45),
                ("Fish", image_map["Fish"], "freezer", 30),
            ],
        }

        created = 0
        # Ensure dataset-derived products exist
        for _, row in dataset.iterrows():
            for shop in shops:
                product_name = f'{row["product_type"]} - {shop.name.split()[0]}'
                shelf_life = int(row["original_shelf_life"])
                manufacture_date = date.today() - timedelta(days=random.randint(1, 3))
                expiry_date = manufacture_date + timedelta(days=max(1, shelf_life))
                defaults = {
                    "category": row["product_type"],
                    "price": round(random.uniform(20, 250), 2),
                    "manufacturing_date": manufacture_date,
                    "expiry_date": expiry_date,
                    "storage_type": row["storage_type"],
                    "image": image_map.get(row["product_type"], ""),
                    "stock_quantity": random.randint(10, 80),
                }
                product, was_created = Product.objects.get_or_create(name=product_name, shop=shop, defaults=defaults)
                if not was_created and not product.image:
                    product.image = defaults["image"]
                    product.save(update_fields=["image"])
                if was_created:
                    created += 1

        # Add rich e-commerce catalog grouped by category for every shop
        for shop in shops:
            for category, items in catalog.items():
                for base_name, image, storage_type, shelf_life in items:
                    product_name = f"{base_name} ({category}) - {shop.name.split()[0]}"
                    manufacture_date = date.today() - timedelta(days=random.randint(0, 2))
                    expiry_date = manufacture_date + timedelta(days=max(1, shelf_life))
                    defaults = {
                        "category": category,
                        "price": round(random.uniform(30, 299), 2),
                        "manufacturing_date": manufacture_date,
                        "expiry_date": expiry_date,
                        "storage_type": storage_type,
                        "image": image,
                        "stock_quantity": random.randint(15, 120),
                    }
                    product, was_created = Product.objects.get_or_create(name=product_name, shop=shop, defaults=defaults)
                    if not was_created and not product.image:
                        product.image = defaults["image"]
                        product.save(update_fields=["image"])
                    if was_created:
                        created += 1

        self.stdout.write(self.style.SUCCESS(f"Seed complete. Products created: {created}"))
