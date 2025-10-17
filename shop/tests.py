from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Category, Product, ShoppingCart


class ApiTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user('u1', password='pass')
        self.cat = Category.objects.create(name='C1')
        self.prod = Product.objects.create(name='P1', description='d', price=10, stock_quantity=5, category=self.cat)

    def test_products_list(self):
        url = '/api/products/'
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)

    def test_cart_requires_auth(self):
        url = '/api/cart/'
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 403)
        self.client.login(username='u1', password='pass')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)


class CheckoutAtomicityTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user('u2', password='pass')
        self.client.login(username='u2', password='pass')
        self.cat = Category.objects.create(name='C2')
        self.prod = Product.objects.create(name='P2', description='d', price=10, stock_quantity=1, category=self.cat)
        ShoppingCart.objects.create(user=self.user, product=self.prod, quantity=2)

    def test_checkout_fails_on_insufficient_stock(self):
        resp = self.client.get(reverse('checkout'))
        self.assertEqual(resp.status_code, 200)
        resp = self.client.post(reverse('checkout'), {
            'payment_method': 'card',
            'delivery_method': 'standard',
            'discount_code': '',
            'address_line1': 'a', 'address_line2': '', 'city': 'c', 'postal_code': '1', 'country': 'ru', 'phone_number': ''
        })
        # Ожидаем редирект обратно в корзину из-за недостатка склада
        self.assertIn(resp.status_code, (302, 303))

# Create your tests here.
