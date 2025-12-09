from django.db import models
from django.contrib.auth.models import User
import uuid

class Farmer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='farmer_profile')
    business_name = models.CharField(max_length=255)
    business_address = models.TextField()
    business_location = models.CharField(max_length=255)
    business_phone = models.CharField(max_length=20)
    business_email = models.EmailField()

    # KYC Images
    id_card = models.ImageField(upload_to='kyc/id_cards/')
    registration_certificate = models.ImageField(upload_to='kyc/certificates/')
    farm_picture = models.ImageField(upload_to='kyc/farm_pictures/')

    # Bank Details
    bank_name = models.CharField(max_length=100, default="")
    account_number = models.CharField(max_length=20, default="")

    # Approval Status
    is_approved = models.BooleanField(default=False)

    special_code = models.CharField(max_length=50, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.special_code:
            self.special_code = str(uuid.uuid4()).replace('-', '')[:10].upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.business_name

class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    phone = models.CharField(max_length=20)
    address = models.TextField()

    def __str__(self):
        return self.user.username

class Listing(models.Model):
    FISH_TYPE_CHOICES = [
        ('catfish', 'Catfish'),
        ('tilapia', 'Tilapia'),
    ]

    STATE_CHOICES = [
        ('fresh', 'Fresh'),
        ('dry', 'Dry'),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='listings')
    fish_type = models.CharField(max_length=20, choices=FISH_TYPE_CHOICES)
    state = models.CharField(max_length=20, choices=STATE_CHOICES)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='listings/', blank=True, null=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_state_display()} {self.get_fish_type_display()} - {self.farmer.business_name}"

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processed', 'Processed'),
        ('completed', 'Completed'),
    ]

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='orders')
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='orders')
    quantity = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} by {self.customer.user.username}"
