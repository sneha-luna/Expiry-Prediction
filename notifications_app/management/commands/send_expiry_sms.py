from datetime import date
from django.core.management.base import BaseCommand
from orders.models import OrderItem
from notifications_app.models import Notification
from orders.services import send_sms


class Command(BaseCommand):
    help = "Send daily expiry alerts by SMS (5 days before expiry until expired)"

    def handle(self, *args, **options):
        today = date.today()
        items = OrderItem.objects.select_related("order__user", "product").all()
        sent_count = 0
        for item in items:
            days_left = (item.product.expiry_date - today).days
            if days_left <= 5:
                user = item.order.user
                msg = f"{item.product.name} expires in {days_left} day(s). Use it soon."
                if send_sms(user.phone_number, msg):
                    Notification.objects.create(user=user, message=msg, type="expiry_alert")
                    sent_count += 1
        self.stdout.write(self.style.SUCCESS(f"SMS alerts sent: {sent_count}"))
