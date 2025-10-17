import csv
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from shop.models import Product, Category
from django.db import transaction


class Command(BaseCommand):
    help = 'Импорт товаров из CSV (поля: name,description,price,stock_quantity,category_name)'

    def add_arguments(self, parser):
        parser.add_argument('--file', required=True, help='Путь к CSV')

    def handle(self, *args, **options):
        path = Path(options['file'])
        if not path.exists():
            raise CommandError('Файл не найден')

        created = 0
        with path.open('r', newline='', encoding='utf-8') as f, transaction.atomic():
            reader = csv.DictReader(f)
            for row in reader:
                cat, _ = Category.objects.get_or_create(name=row['category_name'])
                Product.objects.create(
                    name=row['name'],
                    description=row.get('description') or '',
                    price=row.get('price') or 0,
                    stock_quantity=row.get('stock_quantity') or 0,
                    category=cat,
                )
                created += 1

        self.stdout.write(self.style.SUCCESS(f'Импортировано товаров: {created}'))


