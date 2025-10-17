from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from shop.models import Category, Product, ProductVariant, UserProfile

User = get_user_model()

class Command(BaseCommand):
    help = 'Заполняет базу данных тестовыми данными'

    def handle(self, *args, **options):
        self.stdout.write('Создание тестовых данных...')
        
        # Создаем категории
        categories_data = [
            {'name': 'Мужская одежда', 'description': 'Стильная мужская одежда'},
            {'name': 'Женская одежда', 'description': 'Элегантная женская одежда'},
            {'name': 'Детская одежда', 'description': 'Удобная детская одежда'},
            {'name': 'Обувь', 'description': 'Качественная обувь для всей семьи'},
            {'name': 'Аксессуары', 'description': 'Модные аксессуары'},
        ]
        
        categories = []
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={'description': cat_data['description']}
            )
            categories.append(category)
            if created:
                self.stdout.write(f'Создана категория: {category.name}')
        
        # Создаем товары
        products_data = [
            {
                'name': 'Классическая рубашка',
                'description': 'Элегантная мужская рубашка из хлопка. Идеально подходит для офиса и повседневной носки.',
                'price': 2500.00,
                'stock_quantity': 50,
                'category': categories[0]
            },
            {
                'name': 'Джинсы прямого кроя',
                'description': 'Стильные мужские джинсы из качественного денима. Удобный прямой крой.',
                'price': 3500.00,
                'stock_quantity': 30,
                'category': categories[0]
            },
            {
                'name': 'Платье макси',
                'description': 'Элегантное женское платье макси. Идеально для особых случаев.',
                'price': 4500.00,
                'stock_quantity': 25,
                'category': categories[1]
            },
            {
                'name': 'Блузка с рюшами',
                'description': 'Романтичная женская блузка с декоративными рюшами.',
                'price': 2800.00,
                'stock_quantity': 40,
                'category': categories[1]
            },
            {
                'name': 'Детский комбинезон',
                'description': 'Удобный детский комбинезон из мягкой ткани.',
                'price': 1200.00,
                'stock_quantity': 60,
                'category': categories[2]
            },
            {
                'name': 'Кроссовки спортивные',
                'description': 'Удобные спортивные кроссовки для активного образа жизни.',
                'price': 5500.00,
                'stock_quantity': 20,
                'category': categories[3]
            },
            {
                'name': 'Кожаный ремень',
                'description': 'Качественный кожаный ремень с металлической пряжкой.',
                'price': 1500.00,
                'stock_quantity': 35,
                'category': categories[4]
            },
            {
                'name': 'Сумка через плечо',
                'description': 'Стильная женская сумка через плечо из натуральной кожи.',
                'price': 3200.00,
                'stock_quantity': 15,
                'category': categories[4]
            }
        ]
        
        products = []
        for prod_data in products_data:
            product, created = Product.objects.get_or_create(
                name=prod_data['name'],
                defaults={
                    'description': prod_data['description'],
                    'price': prod_data['price'],
                    'stock_quantity': prod_data['stock_quantity'],
                    'category': prod_data['category']
                }
            )
            products.append(product)
            if created:
                self.stdout.write(f'Создан товар: {product.name}')
        
        # Создаем варианты товаров
        variants_data = [
            {'product': products[0], 'color': 'Белый', 'size': 'M', 'stock_quantity': 10},
            {'product': products[0], 'color': 'Белый', 'size': 'L', 'stock_quantity': 15},
            {'product': products[0], 'color': 'Голубой', 'size': 'M', 'stock_quantity': 12},
            {'product': products[1], 'color': 'Синий', 'size': '32', 'stock_quantity': 8},
            {'product': products[1], 'color': 'Синий', 'size': '34', 'stock_quantity': 10},
            {'product': products[1], 'color': 'Черный', 'size': '32', 'stock_quantity': 6},
            {'product': products[2], 'color': 'Черный', 'size': 'S', 'stock_quantity': 5},
            {'product': products[2], 'color': 'Черный', 'size': 'M', 'stock_quantity': 8},
            {'product': products[2], 'color': 'Красный', 'size': 'M', 'stock_quantity': 7},
            {'product': products[3], 'color': 'Белый', 'size': 'S', 'stock_quantity': 10},
            {'product': products[3], 'color': 'Розовый', 'size': 'M', 'stock_quantity': 12},
            {'product': products[4], 'color': 'Голубой', 'size': '2 года', 'stock_quantity': 20},
            {'product': products[4], 'color': 'Розовый', 'size': '3 года', 'stock_quantity': 18},
            {'product': products[5], 'color': 'Белый', 'size': '42', 'stock_quantity': 5},
            {'product': products[5], 'color': 'Черный', 'size': '42', 'stock_quantity': 8},
            {'product': products[5], 'color': 'Серый', 'size': '44', 'stock_quantity': 7},
            {'product': products[6], 'color': 'Коричневый', 'size': 'L', 'stock_quantity': 15},
            {'product': products[6], 'color': 'Черный', 'size': 'L', 'stock_quantity': 20},
            {'product': products[7], 'color': 'Черный', 'size': 'Универсальный', 'stock_quantity': 8},
            {'product': products[7], 'color': 'Коричневый', 'size': 'Универсальный', 'stock_quantity': 7},
        ]
        
        for var_data in variants_data:
            variant, created = ProductVariant.objects.get_or_create(
                product=var_data['product'],
                color=var_data['color'],
                size=var_data['size'],
                defaults={'stock_quantity': var_data['stock_quantity']}
            )
            if created:
                self.stdout.write(f'Создан вариант: {variant}')
        
        # Создаем тестового пользователя
        test_user, created = User.objects.get_or_create(
            username='testuser',
            defaults={
                'email': 'test@example.com',
                'first_name': 'Тест',
                'last_name': 'Пользователь',
                'phone_number': '+7 (999) 123-45-67'
            }
        )
        
        if created:
            test_user.set_password('testpass123')
            test_user.save()
            
            # Создаем профиль пользователя
            UserProfile.objects.get_or_create(
                user=test_user,
                defaults={
                    'gender': 'M',
                    'bio': 'Тестовый пользователь для демонстрации'
                }
            )
            self.stdout.write('Создан тестовый пользователь: testuser (пароль: testpass123)')
        
        self.stdout.write(
            self.style.SUCCESS('Тестовые данные успешно созданы!')
        )
        self.stdout.write('Доступные данные:')
        self.stdout.write(f'- Категории: {Category.objects.count()}')
        self.stdout.write(f'- Товары: {Product.objects.count()}')
        self.stdout.write(f'- Варианты товаров: {ProductVariant.objects.count()}')
        self.stdout.write(f'- Пользователи: {User.objects.count()}')
