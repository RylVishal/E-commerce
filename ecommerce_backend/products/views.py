import re
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from django.db import connection
from django.db.utils import OperationalError, ProgrammingError
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer
from elasticsearch_dsl import Q
from .documents import ProductDocument

class CategoryListView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        categories = Category.objects.all()
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)


class ProductPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


class ProductListView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, category_id):
        products = Product.objects.filter(category_id=category_id)
        paginator = ProductPagination()
        result_page = paginator.paginate_queryset(products, request)
        serializer = ProductSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)


class SearchPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class FullTextSearchView(APIView):
    """Full-text search using MySQL FULLTEXT search with error handling and validation"""
    permission_classes = [IsAuthenticated]
    
    MAX_QUERY_LENGTH = 200
    
    def validate_query(self, query):
        """Validate and sanitize search query"""
        errors = []
        
        if not query:
            errors.append("Search query is required")
        
        if query and len(query) > self.MAX_QUERY_LENGTH:
            errors.append(f"Search query exceeds maximum length of {self.MAX_QUERY_LENGTH} characters")
        
        if query and re.search(r'[<>{}\[\]\\|;]', query):
            errors.append("Search query contains invalid characters")
        
        return errors
    
    def get(self, request):
        query = request.GET.get('q', '').strip()
        category_id = request.GET.get('category', None)
        min_price = request.GET.get('min_price', None)
        max_price = request.GET.get('max_price', None)
        limit = request.GET.get('limit', 50)
        
        errors = self.validate_query(query)
        if errors:
            return Response({
                'error': '; '.join(errors),
                'query': query,
                'count': 0,
                'results': []
            }, status=400)
        
        try:
            limit = min(int(limit), 100)
            limit = max(limit, 1)
        except (ValueError, TypeError):
            limit = 50
        
        try:
            if min_price:
                min_price = float(min_price)
                if min_price < 0:
                    return Response({'error': 'min_price must be positive', 'count': 0, 'results': []}, status=400)
        except (ValueError, TypeError):
            return Response({'error': 'min_price must be valid number', 'count': 0, 'results': []}, status=400)
        
        try:
            if max_price:
                max_price = float(max_price)
                if max_price < 0:
                    return Response({'error': 'max_price must be positive', 'count': 0, 'results': []}, status=400)
        except (ValueError, TypeError):
            return Response({'error': 'max_price must be valid number', 'count': 0, 'results': []}, status=400)
        
        if category_id:
            try:
                category_id = int(category_id)
            except (ValueError, TypeError):
                return Response({'error': 'category must be integer', 'count': 0, 'results': []}, status=400)
        
        sql = """
            SELECT 
                p.id, p.p_name, p.desc, p.price, p.date,
                c.name as category_name, c.id as category_id,
                MATCH(p.p_name, p.desc) AGAINST(%s IN NATURAL LANGUAGE MODE) as relevance
            FROM products_product p
            JOIN products_category c ON p.category_id = c.id
            WHERE MATCH(p.p_name, p.desc) AGAINST(%s IN NATURAL LANGUAGE MODE)
        """
        
        params = [query, query]
        
        if category_id:
            sql += " AND p.category_id = %s"
            params.append(category_id)
        
        if min_price is not None:
            sql += " AND p.price >= %s"
            params.append(min_price)
        
        if max_price is not None:
            sql += " AND p.price <= %s"
            params.append(max_price)
        
        sql += f" ORDER BY relevance DESC LIMIT {limit}"
        
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql, params)
                columns = [col[0] for col in cursor.description]
                results = [dict(zip(columns, row)) for row in cursor.fetchall()]
        except OperationalError as e:
            return Response({'error': 'Database connection error', 'details': str(e), 'count': 0, 'results': []}, status=503)
        except ProgrammingError as e:
            return Response({'error': 'FULLTEXT index not set up', 'details': str(e), 'count': 0, 'results': [], 'help': 'Run: CREATE FULLTEXT INDEX idx_product_search ON products_product(p_name, desc);'}, status=500)
        except Exception as e:
            return Response({'error': 'Search error', 'details': str(e), 'count': 0, 'results': []}, status=500)
        
        for result in results:
            result['price'] = str(result['price'])
            result['relevance'] = float(result['relevance'])
        
        return Response({
            'query': query, 'count': len(results),
            'filters': {'category_id': category_id, 'min_price': min_price, 'max_price': max_price},
            'results': results
        })


class BooleanSearchView(APIView):
    """Advanced search with Boolean operators - FIXED for SQL injection"""
    permission_classes = [IsAuthenticated]
    
    MAX_QUERY_LENGTH = 200
    ALLOWED_PATTERN = re.compile(r'^[a-zA-Z0-9\s\+\-\"\*\<\>\(\)\~]+$')
    
    def validate_boolean_query(self, query):
        errors = []
        
        if not query:
            errors.append("Search query is required")
        
        if query and len(query) > self.MAX_QUERY_LENGTH:
            errors.append(f"Query exceeds {self.MAX_QUERY_LENGTH} chars")
        
        if query and not self.ALLOWED_PATTERN.match(query):
            errors.append("Invalid characters in query")
        
        if query and query.strip().startswith('*'):
            errors.append("Query cannot start with *")
        
        if query and re.search(r'[\+\-]{3,}', query):
            errors.append("Invalid boolean operator pattern")
        
        return errors
    
    def get(self, request):
        query = request.GET.get('q', '').strip()
        limit = request.GET.get('limit', 50)
        
        errors = self.validate_boolean_query(query)
        if errors:
            return Response({'error': '; '.join(errors), 'query': query, 'count': 0, 'results': []}, status=400)
        
        try:
            limit = min(int(limit), 100)
            limit = max(limit, 1)
        except (ValueError, TypeError):
            limit = 50
        
        sql = """
            SELECT 
                p.id, p.p_name, p.desc, p.price, p.date,
                c.name as category_name, c.id as category_id,
                MATCH(p.p_name, p.desc) AGAINST(%s IN BOOLEAN MODE) as relevance
            FROM products_product p
            JOIN products_category c ON p.category_id = c.id
            WHERE MATCH(p.p_name, p.desc) AGAINST(%s IN BOOLEAN MODE)
            ORDER BY relevance DESC LIMIT %s
        """
        
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql, [query, query, limit])
                columns = [col[0] for col in cursor.description]
                results = [dict(zip(columns, row)) for row in cursor.fetchall()]
        except OperationalError as e:
            return Response({'error': 'Database connection error', 'details': str(e), 'count': 0, 'results': []}, status=503)
        except ProgrammingError as e:
            return Response({'error': 'FULLTEXT index not set up', 'details': str(e), 'count': 0, 'results': []}, status=500)
        except Exception as e:
            return Response({'error': 'Search error', 'details': str(e), 'count': 0, 'results': []}, status=500)
        
        for result in results:
            result['price'] = str(result['price'])
            result['relevance'] = float(result['relevance'])
        
        return Response({
            'query': query, 'mode': 'boolean', 'count': len(results), 'results': results,
            'help': {'+word': 'Must contain', '-word': 'Must not', '"phrase"': 'Exact', 'example': '+laptop -gaming'}
        })


class ElasticSearchView(APIView):
    """Elasticsearch with smart natural language parsing"""
    permission_classes = [IsAuthenticated]

    def parse_price_from_query(self, query):
        """
        Extract price filters from natural language.

        Examples:
          "laptop under 50000"        → clean="laptop", max=50000
          "shoes above 500"           → clean="shoes", min=500
          "watch between 1000 and 5000" → clean="watch", min=1000, max=5000
        """
        min_price = None
        max_price = None
        clean_query = query.lower()

        # Pattern 3 first so "between X and Y" doesn't partially match patterns 1/2
        match = re.search(r'\bbetween\s+(\d+)\s+(?:and|to)\s+(\d+)', clean_query)
        if match:
            min_price = float(match.group(1))
            max_price = float(match.group(2))
            clean_query = re.sub(r'\bbetween\s+\d+\s+(?:and|to)\s+\d+', '', clean_query)

        # Pattern 1: under / below / less than / cheaper than / up to
        if max_price is None:
            match = re.search(r'\b(?:under|below|less than|cheaper than|up to)\s+(\d+)', clean_query)
            if match:
                max_price = float(match.group(1))
                clean_query = re.sub(r'\b(?:under|below|less than|cheaper than|up to)\s+\d+', '', clean_query)

        # Pattern 2: above / over / more than / greater than / at least
        if min_price is None:
            match = re.search(r'\b(?:above|over|more than|greater than|at least)\s+(\d+)', clean_query)
            if match:
                min_price = float(match.group(1))
                clean_query = re.sub(r'\b(?:above|over|more than|greater than|at least)\s+\d+', '', clean_query)

        # Pattern 4: ₹ symbol  e.g. ₹50000
        if max_price is None:
            match = re.search(r'₹\s*(\d+)', clean_query)
            if match:
                max_price = float(match.group(1))
                clean_query = re.sub(r'₹\s*\d+', '', clean_query)

        clean_query = ' '.join(clean_query.split()).strip()
        return clean_query, min_price, max_price

    def get(self, request):
        original_query = request.GET.get('q', '').strip()
        category_id    = request.GET.get('category', None)
        limit          = request.GET.get('limit', 100)

        if not original_query:
            return Response({
                'error': 'Search query is required',
                'query': '',
                'count': 0,
                'results': []
            }, status=400)

        # Parse natural-language price hints from the query string
        clean_query, parsed_min, parsed_max = self.parse_price_from_query(original_query)

        # Explicit URL params override anything parsed from the query text
        min_price_param = request.GET.get('min_price')
        max_price_param = request.GET.get('max_price')

        try:
            min_price = float(min_price_param) if min_price_param else parsed_min
        except (ValueError, TypeError):
            return Response({'error': 'min_price must be a valid number', 'count': 0, 'results': []}, status=400)

        try:
            max_price = float(max_price_param) if max_price_param else parsed_max
        except (ValueError, TypeError):
            return Response({'error': 'max_price must be a valid number', 'count': 0, 'results': []}, status=400)

        try:
            limit = min(int(limit), 100)
            limit = max(limit, 1)
        except (ValueError, TypeError):
            limit = 100

        # ── Build Elasticsearch query ──────────────────────────────────────────
        search = ProductDocument.search()

        # Multi-field fuzzy text search; p_name boosted 3×
        if clean_query:
            search = search.query(
                Q(
                    'multi_match',
                    query=clean_query,
                    fields=['p_name^3', 'desc', 'category_name'],
                    fuzziness='AUTO',
                )
            )

        # Hard price filters
        if min_price is not None:
            search = search.filter('range', price={'gte': min_price})

        if max_price is not None:
            search = search.filter('range', price={'lte': max_price})

        # Category filter
        if category_id:
            try:
                search = search.filter('term', category_id=int(category_id))
            except (ValueError, TypeError):
                return Response({'error': 'category must be an integer', 'count': 0, 'results': []}, status=400)

        # ── Execute ────────────────────────────────────────────────────────────
        try:
            response = search[:limit].execute()
        except Exception as e:
            return Response({
                'error': 'Elasticsearch error',
                'details': str(e),
                'count': 0,
                'results': []
            }, status=500)

        # ── Format results ─────────────────────────────────────────────────────
        results = []
        for hit in response:
            results.append({
                'id':            hit.meta.id,
                'p_name':        hit.p_name,
                'desc':          hit.desc,
                'price':         str(hit.price),
                'category_name': hit.category_name,
                'category_id':   hit.category_id,
                'score':         hit.meta.score,
            })

        total = response.hits.total.value if hasattr(response.hits.total, 'value') else len(results)

        return Response({
            'query':        original_query,
            'parsed_query': clean_query,
            'count':        len(results),
            'total':        total,
            'filters': {
                'category_id': category_id,
                'min_price':   min_price,
                'max_price':   max_price,
            },
            'results': results,
        })