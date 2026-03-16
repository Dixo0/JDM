from django.db import models
from django.contrib.auth.models import User

class LegendCar(models.Model):
    brand = models.CharField("Марка", max_length=50, default="Toyota")
    model_name = models.CharField("Модель", max_length=100)
    year = models.IntegerField("Год выпуска")
    engine = models.CharField("Двигатель", max_length=50)
    price = models.DecimalField("Цена ($)", max_digits=12, decimal_places=2, default=0)
    drive_type = models.CharField("Привод", max_length=10, choices=[
        ('RWD', 'Задний'), ('FWD', 'Передний'), ('AWD', 'Полный')
    ], default='RWD')
    transmission = models.CharField("Коробка", max_length=20, choices=[
        ('Manual', 'МКПП'), ('Automatic', 'АКПП')
    ], default='Manual')
    model_3d = models.FileField("3D Модель (.glb/.gltf)", upload_to='cars_3d/', blank=True, null=True)
    image_preview = models.ImageField("Превью (перед)", upload_to='cars_images/', blank=True, null=True)
    image_preview_2 = models.ImageField("Превью (зад/салон)", upload_to='cars_images/', blank=True, null=True)
    description = models.TextField("Описание и история")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Легендарная машина"
        verbose_name_plural = "Легендарные машины"

    def __str__(self):
        return f"{self.brand} {self.model_name} ({self.year})"

class Order(models.Model):
    # Готовые варианты статусов для админки
    STATUS_CHOICES = [
        ('searching', '🔍 В поиске (Подбор)'),
        ('bidding', '🔨 Участие в торгах'),
        ('won', '🏆 Выигран (Ожидание инвойса)'),
        ('shipping', '🚢 В порту / На корабле'),
        ('customs', '🛂 Таможенная очистка'),
        ('delivered', '✅ Доставлен пилоту'),
        ('cancelled', '❌ Отменен'),
    ]

    # Варианты оплаты
    PAYMENT_CHOICES = [
        ('waiting', 'Ожидание депозита'),
        ('deposit_paid', 'Депозит внесен'),
        ('invoice_sent', 'Инвойс выставлен'),
        ('fully_paid', 'Полностью оплачен'),
    ]

    car = models.ForeignKey(LegendCar, on_delete=models.CASCADE, verbose_name="Машина")
    # Привязка к реальному пользователю
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders', verbose_name="Пилот")
    
    status = models.CharField("Статус заказа", max_length=20, choices=STATUS_CHOICES, default='searching')
    payment_status = models.CharField("Статус оплаты", max_length=20, choices=PAYMENT_CHOICES, default='waiting')
    
    final_price = models.DecimalField("Итоговая цена торгов ($)", max_digits=12, decimal_places=2, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # Финансовый блок
    deposit_amount = models.DecimalField("Депозит ($)", max_digits=10, decimal_places=2, default=500)
    auction_price = models.DecimalField("Цена на аукционе (¥/$/₽)", max_digits=12, decimal_places=2, blank=True, null=True)
    fees_and_shipping = models.DecimalField("Сборы и доставка", max_digits=10, decimal_places=2, blank=True, null=True)
    
    # Ссылки на документы
    invoice_file = models.FileField("Инвойс (PDF)", upload_to='invoices/', blank=True, null=True)
    customs_doc = models.FileField("Таможенные доки", upload_to='docs/', blank=True, null=True)

    def total_to_pay(self):
        # Простая функция для расчета остатка
        total = (self.auction_price or 0) + (self.fees_and_shipping or 0) - self.deposit_amount
        return total if total > 0 else 0

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"

    def __str__(self):
        return f"Заказ #{self.id} | {self.user.username} | {self.car.model_name}"