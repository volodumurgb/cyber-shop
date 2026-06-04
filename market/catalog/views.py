from django.template.loader import render_to_string
from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Category
from django.core.mail import send_mail
from django.conf import settings
import stripe
from django.conf import settings
from django.urls import reverse

stripe.api_key = settings.STRIPE_SECRET_KEY

def cart_add(request, product_id):
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        cart[product_id_str] += 1
    else:
        cart[product_id_str] = 1
        
    request.session['cart'] = cart
    return redirect(request.META.get('HTTP_REFERER', 'catalog')) # Повертаємо користувача на попередню сторінку або на каталог, якщо реферер відсутній

def cart_detail(request):
    cart = request.session.get('cart', {})
    
    product_ids = cart.keys()
    products = Product.objects.filter(id__in=product_ids)
    
    cart_items = []
    total_price = 0
    
    for product in products:
        quantity = cart[str(product.id)]
        price = product.price * quantity
        total_price += price
        
        cart_items.append({
            'product': product,
            'quantity': quantity,
            'total_price': price
        })
        
    return render(request, 'catalog/cart.html', {
        'cart_items': cart_items, 
        'total_price': total_price,
        'title': 'Ваш кошик'
    })


# ВІДПРАВКА ЛИСТА ПІСЛЯ ЧЕКАУТУ ЧЕРЕЗ КОНСОЛЬ (для тестування)
#def checkout(request):
#    cart = request.session.get('cart', {})
#    if not cart:
#        return redirect('catalog')
#
#    if request.method == 'POST':
#        name = request.POST.get('name')
#        email = request.POST.get('email')
#        phone = request.POST.get('phone')
#        
#        subject = f"Замовлення підтверджено, {name}!"
#        
#        message = (
#            f"Привіт, {name}!\n\n"
#            f"Твоє замовлення успішно прийнято в обробку.\n"
#            f"Ми зв'яжемося з тобою за номером: {phone}\n\n"
#            f"Дякуємо, що обираєш наш магазин!"
#        )
#        
#        send_mail(
#            subject,
#            message,
#            settings.DEFAULT_FROM_EMAIL, 
#            [email],                     
#            fail_silently=False,         
#        )
#        request.session['cart'] = {}
#        
#        return render(request, 'catalog/success.html', {'name': name})
#
#    return render(request, 'catalog/checkout.html')

def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('catalog')

    if request.method == 'POST':
        request.session['checkout_data'] = {
            'name': request.POST.get('name'),
            'email': request.POST.get('email'),
            'phone': request.POST.get('phone')
        }

        product_ids = cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        line_items = []
        for product in products:
            quantity = cart[str(product.id)]
            line_items.append({
                'price_data': {
                    'currency': 'uah',
                    'product_data': {'name': product.title},
                    'unit_amount': int(product.price * 100), 
                },
                'quantity': quantity,
            })
            
        domain = request.build_absolute_uri('/')[:-1]
        
        try:
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=line_items,
                mode='payment',
                customer_email=request.POST.get('email'),
                success_url=domain + reverse('checkout_success'),
                cancel_url=domain + reverse('cart_detail'),
            )
            return redirect(checkout_session.url, code=303)
            
        except Exception as e:
            return render(request, 'catalog/checkout.html', {'error': str(e)})

    return render(request, 'catalog/checkout.html')


def checkout_success(request):
    cart = request.session.get('cart', {})
    checkout_data = request.session.get('checkout_data', {})

    if cart and checkout_data:
        name = checkout_data.get('name')
        email = checkout_data.get('email')
        phone = checkout_data.get('phone')

        product_ids = cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        
        cart_items = []
        total_price = 0
        for product in products:
            quantity = cart[str(product.id)]
            price = product.price * quantity
            total_price += price
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'total_price': price
            })

        subject = f"Чек замовлення, {name}!"
        plain_message = f"Привіт, {name}! Твоє замовлення на суму {total_price} грн успішно оплачено."
        
        domain = request.build_absolute_uri('/')[:-1]
        html_message = render_to_string('catalog/email_order.html', {
            'name': name,
            'phone': phone,
            'cart_items': cart_items,
            'total_price': total_price,
            'domain': domain
        })
        
        send_mail(
            subject, plain_message, settings.DEFAULT_FROM_EMAIL, [email],
            fail_silently=True, html_message=html_message #відправка не працює, але помилка не показується користувачу
        )

        request.session['cart'] = {}
        request.session.pop('checkout_data', None) 
        
        return render(request, 'catalog/success.html', {'name': name})

    return redirect('catalog')
def catalog(request, category_slug=None):
    category = None
    products = Product.objects.all() 
    categories = Category.objects.all() 

    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    data = {
        'title': category.name if category else 'Усі товари',
        'category': category,
        'categories': categories,
        'products': products,
    }
    
    return render(request, 'catalog/catalog.html', data)

