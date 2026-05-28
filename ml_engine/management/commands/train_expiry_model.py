from django.core.management.base import BaseCommand
from ml_engine.services import train_model


class Command(BaseCommand):
    help = "Train and save expiry prediction model"

    def handle(self, *args, **options):
        train_model()
        self.stdout.write(self.style.SUCCESS("Expiry model trained successfully"))
