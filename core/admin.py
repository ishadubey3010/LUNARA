from django.contrib import admin
from .models import PeriodEntry

@admin.register(PeriodEntry)
class PeriodEntryAdmin(admin.ModelAdmin):
    list_display = ('user', 'start_date', 'end_date', 'get_cycle_length', 'notes')
    list_filter = ('user', 'start_date', 'end_date')
    search_fields = ('user__username', 'notes')
    ordering = ('-start_date',)
