from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .forms import FarmerSignUpForm, CustomerSignUpForm, ListingForm, OrderForm
from .models import Farmer, Customer, Listing, Order

def index(request):
    listings = Listing.objects.all().order_by('-created_at')
    return render(request, 'market/index.html', {'listings': listings})

def register_farmer(request):
    if request.method == 'POST':
        form = FarmerSignUpForm(request.POST, request.FILES)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = User.objects.create_user(username=username, password=password, email=form.cleaned_data['business_email'])
            farmer = form.save(commit=False)
            farmer.user = user
            farmer.save()
            # Do not login immediately. Redirect to pending approval page.
            return render(request, 'market/pending_approval.html')
    else:
        form = FarmerSignUpForm()
    return render(request, 'market/register_farmer.html', {'form': form})

def register_customer(request):
    if request.method == 'POST':
        form = CustomerSignUpForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            email = form.cleaned_data['email']
            user = User.objects.create_user(username=username, password=password, email=email)
            customer = form.save(commit=False)
            customer.user = user
            customer.save()
            login(request, user)
            return redirect('index')
    else:
        form = CustomerSignUpForm()
    return render(request, 'market/register_customer.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                if hasattr(user, 'farmer_profile'):
                    if not user.farmer_profile.is_approved:
                        return render(request, 'market/login.html', {'form': form, 'error': 'Your account is pending approval.'})
                    login(request, user)
                    return redirect('farmer_dashboard')
                else:
                    login(request, user)
                    return redirect('index')
    else:
        form = AuthenticationForm()
    return render(request, 'market/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('index')

@login_required
def farmer_dashboard(request):
    if not hasattr(request.user, 'farmer_profile'):
        return redirect('index')

    farmer = request.user.farmer_profile
    if not farmer.is_approved:
        return redirect('index') # Should have been caught at login, but just in case

    listings = Listing.objects.filter(farmer=farmer)
    # Get orders for this farmer's listings
    # We need to be careful not to show customer contact info here
    orders = Order.objects.filter(listing__farmer=farmer).order_by('-created_at')

    return render(request, 'market/farmer_dashboard.html', {
        'farmer': farmer,
        'listings': listings,
        'orders': orders
    })

@login_required
def add_listing(request):
    if not hasattr(request.user, 'farmer_profile'):
        return redirect('index')

    if request.method == 'POST':
        form = ListingForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.farmer = request.user.farmer_profile
            listing.save()
            return redirect('farmer_dashboard')
    else:
        form = ListingForm()
    return render(request, 'market/add_listing.html', {'form': form})

@login_required
def listing_detail(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    return render(request, 'market/listing_detail.html', {'listing': listing})

@login_required
def place_order(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    if not hasattr(request.user, 'customer_profile'):
         # Only customers can order? Or maybe farmers can too?
         # Requirement: "customers can come and order for fish"
         # I'll restrict to customers for now.
         return redirect('index') # Or show error

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.customer = request.user.customer_profile
            order.listing = listing
            order.save()

            # "all order should be routed to the Fishy email."
            # Also "Farmers should have a Special code ... used for payment"
            # I will redirect to a success page showing the special code.

            return render(request, 'market/order_success.html', {
                'order': order,
                'farmer_code': listing.farmer.special_code
            })
    else:
        form = OrderForm()

    return render(request, 'market/place_order.html', {'listing': listing, 'form': form})
