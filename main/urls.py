from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('garage/', views.garage, name='garage'),
    path('car/<int:pk>/', views.car_detail, name='car_detail'),
    path('history/', views.history, name='history'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('api/chat/', views.chat_api, name='chat_api'),

    # --- СИСТЕМА ОПЛАТЫ ---
    # 1. Ввод карты (Loading)
    path('payment/init/<int:order_id>/', views.payment_init, name='payment_init'),
    
    # 2. Анимация (Processing) - ТЕПЕРЬ ИМЯ СОВПАДАЕТ С ШАБЛОНОМ
    path('payment/processing/<int:order_id>/', views.payment_page, name='payment_processing'),
    
    # 3. Финал (Success/Processed)
    path('payment/success/<int:order_id>/', views.payment_success, name='payment_success'),

    # API методы (если нужны)
    path('payment/confirm/<int:order_id>/', views.confirm_payment, name='confirm_payment'),
]