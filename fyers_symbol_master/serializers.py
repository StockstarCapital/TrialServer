"""
Serializers for FYERS Symbol Master API

Provides serialization for symbol data display, search, and import operations.
"""

from rest_framework import serializers
from .models import SymbolMaster, SymbolImportLog


class SymbolMasterSerializer(serializers.ModelSerializer):
    """
    Full serializer for SymbolMaster model.
    Used for detailed views and database records.
    """
    
    is_derivative = serializers.ReadOnlyField()
    is_equity = serializers.ReadOnlyField()
    
    class Meta:
        model = SymbolMaster
        fields = [
            'id',
            'fytoken',
            'symbol',
            'symbol_ticker',
            'exchange',
            'segment',
            'instrument_type',
            'description',
            'lot_size',
            'tick_size',
            'isin',
            'strike_price',
            'option_type',
            'expiry_date',
            'underlying_symbol',
            'exchange_token',
            'price_precision',
            'is_active',
            'is_derivative',
            'is_equity',
            'created_at',
            'updated_at',
        ]


class SymbolMasterListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for list views.
    Optimized for displaying in tables with essential columns only.
    """
    
    class Meta:
        model = SymbolMaster
        fields = [
            'id',
            'fytoken',
            'symbol',
            'symbol_ticker',
            'exchange',
            'segment',
            'instrument_type',
            'description',
            'lot_size',
            'tick_size',
            'isin',
            'expiry_date',
            'is_active',
        ]


class SymbolMasterMinimalSerializer(serializers.ModelSerializer):
    """
    Minimal serializer for dropdowns and autocomplete.
    """
    
    label = serializers.SerializerMethodField()
    value = serializers.CharField(source='fytoken')
    
    class Meta:
        model = SymbolMaster
        fields = ['value', 'label', 'symbol', 'symbol_ticker', 'exchange']
    
    def get_label(self, obj):
        return f"{obj.symbol_ticker} - {obj.description}" if obj.description else obj.symbol


class SymbolImportLogSerializer(serializers.ModelSerializer):
    """
    Serializer for import log records.
    """
    
    class Meta:
        model = SymbolImportLog
        fields = [
            'id',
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


class ImportResultSerializer(serializers.Serializer):
    """
    Serializer for import operation results returned to frontend.
    """
    
    success = serializers.BooleanField()
    segment = serializers.CharField()
    message = serializers.CharField()
    statistics = serializers.DictField(child=serializers.IntegerField())
    duration_seconds = serializers.FloatField(required=False)
    log_id = serializers.IntegerField(required=False)


class SegmentInfoSerializer(serializers.Serializer):
    """
    Serializer for segment information.
    """
    
    segment = serializers.CharField()
    label = serializers.CharField()
    csv_url = serializers.URLField()
    exchange = serializers.CharField()
    db_count = serializers.IntegerField()
    last_import = serializers.DateTimeField(allow_null=True)
