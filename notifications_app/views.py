from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta
from .models import Notification
from .serializers import NotificationSerializer
from orders.models import OrderItem
from ml_engine.services import get_recipe_suggestions, get_average_shelf_life

# Categories that are considered fresh produce (predict expiry based on purchase date)
FRESH_PRODUCE_CATEGORIES = [
    'Fruits', 'Vegetables', 'Apple', 'Banana', 'Orange', 'Tomato', 'Onion', 'Potato', 
    'Carrot', 'Spinach', 'Lettuce', 'Broccoli', 'Cauliflower', 'Mushroom', 'Peas', 
    'Corn', 'Beans', 'Fish', 'Chicken', 'Meat', 'Eggs'
]

def is_fresh_produce(category):
    """Check if a product category is fresh produce"""
    category_lower = category.lower()
    return any(fp.lower() in category_lower or category_lower in fp.lower() 
              for fp in FRESH_PRODUCE_CATEGORIES)


class NotificationAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        queryset = Notification.objects.filter(user=request.user).order_by("-created_at")
        return Response(NotificationSerializer(queryset, many=True).data)


class ExpiringItemsAPIView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get user's expiring items (expiring within 5 days) with recipe suggestions"""
        cutoff_date = timezone.now().date() + timedelta(days=5)
        today = timezone.now().date()
        
        # Get all user's order items with successful payments
        user_items = OrderItem.objects.filter(
            order__user=request.user,
            order__payment_status="Success"
        ).select_related("product", "order")
        
        items_data = []
        for item in user_items:
            # Determine expiry date based on product type
            if is_fresh_produce(item.product.category):
                # For fresh produce, predict expiry based on purchase date + average shelf life
                shelf_life = get_average_shelf_life(item.product.category)
                if shelf_life:
                    predicted_expiry = item.purchase_date + timedelta(days=shelf_life)
                    expiry_date = predicted_expiry
                else:
                    # Fallback to product expiry date if no prediction available
                    expiry_date = item.product.expiry_date
            else:
                # For packed foods, use the manufacturing/expiry dates
                expiry_date = item.product.expiry_date
            
            # Only include items expiring within 5 days
            if expiry_date <= cutoff_date and expiry_date >= today:
                days_left = (expiry_date - today).days
                
                # Get recipe suggestions
                recipes = get_recipe_suggestions(item.product.name)
                
                alert_text = (
                    "Use today or donate it now." if days_left == 0 else
                    "Use it tomorrow or donate it before it spoils." if days_left == 1 else
                    "Use it soon or donate it before the expiry date."
                )
                recipe_text = recipes or "No recipe suggestions available."
                urgency = (
                    "Expiring Today" if days_left == 0 else
                    "Expiring Tomorrow" if days_left == 1 else f"Expiring in {days_left} days"
                )
                items_data.append({
                    "id": item.id,
                    "product_name": item.product.name,
                    "category": item.product.category,
                    "storage_type": item.product.storage_type,
                    "expiry_date": expiry_date,
                    "days_left": days_left,
                    "quantity": item.quantity,
                    "price": str(item.product.price),
                    "urgency": urgency,
                    "alert_text": alert_text,
                    "message": f"{item.product.name} is {urgency}. {alert_text}",
                    "recipes": recipe_text,
                    "is_fresh_produce": is_fresh_produce(item.product.category),
                })
        
        # Sort by expiry date
        items_data.sort(key=lambda x: x["expiry_date"])
        
        return Response({
            "expiring_items_count": len(items_data),
            "items": items_data,
        })
