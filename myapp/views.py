# myapp/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from .forms import ContactForm
from .models import Product, Category, Testimonial


def index(request):
    return render(request, 'index.html')

def about(request):
    return render(request, 'about.html')

def chocolate(request):
    products = Product.objects.filter(available=True)
    categories = Category.objects.all()
    return render(request, 'chocolate.html', {
        'products': products,
        'categories': categories
    })

def testimonial(request):
    testimonials = Testimonial.objects.filter(visible=True)
    return render(request, 'testimonial.html', {
        'testimonials': testimonials
    })



def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Your message has been sent successfully!")
            return redirect('contact')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ContactForm()

    return render(request, 'contact.html', {'form': form})

# --- AUTH VIEWS (renamed to avoid collisions) ---
def register_view(request):
    if request.method == 'POST':
        fname = request.POST.get('fname', '').strip()
        lname = request.POST.get('lname', '').strip()
        email = request.POST.get('email', '').strip()
        uname = request.POST.get('uname', '').strip()
        pass1 = request.POST.get('pass1')
        pass2 = request.POST.get('pass2')

        if not uname or not email or not pass1 or not pass2:
            messages.error(request, "All fields with * are required.")
            return render(request, 'register.html')

        if pass1 != pass2:
            messages.error(request, "Passwords do not match.")
            return render(request, 'register.html')

        if User.objects.filter(username=uname).exists():
            messages.error(request, "Username already exists. Try a different one.")
            return render(request, 'register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return render(request, 'register.html')

        User.objects.create_user(
            username=uname,
            email=email,
            password=pass1,
            first_name=fname,
            last_name=lname
        )
        messages.success(request, "Account created successfully. Please log in.")
        return redirect('login')

    return render(request, 'register.html')


def login_view(request):
    if request.method == 'POST':
        uname = request.POST.get('uname')
        passwd = request.POST.get('pass1')
        user = authenticate(request, username=uname, password=passwd)
        if user is not None:
            auth_login(request, user)   # calls django.contrib.auth.login
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            return redirect('index')
        else:
            messages.error(request, "Invalid username or password.")
            return render(request, 'login.html')
    return render(request, 'login.html')


def logout_view(request):
    auth_logout(request)            # correctly call django's logout
    messages.success(request, "You have been logged out.")
    return redirect('index')

def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)] += 1
    else:
        cart[str(product_id)] = 1

    request.session['cart'] = cart
    return redirect('cart')

from .models import Product

# ---------------- CART HELPERS ----------------
def _get_cart(request):
    return request.session.get('cart', {})

def _save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True


# ---------------- ADD TO CART ----------------
def add_to_cart(request, product_id):
    cart = _get_cart(request)
    product_id = str(product_id)

    if product_id in cart:
        cart[product_id] += 1
    else:
        cart[product_id] = 1

    _save_cart(request, cart)
    return redirect('cart')


# ---------------- CART PAGE ----------------
def cart(request):
    cart = _get_cart(request)
    products = Product.objects.filter(id__in=cart.keys())

    cart_items = []
    grand_total = 0

    for product in products:
        qty = cart[str(product.id)]
        total_price = product.price * qty
        grand_total += total_price

        cart_items.append({
            'product': product,
            'qty': qty,
            'total': total_price
        })

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'grand_total': grand_total
    })


# ---------------- UPDATE QUANTITY ----------------
def update_cart(request, product_id):
    if request.method == 'POST':
        cart = _get_cart(request)
        qty = int(request.POST.get('quantity', 1))
        cart[str(product_id)] = qty
        _save_cart(request, cart)
    return redirect('cart')


# ---------------- REMOVE ITEM ----------------
def remove_from_cart(request, product_id):
    cart = _get_cart(request)
    cart.pop(str(product_id), None)
    _save_cart(request, cart)
    return redirect('cart')
