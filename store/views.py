from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from .models import Product, Order, OrderItem, Category


def get_cart_items(cart):
    product_ids = cart.keys()
    products = Product.objects.filter(id__in=product_ids)
    product_dict = {str(p.id): p for p in products}

    cart_items = []
    total = 0

    for key, value in cart.items():
        product = product_dict.get(key)
        if not product:
            continue

        item_total = product.price * value
        total += item_total

        cart_items.append({
            'product': product,
            'quantity': value,
            'total': item_total
        })

    return cart_items, total, product_dict
# =========================
# SHOP PAGE
# =========================
def shop(request):
    query = request.GET.get('q')
    category_id = request.GET.get('category')

    products = Product.objects.all()

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        )

    if category_id:
        products = products.filter(category_id=category_id)

    categories = Category.objects.all()

    return render(request, 'shop.html', {
        'products': products,
        'categories': categories
    })


# =========================
# PRODUCT DETAIL
# =========================
def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    return render(request, 'product.html', {'product': product})


# =========================
# ADD TO CART
# =========================
def add_to_cart(request, id):
    # ❗ disable buy now if user adds normally
    if request.session.get('buy_now_active'):
        request.session.pop('buy_now_cart', None)
        request.session.pop('backup_cart', None)
        request.session['buy_now_active'] = False

    cart = request.session.get('cart', {})

    qty = int(request.POST.get('quantity', 1))

    cart[str(id)] = cart.get(str(id), 0) + qty
    request.session['cart'] = cart

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'ok',
            'cart_count': sum(cart.values())
        })

    return redirect('cart')

# =========================
# CART PAGE (FIXED)
# =========================
def cart(request):

    # 🔥 CRITICAL: disable buy now mode when user enters cart
    if request.session.get('buy_now_active'):
        request.session.pop('buy_now_cart', None)
        request.session.pop('backup_cart', None)
        request.session['buy_now_active'] = False

    cart = request.session.get('cart', {})

    cart_items = []
    total = 0

    for key, value in cart.items():
        try:
            product = Product.objects.get(id=key)
        except Product.DoesNotExist:
            continue

        total_price = product.price * value

        cart_items.append({
            'product': product,
            'quantity': value,
            'total': total_price
        })

        total += total_price

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total
    })

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total
    })


# =========================
# CHECKOUT (FIXED + SAFE)
# =========================
def checkout(request):
    print("BUY NOW ACTIVE:", request.session.get('buy_now_active'))
    print("CART:", request.session.get('cart'))
    print("BUY NOW CART:", request.session.get('buy_now_cart'))

    # ✅ STEP 1: decide which cart to use (DO NOT MODIFY SESSION HERE)
    if request.session.get('buy_now_active'):
        cart = request.session.get('buy_now_cart', {})
    else:
        cart = request.session.get('cart', {})

    cart_items = []
    total = 0
    delivery_fee = 50

    # ✅ STEP 2: fetch products safely
    product_ids = cart.keys()
    products = Product.objects.filter(id__in=product_ids)
    product_dict = {str(p.id): p for p in products}

    for key, value in cart.items():
        product = product_dict.get(key)

        if not product:
            continue

        item_total = product.price * value
        total += item_total

        cart_items.append({
            'product': product,
            'quantity': value,
            'total': item_total
        })

    grand_total = total + delivery_fee

    # ✅ STEP 3: handle order
    if request.method == "POST":
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        order = Order.objects.create(
            customer_name=name,
            phone=phone,
            address=address,
            total_price=grand_total
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                quantity=item['quantity']
            )

        # ✅ STEP 4: cleanup AFTER order (this is where you do session changes)

        if request.session.get('buy_now_active'):
            # restore original cart
            request.session['cart'] = request.session.get('backup_cart', {})

            request.session.pop('buy_now_cart', None)
            request.session.pop('backup_cart', None)
            request.session['buy_now_active'] = False
        else:
            request.session['cart'] = {}

        request.session['last_order_id'] = order.id

        return redirect('success')

    # ✅ STEP 5: render page
    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'total': total,
        'delivery_fee': delivery_fee,
        'grand_total': grand_total,
        'hide_cart_count': True
    })


# =========================
# CART ACTIONS
# =========================


def increase_qty(request, id):
    cart = request.session.get('cart', {})

    cart[str(id)] = cart.get(str(id), 0) + 1
    request.session['cart'] = cart

    product = Product.objects.get(id=id)

    quantity = cart[str(id)]
    item_total = product.price * quantity

    cart_total = 0
    for key, value in cart.items():
        try:
            p = Product.objects.get(id=key)
            cart_total += p.price * value
        except:
            pass

    return JsonResponse({
        'quantity': quantity,
        'item_total': item_total,
        'cart_total': cart_total,
        'cart_count': sum(cart.values())
    })


def decrease_qty(request, id):
    cart = request.session.get('cart', {})

    if str(id) in cart:
        cart[str(id)] -= 1

        if cart[str(id)] <= 0:
            del cart[str(id)]

    request.session['cart'] = cart

    product = Product.objects.get(id=id)

    quantity = cart.get(str(id), 0)
    item_total = product.price * quantity if quantity else 0

    cart_total = 0
    for key, value in cart.items():
        try:
            p = Product.objects.get(id=key)
            cart_total += p.price * value
        except:
            pass

    return JsonResponse({
        'quantity': quantity,
        'item_total': item_total,
        'cart_total': cart_total,
        'cart_count': sum(cart.values())
    })


def remove_from_cart(request, id):
    cart = request.session.get('cart', {})

    if str(id) in cart:
        del cart[str(id)]

    request.session['cart'] = cart

    # 🔥 recalculate cart total
    cart_total = 0
    for key, value in cart.items():
        try:
            p = Product.objects.get(id=key)
            cart_total += p.price * value
        except:
            pass

    return JsonResponse({
        'status': 'ok',
        'cart_total': cart_total,
        'cart_count': sum(cart.values())
    })

# =========================
# SUCCESS PAGE
# =========================
def success(request):
    order_id = request.session.get('last_order_id')

    if not order_id:
        return redirect('/')

    order = get_object_or_404(Order, id=order_id)

    return render(request, 'success.html', {
        'order': order
    })


# =========================
# BUY NOW (FIXED)
# =========================
def buy_now(request, id):
    # backup current cart
    request.session['backup_cart'] = request.session.get('cart', {}).copy()

    # set buy now cart (ONLY 1 product)
    request.session['buy_now_cart'] = {str(id): 1}

    # activate flag
    request.session['buy_now_active'] = True

    return redirect('checkout')


# =========================
# SEARCH API
# =========================
def search_api(request):
    query = request.GET.get('q', '')

    products = Product.objects.filter(name__icontains=query)[:5]

    data = []

    for p in products:
        data.append({
            'id': p.id,
            'name': p.name,
            'price': p.price,
            'image': p.image.url if p.image else ''
        })

    return JsonResponse(data, safe=False)