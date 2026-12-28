
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
import json
from decimal import Decimal
from .models import Order, OrderItem


def home(request):
    return render(request, 'home.html')


@login_required(login_url='login')
def profile(request):
    return render(request, 'profile.html')


@login_required(login_url='login')
def cart(request):
    return render(request, 'cart.html')


@login_required(login_url='login')
def checkout(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        phone_number = request.POST.get('phone_number')
        address = request.POST.get('address')

        cart_data = json.loads(
            request.POST.get('cart_data', '[]')
        )

        total = Decimal('0')

        for item in cart_data:
            total += Decimal(str(item['price'])) * int(item['quantity'])

        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            phone_number=phone_number,
            address=address,
            total_amount=total
        )

        for item in cart_data:
            OrderItem.objects.create(
                order=order,
                product_name=item['name'],
                price=Decimal(str(item['price'])),
                quantity=int(item['quantity'])
            )

        messages.success(
            request,
            'Your order has been saved successfully!'
        )

        return redirect('success')

    return render(request, 'checkout.html')


def order_success(request):
    return render(request, 'success.html')


@login_required(login_url='login')
def my_orders(request):
    orders = Order.objects.filter(
        user=request.user
    ).order_by('-order_date')

    return render(request, 'my_orders.html', {
        'orders': orders
    })


def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            auth_login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password!')

    return render(request, 'login.html')


def register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        username = request.POST.get('username')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return redirect('register')

        User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=name
        )

        messages.success(request, 'Registration successful!')
        return redirect('login')

    return render(request, 'register.html')


def user_logout(request):
    logout(request)
    return redirect('login')
