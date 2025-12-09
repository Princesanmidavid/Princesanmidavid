from django.contrib import admin
from .models import Farmer, Customer, Listing, Order

@admin.action(description='Approve selected farmers')
def approve_farmers(modeladmin, request, queryset):
    queryset.update(is_approved=True)

class FarmerAdmin(admin.ModelAdmin):
    list_display = ('business_name', 'business_email', 'is_approved', 'special_code')
    list_filter = ('is_approved',)
    actions = [approve_farmers]

admin.site.register(Farmer, FarmerAdmin)
admin.site.register(Customer)
admin.site.register(Listing)
admin.site.register(Order)
