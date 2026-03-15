"""
Service layer for FYERS Symbol Master operations.

Handles CSV fetching, parsing, caching, and database import logic.

IMPORTANT: Uses 'fyers_historical' database as per your multi-database architecture.

UPDATED: Now handles FYERS headerless CSV format (no column names, only data rows)
"""

import csv
import io
import logging
import hashlib
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Dict, List, Optional
from django.core.cache import cache
from django.db import transaction
from django.utils import timezone
import requests

from .models import SymbolMaster, SymbolImportLog

logger = logging.getLogger(__name__)

# Database alias for this app (matches your routers.py)
DB_ALIAS = 'fyers_historical'


class FyersSymbolMasterService:
    """
    Service class for managing FYERS Symbol Master operations.
    
    Handles headerless CSV format from FYERS:
    Column positions: fytoken,description,?,?,tick_size,isin,hours,date,?,symbol,lot_size,?,exchange_token,symbol_ticker,...
    """
    
    # CSV URLs for each market segment
    SEGMENT_CONFIG = {
        'NSE_CM': {
            'label': 'NSE - Capital Market',
            'url': 'https://public.fyers.in/sym_details/NSE_CM.csv',
            'exchange': 'NSE',
        },
        'NSE_FO': {
            'label': 'NSE - Equity Derivatives',
            'url': 'https://public.fyers.in/sym_details/NSE_FO.csv',
            'exchange': 'NSE',
        },
        'NSE_CD': {
            'label': 'NSE - Currency Derivatives',
            'url': 'https://public.fyers.in/sym_details/NSE_CD.csv',
            'exchange': 'NSE',
        },
        'NSE_COM': {
            'label': 'NSE - Commodity',
            'url': 'https://public.fyers.in/sym_details/NSE_COM.csv',
            'exchange': 'NSE',
        },
        'BSE_CM': {
            'label': 'BSE - Capital Market',
            'url': 'https://public.fyers.in/sym_details/BSE_CM.csv',
            'exchange': 'BSE',
        },
        'BSE_FO': {
            'label': 'BSE - Equity Derivatives',
            'url': 'https://public.fyers.in/sym_details/BSE_FO.csv',
            'exchange': 'BSE',
        },
        'MCX_COM': {
            'label': 'MCX - Commodity',
            'url': 'https://public.fyers.in/sym_details/MCX_COM.csv',
            'exchange': 'MCX',
        },
    }
    
    # CSV Column mapping (0-indexed positions for headerless CSV)
    # Based on actual FYERS CSV format
    CSV_COLUMNS = {
        'fytoken': 0,           # 101000000016921
        'description': 1,       # 20 MICRONS LTD
        'tick_size': 4,         # 0.01
        'isin': 5,              # INE144J01027
        'symbol': 9,            # NSE:20MICRONS-EQ
        'lot_size': 10,         # 10
        'exchange_token': 12,   # 16921
        'symbol_ticker': 13,    # 20MICRONS
    }
    
    # Cache timeout in seconds (15 minutes)
    CACHE_TIMEOUT = 900
    
    # Request timeout in seconds
    REQUEST_TIMEOUT = 30
    
    @classmethod
    def get_segment_list(cls) -> List[Dict]:
        """
        Get list of all available segments with their info.
        
        Returns:
            List of segment dictionaries with db counts and last import time
        """
        segments = []
        
        for segment_code, config in cls.SEGMENT_CONFIG.items():
            # Get database count for this segment
            try:
                db_count = SymbolMaster.objects.using(DB_ALIAS).filter(segment=segment_code).count()
            except Exception:
                db_count = 0
            
            # Get last successful import
            try:
                last_import = SymbolImportLog.objects.using(DB_ALIAS).filter(
                    segment=segment_code,
                    status='COMPLETED'
                ).order_by('-completed_at').first()
                last_import_time = last_import.completed_at if last_import else None
            except Exception:
                last_import_time = None
            
            segments.append({
                'segment': segment_code,
                'label': config['label'],
                'csv_url': config['url'],
                'exchange': config['exchange'],
                'db_count': db_count,
                'last_import': last_import_time,
            })
        
        return segments
    
    @classmethod
    def get_cache_key(cls, segment: str) -> str:
        """Generate cache key for segment CSV data."""
        return f"fyers_csv_{segment}"
    
    @classmethod
    def fetch_csv_data(cls, segment: str, use_cache: bool = True) -> Dict:
        """
        Fetch CSV data from FYERS for a specific segment.
        
        Args:
            segment: Market segment code (e.g., 'NSE_CM')
            use_cache: Whether to use cached data if available
            
        Returns:
            Dictionary with columns, data, and metadata
            
        Raises:
            ValueError: If segment is invalid
            requests.RequestException: If CSV download fails
        """
        if segment not in cls.SEGMENT_CONFIG:
            raise ValueError(f"Invalid segment: {segment}. Valid segments: {list(cls.SEGMENT_CONFIG.keys())}")
        
        config = cls.SEGMENT_CONFIG[segment]
        cache_key = cls.get_cache_key(segment)
        
        # Check cache first
        if use_cache:
            cached_data = cache.get(cache_key)
            if cached_data:
                logger.info(f"Returning cached CSV data for {segment}")
                cached_data['cached'] = True
                return cached_data
        
        # Fetch from FYERS
        logger.info(f"Fetching CSV data for {segment} from {config['url']}")
        
        try:
            response = requests.get(
                config['url'],
                timeout=cls.REQUEST_TIMEOUT,
                headers={'User-Agent': 'StockstarCapital/1.0'}
            )
            response.raise_for_status()
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch CSV for {segment}: {str(e)}")
            raise
        
        # Parse CSV (headerless format)
        csv_content = response.content.decode('utf-8')
        parsed_data = cls._parse_csv_headerless(csv_content, segment, config['exchange'])
        
        # Add metadata
        result = {
            'segment': segment,
            'segment_label': config['label'],
            'exchange': config['exchange'],
            'columns': ['fytoken', 'symbol', 'symbol_ticker', 'description', 'isin', 'lot_size', 'tick_size', 'exchange_token'],
            'data': parsed_data,
            'total_records': len(parsed_data),
            'cached': False,
            'fetched_at': timezone.now().isoformat(),
        }
        
        # Cache the result
        cache.set(cache_key, result, cls.CACHE_TIMEOUT)
        
        logger.info(f"Successfully fetched {result['total_records']} records for {segment}")
        
        return result
    
    @classmethod
    def _parse_csv_headerless(cls, csv_content: str, segment: str, exchange: str) -> List[Dict]:
        """
        Parse headerless CSV content into structured data.
        
        FYERS CSV format has no header row - it's pure data.
        Column positions are fixed: fytoken,description,?,?,tick_size,isin,hours,date,?,symbol,lot_size,?,exchange_token,symbol_ticker,...
        """
        data = []
        
        for line_num, line in enumerate(csv_content.strip().split('\n'), 1):
            try:
                # Skip empty lines
                if not line.strip():
                    continue
                
                # Parse CSV row
                reader = csv.reader(io.StringIO(line))
                row = next(reader)
                
                # Skip if not enough columns
                if len(row) < 14:
                    logger.debug(f"Skipping line {line_num}: only {len(row)} columns")
                    continue
                
                # Extract data using column positions
                fytoken = row[cls.CSV_COLUMNS['fytoken']].strip() if len(row) > cls.CSV_COLUMNS['fytoken'] else ''
                symbol = row[cls.CSV_COLUMNS['symbol']].strip() if len(row) > cls.CSV_COLUMNS['symbol'] else ''
                
                # Skip if no fytoken or symbol
                if not fytoken or not symbol:
                    logger.debug(f"Skipping line {line_num}: missing fytoken or symbol")
                    continue
                
                record = {
                    'fytoken': fytoken,
                    'description': row[cls.CSV_COLUMNS['description']].strip() if len(row) > cls.CSV_COLUMNS['description'] else '',
                    'tick_size': row[cls.CSV_COLUMNS['tick_size']].strip() if len(row) > cls.CSV_COLUMNS['tick_size'] else '0.01',
                    'isin': row[cls.CSV_COLUMNS['isin']].strip() if len(row) > cls.CSV_COLUMNS['isin'] else '',
                    'symbol': symbol,
                    'lot_size': row[cls.CSV_COLUMNS['lot_size']].strip() if len(row) > cls.CSV_COLUMNS['lot_size'] else '1',
                    'exchange_token': row[cls.CSV_COLUMNS['exchange_token']].strip() if len(row) > cls.CSV_COLUMNS['exchange_token'] else '',
                    'symbol_ticker': row[cls.CSV_COLUMNS['symbol_ticker']].strip() if len(row) > cls.CSV_COLUMNS['symbol_ticker'] else '',
                    '_segment': segment,
                    '_exchange': exchange,
                    '_raw': row,
                }
                
                data.append(record)
                
            except Exception as e:
                logger.warning(f"Error parsing line {line_num}: {str(e)}")
                continue
        
        logger.info(f"Parsed {len(data)} valid records from CSV")
        return data
    
    @classmethod
    def search_csv_data(
        cls,
        segment: str,
        query: str,
        page: int = 1,
        page_size: int = 50
    ) -> Dict:
        """
        Search and paginate CSV data.
        """
        csv_data = cls.fetch_csv_data(segment)
        data = csv_data['data']
        
        # Apply search filter if query provided
        if query:
            query_lower = query.lower()
            filtered_data = []
            
            for row in data:
                # Search in key fields
                if (query_lower in row.get('symbol', '').lower() or
                    query_lower in row.get('symbol_ticker', '').lower() or
                    query_lower in row.get('description', '').lower() or
                    query_lower in row.get('isin', '').lower()):
                    filtered_data.append(row)
            
            data = filtered_data
        
        # Calculate pagination
        total_records = len(data)
        total_pages = (total_records + page_size - 1) // page_size
        
        page = max(1, min(page, total_pages)) if total_pages > 0 else 1
        
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        page_data = data[start_idx:end_idx]
        
        return {
            'segment': segment,
            'segment_label': csv_data['segment_label'],
            'columns': csv_data['columns'],
            'data': page_data,
            'pagination': {
                'total_records': total_records,
                'total_pages': total_pages,
                'current_page': page,
                'page_size': page_size,
                'has_next': page < total_pages,
                'has_previous': page > 1,
            },
            'query': query,
            'cached': csv_data.get('cached', False),
        }
    
    @classmethod
    def import_to_database(cls, segment: str) -> Dict:
        """
        Import CSV data to database for a specific segment.
        
        Uses 'fyers_historical' database as per your architecture.
        """
        if segment not in cls.SEGMENT_CONFIG:
            raise ValueError(f"Invalid segment: {segment}")
        
        config = cls.SEGMENT_CONFIG[segment]
        
        # Create import log
        import_log = SymbolImportLog.objects.using(DB_ALIAS).create(
            segment=segment,
            status='IN_PROGRESS'
        )
        
        try:
            # Fetch fresh CSV data (bypass cache for import)
            csv_data = cls.fetch_csv_data(segment, use_cache=False)
            
            import_log.total_records = csv_data['total_records']
            import_log.save(using=DB_ALIAS)
            
            # Process records
            added = 0
            skipped = 0
            updated = 0
            failed = 0
            
            logger.info(f"Starting import of {csv_data['total_records']} records for {segment}")
            
            with transaction.atomic(using=DB_ALIAS):
                for idx, row in enumerate(csv_data['data'], 1):
                    try:
                        result = cls._process_symbol_row(row, segment, config['exchange'])
                        
                        if result == 'added':
                            added += 1
                        elif result == 'updated':
                            updated += 1
                        elif result == 'skipped':
                            skipped += 1
                        
                        # Log progress every 100 records
                        if idx % 100 == 0:
                            logger.info(f"Processed {idx}/{csv_data['total_records']} records...")
                            
                    except Exception as e:
                        logger.warning(f"Failed to process row {idx}: {str(e)}")
                        failed += 1
            
            # Update import log
            import_log.records_added = added
            import_log.records_skipped = skipped
            import_log.records_updated = updated
            import_log.records_failed = failed
            import_log.mark_completed()
            
            # Clear cache after successful import
            cache.delete(cls.get_cache_key(segment))
            
            logger.info(f"Import completed: {added} added, {skipped} skipped, {failed} failed")
            
            return {
                'success': True,
                'segment': segment,
                'message': f"Successfully imported symbols for {config['label']}",
                'statistics': {
                    'total_records': import_log.total_records,
                    'records_added': added,
                    'records_skipped': skipped,
                    'records_updated': updated,
                    'records_failed': failed,
                },
                'duration_seconds': import_log.duration_seconds,
                'log_id': import_log.id,
            }
            
        except Exception as e:
            logger.error(f"Import failed for {segment}: {str(e)}")
            import_log.mark_failed(str(e))
            
            return {
                'success': False,
                'segment': segment,
                'message': f"Import failed: {str(e)}",
                'statistics': {
                    'total_records': import_log.total_records,
                    'records_added': 0,
                    'records_skipped': 0,
                    'records_updated': 0,
                    'records_failed': 0,
                },
                'log_id': import_log.id,
            }
    
    @classmethod
    def _process_symbol_row(cls, row: Dict, segment: str, exchange: str) -> str:
        """
        Process a single CSV row and insert/update database.
        """
        fytoken = row.get('fytoken', '')
        
        if not fytoken:
            raise ValueError("No fytoken found in row")
        
        # Check if record exists
        existing = SymbolMaster.objects.using(DB_ALIAS).filter(fytoken=fytoken).first()
        
        if existing:
            return 'skipped'
        
        # Parse fields
        def safe_decimal(value, default=Decimal('0.01')):
            try:
                return Decimal(str(value).replace(',', '')) if value else default
            except:
                return default
        
        def safe_int(value, default=1):
            try:
                return int(float(str(value).replace(',', ''))) if value else default
            except:
                return default
        
        # Create new record
        SymbolMaster.objects.using(DB_ALIAS).create(
            fytoken=fytoken,
            symbol=row.get('symbol', ''),
            symbol_ticker=row.get('symbol_ticker', ''),
            exchange=exchange,
            segment=segment,
            description=row.get('description', ''),
            lot_size=safe_int(row.get('lot_size'), 1),
            tick_size=safe_decimal(row.get('tick_size'), Decimal('0.01')),
            isin=row.get('isin', ''),
            exchange_token=row.get('exchange_token', ''),
            is_active=True,
            raw_data=row.get('_raw', []),
        )
        
        return 'added'
    
    @classmethod
    def get_import_history(cls, segment: Optional[str] = None, limit: int = 20) -> List[Dict]:
        """
        Get import history logs.
        """
        try:
            queryset = SymbolImportLog.objects.using(DB_ALIAS).all()
            
            if segment:
                queryset = queryset.filter(segment=segment)
            
            logs = queryset.order_by('-started_at')[:limit]
            
            return [
                {
                    'id': log.id,
                    'segment': log.segment,
                    'segment_label': cls.SEGMENT_CONFIG.get(log.segment, {}).get('label', log.segment),
                    'status': log.status,
                    'total_records': log.total_records,
                    'records_added': log.records_added,
                    'records_skipped': log.records_skipped,
                    'records_updated': log.records_updated,
                    'records_failed': log.records_failed,
                    'error_message': log.error_message,
                    'started_at': log.started_at,
                    'completed_at': log.completed_at,
                    'duration_seconds': log.duration_seconds,
                }
                for log in logs
            ]
        except Exception as e:
            logger.error(f"Error getting import history: {str(e)}")
            return []
    
    @classmethod
    def clear_segment_cache(cls, segment: str) -> bool:
        """Clear cached CSV data for a segment."""
        cache_key = cls.get_cache_key(segment)
        cache.delete(cache_key)
        return True
    
    @classmethod
    def clear_all_cache(cls) -> bool:
        """Clear all cached CSV data."""
        for segment in cls.SEGMENT_CONFIG.keys():
            cls.clear_segment_cache(segment)
        return True