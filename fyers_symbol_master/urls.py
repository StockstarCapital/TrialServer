"""
URL Configuration for FYERS Symbol Master API

All endpoints are prefixed with /api/symbol-master/
"""

from django.urls import path
from .views import (
    SegmentListView,
    CSVDataView,
    ImportSymbolsView,
    ImportHistoryView,
    ClearCacheView,
    SymbolMasterListView,
    SymbolMasterDetailView,
    SymbolMasterMinimalView,
    SymbolsBySegmentView,
    SymbolImportLogListView,
)

app_name = 'fyers_symbol_master'

urlpatterns = [
    # Segment information
    path('segments/', SegmentListView.as_view(), name='segment-list'),
    
    # CSV data endpoints (fetch from FYERS)
    path('csv/<str:segment>/', CSVDataView.as_view(), name='csv-data'),
    
    # Import endpoints
    path('import/<str:segment>/', ImportSymbolsView.as_view(), name='import-symbols'),
    path('import-history/', ImportHistoryView.as_view(), name='import-history'),
    
    # Cache management
    path('clear-cache/', ClearCacheView.as_view(), name='clear-cache-all'),
    path('clear-cache/<str:segment>/', ClearCacheView.as_view(), name='clear-cache-segment'),
    
    # Symbols (from database)
    path('symbols/', SymbolMasterListView.as_view(), name='symbol-list'),
    path('symbols/minimal/', SymbolMasterMinimalView.as_view(), name='symbol-minimal'),
    path('symbols/by-segment/', SymbolsBySegmentView.as_view(), name='symbol-by-segment'),
    path('symbols/<int:symbol_id>/', SymbolMasterDetailView.as_view(), name='symbol-detail'),
    
    # Import logs
    path('import-logs/', SymbolImportLogListView.as_view(), name='import-logs'),
]


"""
API Endpoint Summary:
=====================

1. GET /api/symbol-master/segments/
   - List all available market segments with stats

2. GET /api/symbol-master/csv/{segment}/
   - Fetch CSV data from FYERS for a segment
   - Query params: search, page, page_size, use_cache

3. POST /api/symbol-master/import/{segment}/
   - Import symbols from CSV to database

4. GET /api/symbol-master/import-history/
   - View import history logs
   - Query params: segment, limit

5. POST /api/symbol-master/clear-cache/
   - Clear all CSV cache

6. POST /api/symbol-master/clear-cache/{segment}/
   - Clear cache for specific segment

7. GET /api/symbol-master/symbols/
   - List imported symbols with pagination
   - Query params: search, segment, exchange, page, page_size

8. GET /api/symbol-master/symbols/{id}/
   - Get single symbol details

9. GET /api/symbol-master/symbols/minimal/
   - Get minimal symbol list for dropdowns

10. GET /api/symbol-master/symbols/by-segment/
    - Get symbol counts by segment

11. GET /api/symbol-master/import-logs/
    - List import logs with pagination
"""
