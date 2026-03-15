"""
API Views for FYERS Symbol Master

Provides REST API endpoints for:
- Listing available segments
- Fetching CSV data with search and pagination
- Importing symbols to database
- Querying imported symbols
- Viewing import history

Follows the same patterns as your existing fyers_historical_data views.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.db.models import Q

from .models import SymbolMaster, SymbolImportLog
from .serializers import (
    SymbolMasterSerializer,
    SymbolMasterListSerializer,
    SymbolMasterMinimalSerializer,
    SymbolImportLogSerializer,
    ImportResultSerializer,
    SegmentInfoSerializer,
)
from .services import FyersSymbolMasterService

import logging

logger = logging.getLogger(__name__)

# Database alias
DB_ALIAS = 'fyers_historical'


class SegmentListView(APIView):
    """
    API endpoint to get list of all available market segments.
    
    GET /api/symbol-master/segments/
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Get all available segments with their info."""
        try:
            segments = FyersSymbolMasterService.get_segment_list()
            serializer = SegmentInfoSerializer(segments, many=True)
            
            return Response({
                'status': 'success',
                'message': 'Segments retrieved successfully',
                'data': serializer.data,
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Error fetching segments: {str(e)}")
            return Response({
                'status': 'error',
                'message': 'Failed to fetch segments',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CSVDataView(APIView):
    """
    API endpoint to fetch and search CSV data from FYERS.
    
    GET /api/symbol-master/csv/<segment>/
    
    Query Parameters:
    - search: Search query string (optional)
    - page: Page number (default: 1)
    - page_size: Records per page (default: 50, max: 100)
    - use_cache: Whether to use cached data (default: true)
    """
    permission_classes = [AllowAny]
    
    def get(self, request, segment):
        """Fetch CSV data for a specific segment."""
        try:
            # Get query parameters
            search_query = request.query_params.get('search', '')
            page = int(request.query_params.get('page', 1))
            page_size = min(int(request.query_params.get('page_size', 50)), 100)
            use_cache = request.query_params.get('use_cache', 'true').lower() == 'true'
            
            if search_query:
                result = FyersSymbolMasterService.search_csv_data(
                    segment=segment,
                    query=search_query,
                    page=page,
                    page_size=page_size,
                )
            else:
                csv_data = FyersSymbolMasterService.fetch_csv_data(
                    segment=segment,
                    use_cache=use_cache,
                )
                
                # Manual pagination
                data = csv_data['data']
                total_records = len(data)
                total_pages = (total_records + page_size - 1) // page_size
                
                page = max(1, min(page, total_pages)) if total_pages > 0 else 1
                start_idx = (page - 1) * page_size
                end_idx = start_idx + page_size
                
                result = {
                    'segment': segment,
                    'segment_label': csv_data['segment_label'],
                    'columns': csv_data['columns'],
                    'data': data[start_idx:end_idx],
                    'pagination': {
                        'total_records': total_records,
                        'total_pages': total_pages,
                        'current_page': page,
                        'page_size': page_size,
                        'has_next': page < total_pages,
                        'has_previous': page > 1,
                    },
                    'cached': csv_data.get('cached', False),
                }
            
            return Response({
                'status': 'success',
                'message': f'CSV data for {segment} retrieved successfully',
                **result,
            }, status=status.HTTP_200_OK)
            
        except ValueError as e:
            return Response({
                'status': 'error',
                'message': str(e),
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            logger.error(f"Error fetching CSV data for {segment}: {str(e)}")
            return Response({
                'status': 'error',
                'message': f"Failed to fetch CSV data: {str(e)}",
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ImportSymbolsView(APIView):
    """
    API endpoint to import symbols from CSV to database.
    
    POST /api/symbol-master/import/<segment>/
    """
    permission_classes = [AllowAny]
    
    def post(self, request, segment):
        """Import symbols from CSV to database."""
        try:
            result = FyersSymbolMasterService.import_to_database(segment)
            
            serializer = ImportResultSerializer(result)
            
            if result['success']:
                return Response({
                    'status': 'success',
                    **serializer.data
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'status': 'error',
                    **serializer.data
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                
        except ValueError as e:
            return Response({
                'status': 'error',
                'message': str(e),
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            logger.error(f"Error importing symbols for {segment}: {str(e)}")
            return Response({
                'status': 'error',
                'message': f"Import failed: {str(e)}",
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ImportHistoryView(APIView):
    """
    API endpoint to view import history.
    
    GET /api/symbol-master/import-history/
    GET /api/symbol-master/import-history/?segment=NSE_CM
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Get import history logs."""
        try:
            segment = request.query_params.get('segment')
            limit = int(request.query_params.get('limit', 20))
            
            history = FyersSymbolMasterService.get_import_history(
                segment=segment,
                limit=limit,
            )
            
            return Response({
                'status': 'success',
                'message': 'Import history retrieved successfully',
                'data': history,
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Error fetching import history: {str(e)}")
            return Response({
                'status': 'error',
                'message': f"Failed to fetch import history: {str(e)}",
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ClearCacheView(APIView):
    """
    API endpoint to clear CSV cache.
    
    POST /api/symbol-master/clear-cache/
    POST /api/symbol-master/clear-cache/<segment>/
    """
    permission_classes = [AllowAny]
    
    def post(self, request, segment=None):
        """Clear cached CSV data."""
        try:
            if segment:
                FyersSymbolMasterService.clear_segment_cache(segment)
                message = f"Cache cleared for {segment}"
            else:
                FyersSymbolMasterService.clear_all_cache()
                message = "All cache cleared"
            
            return Response({
                'status': 'success',
                'message': message,
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Error clearing cache: {str(e)}")
            return Response({
                'status': 'error',
                'message': str(e),
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SymbolMasterListView(APIView):
    """
    API endpoint for querying imported symbols from database.
    
    GET /api/symbol-master/symbols/
    
    Query Parameters:
    - search: Search in symbol, symbol_ticker, description
    - segment: Filter by segment (NSE_CM, NSE_FO, etc.)
    - exchange: Filter by exchange (NSE, BSE, MCX)
    - instrument_type: Filter by instrument type
    - page: Page number
    - page_size: Records per page (default: 50, max: 500)
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        """List imported symbols with filtering and pagination."""
        try:
            # Get query parameters
            search = request.query_params.get('search', '')
            segment = request.query_params.get('segment')
            exchange = request.query_params.get('exchange')
            instrument_type = request.query_params.get('instrument_type')
            page = int(request.query_params.get('page', 1))
            page_size = min(int(request.query_params.get('page_size', 50)), 500)
            
            # Build queryset
            queryset = SymbolMaster.objects.using(DB_ALIAS).filter(is_active=True)
            
            # Apply filters
            if search:
                queryset = queryset.filter(
                    Q(symbol__icontains=search) |
                    Q(symbol_ticker__icontains=search) |
                    Q(description__icontains=search) |
                    Q(isin__icontains=search)
                )
            
            if segment:
                queryset = queryset.filter(segment=segment)
            
            if exchange:
                queryset = queryset.filter(exchange=exchange)
            
            if instrument_type:
                queryset = queryset.filter(instrument_type=instrument_type)
            
            # Order by symbol
            queryset = queryset.order_by('symbol')
            
            # Pagination
            total_records = queryset.count()
            total_pages = (total_records + page_size - 1) // page_size
            
            page = max(1, min(page, total_pages)) if total_pages > 0 else 1
            start_idx = (page - 1) * page_size
            end_idx = start_idx + page_size
            
            symbols = queryset[start_idx:end_idx]
            serializer = SymbolMasterListSerializer(symbols, many=True)
            
            return Response({
                'status': 'success',
                'message': f'{total_records} symbols found',
                'pagination': {
                    'total_records': total_records,
                    'total_pages': total_pages,
                    'current_page': page,
                    'page_size': page_size,
                    'has_next': page < total_pages,
                    'has_previous': page > 1,
                },
                'data': serializer.data,
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Error fetching symbols: {str(e)}")
            return Response({
                'status': 'error',
                'message': f"Failed to fetch symbols: {str(e)}",
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SymbolMasterDetailView(APIView):
    """
    API endpoint for getting single symbol details.
    
    GET /api/symbol-master/symbols/<id>/
    """
    permission_classes = [AllowAny]
    
    def get(self, request, symbol_id):
        """Get symbol details by ID."""
        try:
            symbol = SymbolMaster.objects.using(DB_ALIAS).get(id=symbol_id)
            serializer = SymbolMasterSerializer(symbol)
            
            return Response({
                'status': 'success',
                'message': 'Symbol retrieved successfully',
                'data': serializer.data,
            }, status=status.HTTP_200_OK)
            
        except SymbolMaster.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Symbol not found',
            }, status=status.HTTP_404_NOT_FOUND)
            
        except Exception as e:
            logger.error(f"Error fetching symbol {symbol_id}: {str(e)}")
            return Response({
                'status': 'error',
                'message': f"Failed to fetch symbol: {str(e)}",
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SymbolMasterMinimalView(APIView):
    """
    API endpoint for minimal symbol list (dropdowns/autocomplete).
    
    GET /api/symbol-master/symbols/minimal/
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Get minimal symbol list for dropdowns."""
        try:
            search = request.query_params.get('search', '')
            segment = request.query_params.get('segment')
            exchange = request.query_params.get('exchange')
            limit = min(int(request.query_params.get('limit', 100)), 200)
            
            queryset = SymbolMaster.objects.using(DB_ALIAS).filter(is_active=True)
            
            if search:
                queryset = queryset.filter(
                    Q(symbol__icontains=search) |
                    Q(symbol_ticker__icontains=search)
                )
            
            if segment:
                queryset = queryset.filter(segment=segment)
            
            if exchange:
                queryset = queryset.filter(exchange=exchange)
            
            symbols = queryset[:limit]
            serializer = SymbolMasterMinimalSerializer(symbols, many=True)
            
            return Response({
                'status': 'success',
                'data': serializer.data,
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Error fetching minimal symbols: {str(e)}")
            return Response({
                'status': 'error',
                'message': str(e),
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SymbolsBySegmentView(APIView):
    """
    API endpoint to get symbol counts by segment.
    
    GET /api/symbol-master/symbols/by-segment/
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Get symbols grouped by segment."""
        try:
            from django.db.models import Count
            
            segments = SymbolMaster.objects.using(DB_ALIAS).values('segment').annotate(
                count=Count('id')
            ).order_by('segment')
            
            result = []
            for seg in segments:
                config = FyersSymbolMasterService.SEGMENT_CONFIG.get(seg['segment'], {})
                result.append({
                    'segment': seg['segment'],
                    'label': config.get('label', seg['segment']),
                    'count': seg['count'],
                })
            
            return Response({
                'status': 'success',
                'message': 'Segment counts retrieved successfully',
                'data': result,
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Error fetching segment counts: {str(e)}")
            return Response({
                'status': 'error',
                'message': str(e),
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SymbolImportLogListView(APIView):
    """
    API endpoint for viewing import logs.
    
    GET /api/symbol-master/import-logs/
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        """List import logs."""
        try:
            segment = request.query_params.get('segment')
            limit = int(request.query_params.get('limit', 20))
            
            queryset = SymbolImportLog.objects.using(DB_ALIAS).all()
            
            if segment:
                queryset = queryset.filter(segment=segment)
            
            logs = queryset.order_by('-started_at')[:limit]
            serializer = SymbolImportLogSerializer(logs, many=True)
            
            return Response({
                'status': 'success',
                'message': 'Import logs retrieved successfully',
                'data': serializer.data,
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Error fetching import logs: {str(e)}")
            return Response({
                'status': 'error',
                'message': str(e),
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
