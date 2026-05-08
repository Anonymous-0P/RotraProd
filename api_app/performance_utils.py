"""
Performance optimization utilities for API views
- Query optimization helpers
- Caching decorators
- Pagination helpers
"""

from functools import wraps
from django.views.decorators.cache import cache_page
from django.core.cache import cache
from django.utils.decorators import method_decorator
from rest_framework.response import Response
from django.core.paginator import Paginator
import hashlib
import json


def cache_api_response(timeout=300):
    """
    Cache API responses based on request parameters
    Default timeout: 5 minutes
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Create cache key from request parameters
            cache_key_parts = [
                request.path,
                request.GET.urlencode(),
                str(request.user.id) if request.user.is_authenticated else 'anonymous'
            ]
            cache_key = 'api_' + hashlib.md5(
                ':'.join(cache_key_parts).encode()
            ).hexdigest()
            
            # Try to get from cache
            cached_response = cache.get(cache_key)
            if cached_response is not None:
                return cached_response
            
            # Call the view
            response = view_func(request, *args, **kwargs)
            
            # Cache the response if it's successful
            if hasattr(response, 'status_code') and 200 <= response.status_code < 300:
                cache.set(cache_key, response, timeout)
            
            return response
        
        return wrapper
    return decorator


def cache_view_method(timeout=300):
    """
    Decorator for DRF APIView methods (get, post, etc.)
    """
    def decorator(method):
        @wraps(method)
        def wrapper(self, request, *args, **kwargs):
            # Create cache key
            cache_key_parts = [
                request.path,
                request.GET.urlencode(),
                str(request.user.id) if request.user.is_authenticated else 'anonymous'
            ]
            cache_key = 'api_' + hashlib.md5(
                ':'.join(cache_key_parts).encode()
            ).hexdigest()
            
            # Try to get from cache
            cached_response = cache.get(cache_key)
            if cached_response is not None:
                return cached_response
            
            # Call the method
            response = method(self, request, *args, **kwargs)
            
            # Cache the response if it's successful
            if hasattr(response, 'status_code') and 200 <= response.status_code < 300:
                cache.set(cache_key, response, timeout)
            
            return response
        
        return wrapper
    return decorator


def invalidate_cache_pattern(pattern):
    """
    Invalidate all cache keys matching a pattern
    
    Usage:
        invalidate_cache_pattern('api_vendor_*')
    """
    # Note: This requires Redis backend to work efficiently
    # For production, implement proper cache invalidation strategy
    pass


class QueryOptimizer:
    """
    Helper class for optimizing database queries
    """
    
    @staticmethod
    def paginate_queryset(queryset, page_size=20, page=1):
        """
        Paginate a queryset
        
        Returns:
            (paginated_queryset, page_info)
        """
        paginator = Paginator(queryset, page_size)
        page_obj = paginator.get_page(page)
        
        return page_obj.object_list, {
            'total_count': paginator.count,
            'total_pages': paginator.num_pages,
            'current_page': page_obj.number,
            'has_next': page_obj.has_next(),
            'has_prev': page_obj.has_previous(),
        }
    
    @staticmethod
    def apply_select_related(queryset, relations):
        """
        Apply select_related to avoid N+1 queries
        
        Usage:
            QueryOptimizer.apply_select_related(
                Load.objects.all(),
                ['customer', 'driver', 'vehicle__owner']
            )
        """
        return queryset.select_related(*relations)
    
    @staticmethod
    def apply_prefetch_related(queryset, relations):
        """
        Apply prefetch_related to optimize related queries
        
        Usage:
            QueryOptimizer.apply_prefetch_related(
                Load.objects.all(),
                ['requests', 'comments']
            )
        """
        return queryset.prefetch_related(*relations)
    
    @staticmethod
    def optimize_queryset(queryset, select_related_fields=None, prefetch_related_fields=None):
        """
        Apply both select_related and prefetch_related optimizations
        """
        if select_related_fields:
            queryset = queryset.select_related(*select_related_fields)
        if prefetch_related_fields:
            queryset = queryset.prefetch_related(*prefetch_related_fields)
        return queryset


def bulk_create_with_batch(model, objects, batch_size=1000):
    """
    Efficiently create multiple objects with batching
    """
    return model.objects.bulk_create(objects, batch_size=batch_size)


def bulk_update_with_batch(model, objects, fields, batch_size=1000):
    """
    Efficiently update multiple objects with batching
    """
    return model.objects.bulk_update(objects, fields, batch_size=batch_size)
