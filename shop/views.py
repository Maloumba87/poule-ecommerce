from .models import Product, ProductOption, Order, OrderItem
from .forms import CheckoutForm
from django.shortcuts import render
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.shortcuts import redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import stripe

def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.error(request, "Votre panier est vide.")
        return redirect('order_confirmation', order_id=order.id)

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Créer la commande
            order = Order.objects.create(
                name=form.cleaned_data['name'],
                email=form.cleaned_data['email'],
                phone=form.cleaned_data['phone'],
                address=form.cleaned_data['address'],
                session_key=request.session.session_key,
                total=0  # on le calcule après
            )

            total = 0
            for item_data in cart.values():
                product = Product.objects.get(id=item_data['product_id'])
                option = None
                price = product.base_price

                if item_data['option_id']:
                    option = ProductOption.objects.get(id=item_data['option_id'])
                    price = option.final_price

                quantity = item_data['quantity']
                subtotal = price * quantity
                total += subtotal

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    selected_option=option,
                    quantity=quantity,
                    price_at_purchase=price
                )

            order.total = total
            # NE PAS marquer comme payée
            order.status = "pending"
            order.save()
            # Envoi de l'email de confirmation
            try:
                send_mail(
                    subject='_confirmation de commande - Poulets Fermiers_',
                    message=f'Bonjour {order.name},\n\nVotre commande n°{order.id} a bien été enregistrée.\nTotal : {order.total} €\n\nMerci pour votre confiance !',
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[order.email],
                    fail_silently=False,
            )
            except Exception as e:
                # En production, log l’erreur ; ici, on continue
                print(f"Erreur email : {e}")

            # Vider le panier
            del request.session['cart']
            request.session.modified = True

            messages.success(request, "Commande enregistrée avec succès !")
            return redirect('create_checkout_session', order_id=order.id)  # ou page de confirmation

    else:
        form = CheckoutForm()

    return render(request, 'shop/checkout.html', {'form': form})    

def home(request):
    products = Product.objects.all()
    return render(request, 'shop/home.html', {'products': products})
    
def add_to_cart(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Méthode non autorisée'}, status=405)

    product_id = request.POST.get('product_id')
    option_id = request.POST.get('option_id')  # facultatif
    quantity = int(request.POST.get('quantity', 1))

    product = get_object_or_404(Product, id=product_id)
    
    # Validation optionnelle de l'option
    if option_id:
        option = get_object_or_404(ProductOption, id=option_id, product=product)
    else:
        option = None

    # Récupérer ou initialiser le panier dans la session
    cart = request.session.get('cart', {})

    # Clé unique pour l’article (product_id + option_id)
    item_key = f"{product_id}_{option_id or 'none'}"

    if item_key in cart:
        cart[item_key]['quantity'] += quantity
    else:
        cart[item_key] = {
            'product_id': product_id,
            'option_id': option_id,
            'quantity': quantity,
        }

    # Sauvegarder dans la session
    request.session['cart'] = cart
    request.session.modified = True

    return JsonResponse({'message': 'Ajouté au panier', 'cart_count': sum(item['quantity'] for item in cart.values())})

def view_cart(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0

    for item_key, item_data in cart.items():
        product = Product.objects.get(id=item_data['product_id'])
        option = None
        price = product.base_price

        if item_data['option_id']:
            option = ProductOption.objects.get(id=item_data['option_id'])
            price = option.final_price

        subtotal = price * item_data['quantity']
        total += subtotal

        items.append({
            'product': product,
            'option': option,
            'quantity': item_data['quantity'],
            'price': price,
            'subtotal': subtotal,
        })

    return render(request, 'shop/cart.html', {'items': items, 'total': total})

def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'shop/order_confirmation.html', {'order': order})

stripe.api_key = settings.STRIPE_SECRET_KEY

def create_checkout_session(request, order_id):
    order = get_object_or_404(Order, id=order_id, status='pending')
    YOUR_DOMAIN = "http://127.0.0.1:8000"

    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{
            'price_data': {
                'currency': 'eur',
                'product_data': {'name': f'Commande #{order.id}'},
                'unit_amount': int(order.total * 100),  # en centimes
            },
            'quantity': 1,
        }],
        mode='payment',
        success_url=YOUR_DOMAIN + '/payment-success/' + str(order_id) + '/',
        cancel_url=YOUR_DOMAIN + '/cart/',
    )
    return redirect(session.url, code=303)

def payment_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if order.status == 'pending':
        # ⚠️ En vrai : on ne fait ça que via webhook !
        # Mais en test local, on simule :
        order.status = 'paid'
        order.save()
        del request.session['cart']
    return render(request, 'shop/order_confirmation.html', {'order': order})    