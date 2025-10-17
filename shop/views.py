from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg, F
from django.db import transaction
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from decimal import Decimal
import json

from .models import (
    Product, Category, ShoppingCart, Order, OrderItem, 
    ProductReview, ShippingAddress, Discount, UserProfile
)
from .forms import (
    CustomUserCreationForm, UserProfileForm, ProductSearchForm,
    ProductReviewForm, ShippingAddressForm, CheckoutForm, ContactForm, CartUpdateForm
)

def home(request):
    """Главная страница с популярными товарами"""
    featured_products = Product.objects.filter(is_active=True)[:8]
    categories = Category.objects.filter(parent_category__isnull=True)[:6]
    
    context = {
        'featured_products': featured_products,
        'categories': categories,
    }
    return render(request, 'shop/home.html', context)

def report_top_products_csv(request):
    """Экспорт отчета top products (VIEW shop_top_products) в CSV"""
    from django.db import connection
    import csv
    from io import StringIO

    with connection.cursor() as cur:
        cur.execute("SELECT product_id, name, total_qty, revenue FROM shop_top_products")
        rows = cur.fetchall()

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['product_id', 'name', 'total_qty', 'revenue'])
    for r in rows:
        writer.writerow(r)

    return JsonResponse({'csv': output.getvalue()})

def product_list(request):
    """Список товаров с фильтрацией и поиском"""
    products = Product.objects.filter(is_active=True)
    search_form = ProductSearchForm(request.GET)
    
    if search_form.is_valid():
        search_query = search_form.cleaned_data.get('search_query')
        category = search_form.cleaned_data.get('category')
        min_price = search_form.cleaned_data.get('min_price')
        max_price = search_form.cleaned_data.get('max_price')
        
        if search_query:
            products = products.filter(
                Q(name__icontains=search_query) | 
                Q(description__icontains=search_query)
            )
        
        if category:
            products = products.filter(category=category)
        
        if min_price:
            products = products.filter(price__gte=min_price)
        
        if max_price:
            products = products.filter(price__lte=max_price)
    
    # Пагинация
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)
    
    context = {
        'products': products,
        'search_form': search_form,
        'categories': Category.objects.all(),
    }
    return render(request, 'shop/product_list.html', context)

def product_detail(request, product_id):
    """Детальная страница товара"""
    product = get_object_or_404(Product, id=product_id, is_active=True)
    reviews = ProductReview.objects.filter(product=product)
    average_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    
    # Проверяем, есть ли товар в корзине пользователя
    cart_item = None
    if request.user.is_authenticated:
        try:
            cart_item = ShoppingCart.objects.get(user=request.user, product=product)
        except ShoppingCart.DoesNotExist:
            pass
    
    if request.method == 'POST' and request.user.is_authenticated:
        review_form = ProductReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            messages.success(request, 'Отзыв добавлен!')
            return redirect('product_detail', product_id=product.id)
    else:
        review_form = ProductReviewForm()
    
    context = {
        'product': product,
        'reviews': reviews,
        'average_rating': average_rating,
        'review_form': review_form,
        'cart_item': cart_item,
    }
    return render(request, 'shop/product_detail.html', context)

def category_detail(request, category_id):
    """Страница категории товаров"""
    category = get_object_or_404(Category, id=category_id)
    products = Product.objects.filter(category=category, is_active=True)
    
    # Пагинация
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)
    
    context = {
        'category': category,
        'products': products,
    }
    return render(request, 'shop/category_detail.html', context)

@login_required
def add_to_cart(request, product_id):
    """Добавление товара в корзину"""
    product = get_object_or_404(Product, id=product_id, is_active=True)
    quantity = int(request.POST.get('quantity', 1))
    
    cart_item, created = ShoppingCart.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': quantity}
    )
    
    if not created:
        cart_item.quantity += quantity
        cart_item.save()
    
    messages.success(request, f'{product.name} добавлен в корзину!')
    return redirect('product_detail', product_id=product.id)

@login_required
def cart_view(request):
    """Просмотр корзины"""
    cart_items = ShoppingCart.objects.filter(user=request.user)
    total = sum(item.product.price * item.quantity for item in cart_items)
    
    context = {
        'cart_items': cart_items,
        'total': total,
    }
    return render(request, 'shop/cart.html', context)

@login_required
@require_POST
def update_cart(request, cart_item_id):
    """Обновление количества товара в корзине"""
    cart_item = get_object_or_404(ShoppingCart, id=cart_item_id, user=request.user)
    quantity = int(request.POST.get('quantity', 1))
    
    if quantity <= 0:
        cart_item.delete()
        messages.success(request, 'Товар удален из корзины!')
    else:
        cart_item.quantity = quantity
        cart_item.save()
        messages.success(request, 'Количество обновлено!')
    
    return redirect('cart')

@login_required
def remove_from_cart(request, cart_item_id):
    """Удаление товара из корзины"""
    cart_item = get_object_or_404(ShoppingCart, id=cart_item_id, user=request.user)
    cart_item.delete()
    messages.success(request, 'Товар удален из корзины!')
    return redirect('cart')

@login_required
def checkout(request):
    """Оформление заказа"""
    cart_items = ShoppingCart.objects.filter(user=request.user)
    
    if not cart_items:
        messages.warning(request, 'Ваша корзина пуста!')
        return redirect('cart')
    
    total = sum(item.product.price * item.quantity for item in cart_items)
    
    if request.method == 'POST':
        checkout_form = CheckoutForm(request.POST)
        shipping_form = ShippingAddressForm(request.POST)
        
        if checkout_form.is_valid() and shipping_form.is_valid():
            try:
                with transaction.atomic():
                    # Пересчитаем total и проверим наличие
                    refreshed_items = list(ShoppingCart.objects.select_for_update().filter(user=request.user))
                    if not refreshed_items:
                        messages.warning(request, 'Ваша корзина пуста!')
                        return redirect('cart')
                    total_amount = 0
                    for item in refreshed_items:
                        if item.product.stock_quantity < item.quantity:
                            messages.error(request, f'Недостаточно товара: {item.product.name}')
                            return redirect('cart')
                        total_amount += item.product.price * item.quantity

                    order = Order.objects.create(
                        user=request.user,
                        total_amount=total_amount,
                        status='processing'
                    )

                    for item in refreshed_items:
                        # Списываем со склада
                        Product.objects.filter(id=item.product.id, stock_quantity__gte=item.quantity).update(
                            stock_quantity=F('stock_quantity') - item.quantity
                        )
                        OrderItem.objects.create(
                            order=order,
                            product=item.product,
                            quantity=item.quantity,
                            price=item.product.price
                        )

                    shipping_address = shipping_form.save(commit=False)
                    shipping_address.user = request.user
                    shipping_address.save()

                    # Очищаем корзину
                    ShoppingCart.objects.filter(user=request.user).delete()

                messages.success(request, 'Заказ успешно оформлен!')
                return redirect('order_detail', order_id=order.id)
            except Exception:
                messages.error(request, 'Ошибка оформления заказа. Попробуйте позже.')
                return redirect('cart')
    else:
        checkout_form = CheckoutForm()
        shipping_form = ShippingAddressForm()
    
    context = {
        'cart_items': cart_items,
        'total': total,
        'checkout_form': checkout_form,
        'shipping_form': shipping_form,
    }
    return render(request, 'shop/checkout.html', context)

@login_required
def order_detail(request, order_id):
    """Детали заказа"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order_items = OrderItem.objects.filter(order=order)
    
    context = {
        'order': order,
        'order_items': order_items,
    }
    return render(request, 'shop/order_detail.html', context)

@login_required
def order_history(request):
    """История заказов"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'orders': orders,
    }
    return render(request, 'shop/order_history.html', context)

def register(request):
    """Регистрация пользователя"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    
    context = {'form': form}
    return render(request, 'shop/register.html', context)

@login_required
def profile(request):
    """Профиль пользователя"""
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль обновлен!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile)
    
    context = {'form': form, 'profile': profile}
    return render(request, 'shop/profile.html', context)

def contact(request):
    """Страница контактов"""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            # Здесь можно добавить отправку email
            messages.success(request, 'Сообщение отправлено!')
            return redirect('contact')
    else:
        form = ContactForm()
    
    context = {'form': form}
    return render(request, 'shop/contact.html', context)

def about(request):
    """О нас"""
    return render(request, 'shop/about.html')

def cart_count_api(request):
    """API для получения количества товаров в корзине"""
    if request.user.is_authenticated:
        count = ShoppingCart.objects.filter(user=request.user).count()
    else:
        count = 0
    
    return JsonResponse({'count': count})

def reports(request):
    """Страница аналитики: топ-товары по продажам"""
    from django.db import connection
    with connection.cursor() as cur:
        cur.execute("SELECT name, total_qty, revenue FROM shop_top_products LIMIT 10")
        rows = cur.fetchall()
    labels = [r[0] for r in rows]
    qty = [int(r[1]) for r in rows]
    revenue = [float(r[2]) for r in rows]
    context = { 'labels': labels, 'qty': qty, 'revenue': revenue }
    return render(request, 'shop/reports.html', context)
