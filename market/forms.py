from django import forms
from django.contrib.auth.models import User
from .models import Farmer, Customer, Listing, Order

class FarmerSignUpForm(forms.ModelForm):
    username = forms.CharField(max_length=100)
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = Farmer
        fields = [
            'business_name', 'business_address', 'business_location',
            'business_phone', 'business_email', 'bank_name',
            'account_number', 'id_card', 'registration_certificate',
            'farm_picture'
        ]

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError("password and confirm_password does not match")

class CustomerSignUpForm(forms.ModelForm):
    username = forms.CharField(max_length=100)
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    email = forms.EmailField()

    class Meta:
        model = Customer
        fields = ['phone', 'address']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError("password and confirm_password does not match")

class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ['fish_type', 'state', 'price', 'image', 'description']

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['quantity']
