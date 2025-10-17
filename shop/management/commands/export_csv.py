import csv
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from shop.models import Product, Category, Order, OrderItem


class Command(BaseCommand):
    help = 'Экспорт данных в CSV (products|orders)'

    def add_arguments(self, parser):
        parser.add_argument('entity', choices=['products', 'orders'])
        parser.add_argument('--out', required=True, help='Путь к выходному CSV')

    def handle(self, *args, **options):
        entity = options['entity']
        out_path = Path(options['out'])
        out_path.parent.mkdir(parents=True, exist_ok=True)

        if entity == 'products':
            fields = ['id', 'name', 'description', 'price', 'stock_quantity', 'category_id', 'is_active']
            rows = Product.objects.values(*fields)
        elif entity == 'orders':
            fields = ['order_id', 'product_id', 'quantity', 'price']
            rows = OrderItem.objects.values('order_id', 'product_id', 'quantity', 'price')
        else:
            raise CommandError('Unknown entity')

        with out_path.open('w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for r in rows:
                writer.writerow(r)

        self.stdout.write(self.style.SUCCESS(f'Экспортировано {len(list(rows))} записей в {out_path}'))


