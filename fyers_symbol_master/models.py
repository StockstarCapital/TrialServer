"""
Models for FYERS Symbol Master

This module contains the database models for storing trading symbols
from FYERS Symbol Master CSV files across different exchanges and segments.

Database: fyers_historical (Port 24003)
"""

from django.db import models
from django.utils import timezone


class SymbolMaster(models.Model):
    """
    Master table for storing all FYERS trading symbols.
    
    This model stores symbol data from all 7 FYERS Symbol Master CSV files:
    - NSE Capital Market (NSE_CM)
    - NSE Equity Derivatives (NSE_FO)
    - NSE Currency Derivatives (NSE_CD)
    - NSE Commodity (NSE_COM)
    - BSE Capital Market (BSE_CM)
    - BSE Equity Derivatives (BSE_FO)
    - MCX Commodity (MCX_COM)
    """
    
    # Market Segment Choices
    SEGMENT_CHOICES = [
        ('NSE_CM', 'NSE - Capital Market'),
        ('NSE_FO', 'NSE - Equity Derivatives'),
        ('NSE_CD', 'NSE - Currency Derivatives'),
        ('NSE_COM', 'NSE - Commodity'),
        ('BSE_CM', 'BSE - Capital Market'),
        ('BSE_FO', 'BSE - Equity Derivatives'),
        ('MCX_COM', 'MCX - Commodity'),
    ]
    
    # Exchange Choices
    EXCHANGE_CHOICES = [
        ('NSE', 'National Stock Exchange'),
        ('BSE', 'Bombay Stock Exchange'),
        ('MCX', 'Multi Commodity Exchange'),
    ]
    
    # Primary identifier from FYERS
    fytoken = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        help_text="Unique FYERS token identifier"
    )
    
    # Symbol information
    symbol = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Trading symbol (e.g., NSE:RELIANCE-EQ)"
    )
    
    symbol_ticker = models.CharField(
        max_length=50,
        db_index=True,
        blank=True,
        default='',
        help_text="Short ticker symbol (e.g., RELIANCE)"
    )
    
    # Exchange and segment
    exchange = models.CharField(
        max_length=10,
        choices=EXCHANGE_CHOICES,
        db_index=True,
        help_text="Exchange (NSE/BSE/MCX)"
    )
    
    segment = models.CharField(
        max_length=10,
        choices=SEGMENT_CHOICES,
        db_index=True,
        help_text="Market segment"
    )
    
    # Instrument details
    instrument_type = models.CharField(
        max_length=20,
        blank=True,
        default='',
        help_text="Type of instrument (EQ, FUT, OPT, etc.)"
    )
    
    description = models.CharField(
        max_length=255,
        blank=True,
        default='',
        help_text="Symbol description/company name"
    )
    
    # Trading parameters
    lot_size = models.IntegerField(
        default=1,
        help_text="Lot size for trading"
    )
    
    tick_size = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        default=0.05,
        help_text="Minimum price movement"
    )
    
    # ISIN (International Securities Identification Number)
    isin = models.CharField(
        max_length=20,
        blank=True,
        default='',
        db_index=True,
        help_text="ISIN code"
    )
    
    # Option/Future specific fields
    strike_price = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Strike price for options"
    )
    
    option_type = models.CharField(
        max_length=5,
        blank=True,
        default='',
        help_text="Option type (CE/PE)"
    )
    
    expiry_date = models.DateField(
        null=True,
        blank=True,
        db_index=True,
        help_text="Expiry date for derivatives"
    )
    
    # Underlying for derivatives
    underlying_symbol = models.CharField(
        max_length=50,
        blank=True,
        default='',
        help_text="Underlying symbol for derivatives"
    )
    
    # Additional fields from CSV
    exchange_token = models.CharField(
        max_length=50,
        blank=True,
        default='',
        help_text="Exchange-specific token"
    )
    
    # Price range
    price_precision = models.IntegerField(
        default=2,
        help_text="Decimal precision for price"
    )
    
    # Trading status
    is_active = models.BooleanField(
        default=True,
        help_text="Whether symbol is currently tradeable"
    )
    
    # Timestamps
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When record was first imported"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="When record was last updated"
    )
    
    # Store raw CSV data for reference
    raw_data = models.JSONField(
        null=True,
        blank=True,
        help_text="Original CSV row data as JSON"
    )
    
    class Meta:
        db_table = 'fyers_symbol_master'
        ordering = ['symbol']
        verbose_name = 'FYERS Symbol'
        verbose_name_plural = 'FYERS Symbols'
        
        # Indexes for common queries
        indexes = [
            models.Index(fields=['exchange', 'segment']),
            models.Index(fields=['symbol_ticker', 'exchange']),
            models.Index(fields=['segment', 'instrument_type']),
            models.Index(fields=['expiry_date']),
            models.Index(fields=['underlying_symbol']),
        ]
        
        # Unique constraint as backup to fytoken
        constraints = [
            models.UniqueConstraint(
                fields=['symbol', 'exchange', 'segment'],
                name='unique_symbol_exchange_segment'
            )
        ]
    
    def __str__(self):
        return f"{self.symbol} ({self.segment})"
    
    @property
    def is_derivative(self):
        """Check if symbol is a derivative instrument"""
        return self.segment in ['NSE_FO', 'NSE_CD', 'NSE_COM', 'BSE_FO', 'MCX_COM']
    
    @property
    def is_equity(self):
        """Check if symbol is an equity instrument"""
        return self.segment in ['NSE_CM', 'BSE_CM']


class SymbolImportLog(models.Model):
    """
    Audit log for tracking symbol import operations.
    """
    
    STATUS_CHOICES = [
        ('STARTED', 'Started'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]
    
    segment = models.CharField(
        max_length=10,
        help_text="Market segment that was imported"
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='STARTED'
    )
    
    # Statistics
    total_records = models.IntegerField(
        default=0,
        help_text="Total records in CSV file"
    )
    
    records_added = models.IntegerField(
        default=0,
        help_text="New records added to database"
    )
    
    records_skipped = models.IntegerField(
        default=0,
        help_text="Records skipped (duplicates)"
    )
    
    records_updated = models.IntegerField(
        default=0,
        help_text="Existing records updated"
    )
    
    records_failed = models.IntegerField(
        default=0,
        help_text="Records that failed to import"
    )
    
    # Error tracking
    error_message = models.TextField(
        blank=True,
        default='',
        help_text="Error message if import failed"
    )
    
    # Timestamps
    started_at = models.DateTimeField(
        auto_now_add=True
    )
    
    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )
    
    # Duration in seconds
    duration_seconds = models.FloatField(
        null=True,
        blank=True
    )
    
    class Meta:
        db_table = 'fyers_symbol_import_log'
        ordering = ['-started_at']
        verbose_name = 'Symbol Import Log'
        verbose_name_plural = 'Symbol Import Logs'
    
    def __str__(self):
        return f"{self.segment} - {self.status} ({self.started_at})"
    
    def mark_completed(self):
        """Mark import as completed and calculate duration"""
        self.status = 'COMPLETED'
        self.completed_at = timezone.now()
        self.duration_seconds = (self.completed_at - self.started_at).total_seconds()
        self.save()
    
    def mark_failed(self, error_message):
        """Mark import as failed with error message"""
        self.status = 'FAILED'
        self.error_message = str(error_message)
        self.completed_at = timezone.now()
        self.duration_seconds = (self.completed_at - self.started_at).total_seconds()
        self.save()
