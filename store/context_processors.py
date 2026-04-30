from .models import Category

def global_data(request):
    cart = request.session.get('cart', {})
    cart_count = sum(cart.values())

    return {
        'cart_count': cart_count,
        'categories': Category.objects.all()
    }

def cart_count(request):
    cart = request.session.get('cart', {})
    return {
        'cart_count': sum(cart.values())
    }



def categories(request):
    return {
        'categories': Category.objects.all()
    }



