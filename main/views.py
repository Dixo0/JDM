from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from .models import LegendCar, Order
from django.http import JsonResponse
from django.conf import settings
from datetime import datetime

# --- CORE PAGES ---

def home(request):
    """Main landing page"""
    return render(request, 'home.html')

def history(request):
    """Brand and model history page"""
    return render(request, 'history.html')

def garage(request):
    """Garage listing with filter logic"""
    cars = LegendCar.objects.all()

    # Get data from GET request
    brand = request.GET.get('brand')
    drive = request.GET.get('drive')
    transmission = request.GET.get('transmission')
    engine = request.GET.get('engine')
    p_min = request.GET.get('p_min')
    p_max = request.GET.get('p_max')

    # Apply filters
    if brand:
        cars = cars.filter(brand=brand)
    if drive:
        cars = cars.filter(drive_type=drive)
    if transmission:
        cars = cars.filter(transmission=transmission)
    if engine:
        cars = cars.filter(engine__icontains=engine)
    if p_min:
        cars = cars.filter(price__gte=p_min)
    if p_max:
        cars = cars.filter(price__lte=p_max)

    return render(request, 'garage.html', {'cars': cars})

def car_detail(request, pk):
    """Car detail page with 3D module"""
    car = get_object_or_404(LegendCar, pk=pk)
    return render(request, 'car_detail.html', {'car': car})


# --- PILOT AUTHENTICATION SYSTEM ---

def register_view(request):
    """Initialize New Pilot ID"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('profile')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

def login_view(request):
    """System Access / Login"""
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('profile')
    else:
        form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})

def logout_view(request):
    """Terminate Session / Logout"""
    logout(request)
    return redirect('home')

@login_required
def profile_view(request):
    """Личный кабинет пилота с его заказами"""
    # Фильтруем по полю 'user' (связь с моделью User)
    my_orders = Order.objects.filter(user=request.user)
    
    return render(request, 'registration/profile.html', {
        'user': request.user, 
        'orders': my_orders
    })


# --- FAKE PAYMENT SYSTEM ---
@login_required
def payment_init(request, order_id):
    """Шаг 1: Инициализация. Рендерим payment_loading.html (где ввод карты)"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'payment_loading.html', {'order': order})

@login_required
def payment_page(request, order_id):
    """Шаг 2: Процессинг. Меняем статус и рендерим payment_processing.html (с анимацией)"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if request.method == 'POST':
        order.payment_status = 'paid'
        if order.status == 'searching':
            order.status = 'bidding'
        order.save()
        return render(request, 'payment_processing.html', {'order': order})
    return redirect('payment_init', order_id=order.id)

@login_required
def confirm_payment(request, order_id):
    """API-метод (если нужен для JS)"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order.payment_status = 'deposit_paid'
    order.status = 'bidding'
    order.save()
    return JsonResponse({"status": "success"})

@login_required
def payment_success(request, order_id):
    """Шаг 3: Финал. Показываем результат"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'payment_success.html', {'order': order})


# --- CRM CHAT API (MONGODB + TELEGRAM BRIDGE) ---

def chat_api(request):
    # Определяем текущего пилота
    if request.user.is_authenticated:
        current_pilot = request.user.username
    else:
        current_pilot = f"GUEST_{request.META.get('REMOTE_ADDR')[:10]}"

    messages_collection = settings.MONGO_DB['chat_messages']

    if request.method == "GET":
        query = {
            "$or": [
                {"user": current_pilot},
                {"target_user": current_pilot},
                {"target_user": "ALL"}
            ]
        }
        
        history = list(messages_collection.find(query).sort("sent_at", 1))
        
        for msg in history:
            msg['_id'] = str(msg['_id'])
            if 'sent_at' in msg and isinstance(msg['sent_at'], datetime):
                msg['sent_at'] = msg['sent_at'].strftime("%H:%M")

        return JsonResponse({"history": history})

    if request.method == "POST":
        message = request.POST.get("message")
        car_id = request.POST.get("car_id", 0)
        
        if message:
            messages_collection.insert_one({
                "user": current_pilot,
                "message": message,
                "car_id": car_id,
                "sent_at": datetime.now(),
                "is_admin": False,
                "notified": False
            })
            return JsonResponse({"status": "delivered"})
            
    return JsonResponse({"status": "error"}, status=400)