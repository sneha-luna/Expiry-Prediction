from django.core.management.base import BaseCommand
from ml_engine.services import train_model


class Command(BaseCommand):
    help = 'Train the ML model with expanded food shelf life dataset'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting model training...'))
        try:
            train_model()
            self.stdout.write(self.style.SUCCESS('✓ Model trained successfully with expanded dataset!'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'✗ Training failed: {str(e)}'))
