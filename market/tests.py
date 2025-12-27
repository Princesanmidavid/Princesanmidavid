from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Farmer, Customer, Listing, Order

class MarketTestCase(TestCase):
    def setUp(self):
        self.client = Client()

        # Create dummy image
        self.dummy_image = SimpleUploadedFile(name='test_image.jpg', content=b'\x00\x01\x02\x03', content_type='image/jpeg')

        # Create Farmer
        self.farmer_user = User.objects.create_user(username='farmer', password='password', email='farmer@example.com')
        self.farmer = Farmer.objects.create(
            user=self.farmer_user,
            business_name='Test Farm',
            business_address='123 Farm Lane',
            business_location='Farmville',
            business_phone='1234567890',
            business_email='farm@business.com',
            bank_name='Test Bank',
            account_number='123456789',
            is_approved=True, # Auto-approve for base tests
            id_card=self.dummy_image,
            registration_certificate=self.dummy_image,
            farm_picture=self.dummy_image
        )

        # Create Customer
        self.customer_user = User.objects.create_user(username='customer', password='password', email='customer@example.com')
        self.customer = Customer.objects.create(
            user=self.customer_user,
            phone='0987654321',
            address='456 City St'
        )

        # Create Listing
        self.listing = Listing.objects.create(
            farmer=self.farmer,
            fish_type='catfish',
            state='fresh',
            price=10.00,
            description='Fresh Catfish',
            image=self.dummy_image
        )

    def test_special_code_generation(self):
        self.assertTrue(self.farmer.special_code)
        self.assertNotEqual(self.farmer.special_code, '')

    def test_farmer_dashboard_access(self):
        self.client.login(username='farmer', password='password')
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Farm')
        self.assertContains(response, self.farmer.special_code)

    def test_add_listing(self):
        self.client.login(username='farmer', password='password')
        response = self.client.post('/add-listing/', {
            'fish_type': 'tilapia',
            'state': 'dry',
            'price': 15.00,
            'description': 'Dry Tilapia'
        })
        self.assertEqual(response.status_code, 302) # Redirects to dashboard
        self.assertEqual(Listing.objects.count(), 2)

    def test_customer_order(self):
        self.client.login(username='customer', password='password')
        response = self.client.post(f'/listing/{self.listing.pk}/order/', {
            'quantity': 5
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Order Placed Successfully')
        self.assertContains(response, self.farmer.special_code)
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertEqual(order.quantity, 5)
        self.assertEqual(order.customer, self.customer)

    def test_privacy_listing_detail(self):
        # Listing detail should not show farmer phone or email
        self.client.login(username='customer', password='password')
        response = self.client.get(f'/listing/{self.listing.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, self.farmer.business_phone)
        self.assertNotContains(response, self.farmer.business_email)
        # But should contain business name and location
        self.assertContains(response, self.farmer.business_name)
        self.assertContains(response, self.farmer.business_location)

    def test_privacy_farmer_dashboard(self):
        # Create an order first
        Order.objects.create(customer=self.customer, listing=self.listing, quantity=2)

        self.client.login(username='farmer', password='password')
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 200)
        # Should show order
        self.assertContains(response, '#1')
        # Should NOT show customer phone or email
        self.assertNotContains(response, self.customer.phone)
        self.assertNotContains(response, self.customer_user.email)

    def test_unapproved_farmer_login(self):
        # Create unapproved farmer
        user = User.objects.create_user(username='new_farmer', password='password')
        Farmer.objects.create(
            user=user,
            business_name='New Farm',
            business_email='new@farm.com',
            id_card=self.dummy_image,
            registration_certificate=self.dummy_image,
            farm_picture=self.dummy_image,
            bank_name='Bank',
            account_number='000',
            is_approved=False
        )

        self.client.login(username='new_farmer', password='password')
        response = self.client.post('/login/', {'username': 'new_farmer', 'password': 'password'})
        self.assertContains(response, 'Your account is pending approval')

        # Verify dashboard access denied (redirect to index)
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 302)
