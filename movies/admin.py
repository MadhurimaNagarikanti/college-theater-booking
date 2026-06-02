from django.contrib import admin
from .models import Screening, Ticket


class TicketInline(admin.TabularInline):
    model = Ticket
    extra = 0
    readonly_fields = ('user', 'seat_number', 'booking_time', 'payment_id')


@admin.register(Screening)
class ScreeningAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'screening_datetime',
        'interested_count',
        'confirmed',
        'tickets_sold',
        'capacity',
    )

    list_filter = ('confirmed', 'screening_datetime')
    search_fields = ('title',)
    inlines = [TicketInline]

    actions = ['confirm_screening', 'cancel_screening']
    def interested_count(self, obj):
        return obj.interested_students.count()

    def tickets_sold(self, obj):
        return obj.ticket_holders.count()
    

    @admin.action(description="Confirm selected screenings")
    def confirm_screening(self, request, queryset):
        queryset.update(confirmed=True)

    @admin.action(description="Cancel selected screenings")
    def cancel_screening(self, request, queryset):
        queryset.update(confirmed=False)


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'screening',
        'seat_number',
        'booking_time',
        'payment_id',
    )
    list_filter = ('screening',)