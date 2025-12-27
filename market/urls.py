from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/farmer/', views.register_farmer, name='register_farmer'),
    path('register/customer/', views.register_customer, name='register_customer'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.farmer_dashboard, name='farmer_dashboard'),
    path('add-listing/', views.add_listing, name='add_listing'),
    path('listing/<int:pk>/', views.listing_detail, name='listing_detail'),
    path('listing/<int:pk>/order/', views.place_order, name='place_order'),
]
