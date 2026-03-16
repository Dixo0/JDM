from django.contrib import admin
from django.utils.safestring import mark_safe
from .models import LegendCar, Order

@admin.register(LegendCar)
class LegendCarAdmin(admin.ModelAdmin):
    list_display = ('brand', 'model_name', 'year', 'price', 'show_preview_1', 'show_preview_2')
    readonly_fields = ('show_preview_1', 'show_preview_2')
    # Добавил фильтры для машин, чтобы удобнее было искать в гараже админки
    list_filter = ('brand', 'drive_type', 'transmission')

    def show_preview_1(self, obj):
        if obj.image_preview:
            return mark_safe(f'<img src="{obj.image_preview.url}" width="100" style="border-radius: 5px;">')
        return "Нет фото"
    
    def show_preview_2(self, obj):
        if obj.image_preview_2:
            return mark_safe(f'<img src="{obj.image_preview_2.url}" width="100" style="border-radius: 5px;">')
        return "Нет фото"

    show_preview_1.short_description = "Вид спереди"
    show_preview_2.short_description = "Вид сзади"

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    # Что видим в общем списке
    list_display = ('id', 'user', 'car', 'status', 'payment_status', 'created_at')
    
    # Позволяет менять статусы прямо из списка, не заходя внутрь заказа
    list_editable = ('status', 'payment_status')
    
    list_filter = ('status', 'payment_status', 'created_at')
    search_fields = ('user__username', 'car__model_name', 'car__brand')
    raw_id_fields = ('car',)

    # Группировка полей внутри карточки заказа для удобства
    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'car', 'status')
        }),
        ('Финансовый мониторинг', {
            'fields': ('payment_status', 'deposit_amount', 'auction_price', 'fees_and_shipping', 'final_price')
        }),
        ('Документация', {
            'fields': ('invoice_file', 'customs_doc')
        }),
    )

    # Добавим расчет остатка прямо в админку (только для чтения)
    readonly_fields = ('display_total_due',)

    def display_total_due(self, obj):
        return f"${obj.total_to_pay()}"
    display_total_due.short_description = "Остаток к оплате"