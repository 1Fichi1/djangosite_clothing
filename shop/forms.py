from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import (
    User, UserProfile, Product, ProductReview, 
    ShippingAddress, Order, Discount
)

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    phone_number = forms.CharField(max_length=15, required=False)

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'phone_number', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.phone_number = self.cleaned_data['phone_number']
        if commit:
            user.save()
        return user

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['date_of_birth', 'gender', 'bio', 'profile_picture']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'bio': forms.Textarea(attrs={'rows': 4}),
        }

class ProductSearchForm(forms.Form):
    search_query = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Поиск товаров...',
            'class': 'form-control'
        })
    )
    category = forms.ModelChoiceField(
        queryset=None,
        required=False,
        empty_label="Все категории",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    min_price = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(attrs={
            'placeholder': 'Мин. цена',
            'class': 'form-control'
        })
    )
    max_price = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(attrs={
            'placeholder': 'Макс. цена',
            'class': 'form-control'
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Category
        self.fields['category'].queryset = Category.objects.all()

class ProductReviewForm(forms.ModelForm):
    class Meta:
        model = ProductReview
        fields = ['rating', 'review']
        widgets = {
            'rating': forms.Select(choices=[(i, i) for i in range(1, 6)]),
            'review': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Оставьте ваш отзыв...'}),
        }

class ShippingAddressForm(forms.ModelForm):
    class Meta:
        model = ShippingAddress
        fields = ['address_line1', 'address_line2', 'city', 'postal_code', 'country', 'phone_number']
        widgets = {
            'address_line1': forms.TextInput(attrs={'placeholder': 'Адрес строка 1'}),
            'address_line2': forms.TextInput(attrs={'placeholder': 'Адрес строка 2 (необязательно)'}),
            'city': forms.TextInput(attrs={'placeholder': 'Город'}),
            'postal_code': forms.TextInput(attrs={'placeholder': 'Почтовый индекс'}),
            'country': forms.TextInput(attrs={'placeholder': 'Страна'}),
            'phone_number': forms.TextInput(attrs={'placeholder': 'Номер телефона'}),
        }

class CheckoutForm(forms.Form):
    payment_method = forms.ChoiceField(
        choices=[
            ('card', 'Банковская карта'),
            ('paypal', 'PayPal'),
            ('bank_transfer', 'Банковский перевод'),
            ('cash_on_delivery', 'Наложенный платеж'),
        ],
        widget=forms.RadioSelect()
    )
    delivery_method = forms.ChoiceField(
        choices=[
            ('standard', 'Стандартная доставка'),
            ('express', 'Экспресс доставка'),
            ('pickup', 'Самовывоз'),
        ],
        widget=forms.RadioSelect()
    )
    discount_code = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Код скидки'})
    )

class ContactForm(forms.Form):
    name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'placeholder': 'Ваше имя'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'placeholder': 'Ваш email'}))
    subject = forms.CharField(max_length=200, widget=forms.TextInput(attrs={'placeholder': 'Тема сообщения'}))
    message = forms.CharField(widget=forms.Textarea(attrs={'rows': 5, 'placeholder': 'Ваше сообщение'}))

class CartUpdateForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, max_value=99)
