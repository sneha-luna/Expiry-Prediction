from datetime import date
from django.conf import settings
import razorpay
from twilio.rest import Client
from ml_engine.services import ml_predict_category, rule_based_category


def create_razorpay_order(amount_rupees):
    if not (settings.RAZORPAY_KEY_ID and settings.RAZORPAY_KEY_SECRET):
        raise ValueError("Razorpay keys missing. Set RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET in backend .env")
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    amount_paise = int(float(amount_rupees) * 100)
    order = client.order.create(
        {"amount": amount_paise, "currency": "INR", "payment_capture": 1}
    )
    return order


def categorize_order_item(product, purchase_date):
    days_since_purchase = (date.today() - purchase_date).days
    original_shelf_life = (product.expiry_date - product.manufacturing_date).days
    prediction = ml_predict_category(
        product_type=product.category,
        storage_type=product.storage_type,
        days_since_purchase=max(days_since_purchase, 0),
        original_shelf_life=max(original_shelf_life, 1),
    )
    return prediction or rule_based_category(product.expiry_date)


def send_sms(phone_number, message):
    if not (settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN and settings.TWILIO_FROM_NUMBER):
        return False
    client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
    client.messages.create(to=phone_number, from_=settings.TWILIO_FROM_NUMBER, body=message)
    return True
