from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('signup', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='inventory/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('add', views.add_item, name='add_item'),
    path('remove/<int:item_id>/', views.remove_item, name='remove_item'),
    path('delete/<int:item_id>/', views.delete_item, name='delete_item'),
    path('update/<int:item_id>/', views.update_quantity, name='update_quantity'),
    path('profile/', views.profile, name='profile'),
]
