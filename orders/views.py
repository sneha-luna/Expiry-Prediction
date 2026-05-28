from decimal import Decimal
from datetime import date
from django.conf import settings
from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Order, OrderItem
from .serializers import OrderSerializer
from products.models import Product
from notifications_app.models import Notification
from .services import create_razorpay_order, categorize_order_item


class OrderAPIView(APIView):
    def get(self, request):
        orders = Order.objects.filter(user=request.user).order_by("-created_at")
        return Response(OrderSerializer(orders, many=True).data)

    def post(self, request):
        items = request.data.get("items", [])
        if not items:
            return Response({"detail": "Cart items are required"}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            order = Order.objects.create(user=request.user, total_amount=Decimal("0.00"))
            total = Decimal("0.00")

            for item in items:
                product = Product.objects.select_for_update().get(id=item["product_id"])
                quantity = int(item.get("quantity", 1))
                if quantity <= 0:
                    return Response({"detail": "Quantity must be at least 1"}, status=status.HTTP_400_BAD_REQUEST)
                if product.stock_quantity < quantity:
                    return Response(
                        {"detail": f"Not enough stock for {product.name}. Available: {product.stock_quantity}"},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                category = categorize_order_item(product, date.today())
                OrderItem.objects.create(order=order, product=product, quantity=quantity, category=category)
                total += product.price * quantity

                product.stock_quantity -= quantity
                product.save(update_fields=["stock_quantity"])

            order.total_amount = total
            order.save(update_fields=["total_amount"])

        try:
            payment_order = create_razorpay_order(total)
        except ValueError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        Notification.objects.create(
            user=request.user,
            message=f"Order #{order.id} created. Proceed to payment.",
            type="payment",
        )
        return Response(
            {
                "order": OrderSerializer(order).data,
                "razorpay_order_id": payment_order["id"],
                "amount": payment_order["amount"],
                "currency": payment_order["currency"],
                "razorpay_key_id": settings.RAZORPAY_KEY_ID,
            },
            status=status.HTTP_201_CREATED,
        )


class PaymentVerifyAPIView(APIView):
    def post(self, request):
        order_id = request.data.get("order_id")
        payment_id = request.data.get("payment_id")
        payment_status = request.data.get("payment_status", "Success")
        order = Order.objects.get(id=order_id, user=request.user)
        order.payment_id = payment_id or ""
        order.payment_status = payment_status
        order.save(update_fields=["payment_id", "payment_status"])
        Notification.objects.create(
            user=request.user,
            message=f"Payment {payment_status} for order #{order.id}",
            type="payment",
        )
        return Response({"detail": "Payment status updated"})
