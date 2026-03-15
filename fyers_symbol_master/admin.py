"""
Django Admin configuration for FYERS Symbol Master
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import SymbolMaster, SymbolImportLog


@admin.register(SymbolMaster)
class SymbolMasterAdmin(admin.ModelAdmin):
    """Admin interface for SymbolMaster model."""
    
    list_display = [
        'symbol_ticker',
        'symbol',
        'exchange',
        'segment',
        'instrument_type',
        'lot_size',
        'tick_size',
        'expiry_date',
        'is_active',
        'created_at',
    ]
    
    list_filter = [
        'exchange',
        'segment',
        'instrument_type',
        'is_active',
        'expiry_date',
    ]
    
    search_fields = [
        'symbol',
        'symbol_ticker',
        'description',
        'isin',
        'fytoken',
    ]
    
    readonly_fields = [
        'fytoken',
        'created_at',
        'updated_at',
        'raw_data',
    ]
    
    ordering = ['symbol']
    
    list_per_page = 50
    
    # Use fyers_historical database
    using = 'fyers_historical'
    
    def get_queryset(self, request):
        return super().get_queryset(request).using(self.using)
    
    def save_model(self, request, obj, form, change):
        obj.save(using=self.using)
    
    def delete_model(self, request, obj):
        obj.delete(using=self.using)
    
    fieldsets = (
        ('Basic Information', {
            'fields': (
                'fytoken',
                'symbol',
                'symbol_ticker',
                'description',
            )
        }),
        ('Exchange & Segment', {
            'fields': (
                'exchange',
                'segment',
                'instrument_type',
            )
        }),
        ('Trading Parameters', {
            'fields': (
                'lot_size',
                'tick_size',
                'price_precision',
                'isin',
                'exchange_token',
            )
        }),
        ('Derivatives', {
            'fields': (
                'strike_price',
                'option_type',
                'expiry_date',
                'underlying_symbol',
            ),
            'classes': ('collapse',),
        }),
        ('Status', {
            'fields': (
                'is_active',
            )
        }),
        ('Metadata', {
            'fields': (
                'created_at',
                'updated_at',
                'raw_data',
            ),
            'classes': ('collapse',),
        }),
    )


@admin.register(SymbolImportLog)
class SymbolImportLogAdmin(admin.ModelAdmin):
    """Admin interface for SymbolImportLog model."""
    
    list_display = [
        'id',
        'segment',
        'status_badge',
        'total_records',
        'records_added',
        'records_skipped',
        'records_failed',
        'duration_display',
        'started_at',
    ]
    
    list_filter = [
        'segment',
        'status',
        'started_at',
    ]
    
    readonly_fields = [
        'segment',
        'status',
        'total_records',
        'records_added',
        'records_skipped',
        'records_updated',
        'records_failed',
        'error_message',
        'started_at',
        'completed_at',
        'duration_seconds',
    ]
    
    ordering = ['-started_at']
    
    list_per_page = 25
    
    # Use fyers_historical database
    using = 'fyers_historical'
    
    def get_queryset(self, request):
        return super().get_queryset(request).using(self.using)
    
    def save_model(self, request, obj, form, change):
        obj.save(using=self.using)
    
    def delete_model(self, request, obj):
        obj.delete(using=self.using)
    
    def status_badge(self, obj):
        """Display status as colored badge."""
        colors = {
            'STARTED': '#ffc107',
            'IN_PROGRESS': '#17a2b8',
            'COMPLETED': '#28a745',
            'FAILED': '#dc3545',
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px; font-size: 11px;">{}</span>',
            color,
            obj.status
        )
    status_badge.short_description = 'Status'
    
    def duration_display(self, obj):
        """Display duration in human-readable format."""
        if obj.duration_seconds:
            if obj.duration_seconds < 60:
                return f"{obj.duration_seconds:.1f}s"
            else:
                minutes = int(obj.duration_seconds // 60)
                seconds = obj.duration_seconds % 60
                return f"{minutes}m {seconds:.1f}s"
        return '-'
    duration_display.short_description = 'Duration'
