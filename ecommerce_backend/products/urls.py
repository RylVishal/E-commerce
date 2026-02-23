from django.urls import path
from .views import (
    CategoryListView, 
    ProductListView,
    FullTextSearchView,
    BooleanSearchView,
    ElasticSearchView
)

urlpatterns = [
    path('categories/', CategoryListView.as_view(), name='categories'),
    path('products/<int:category_id>/', ProductListView.as_view(), name='products'),
    path('search/fulltext/', FullTextSearchView.as_view(), name='fulltext-search'),
    path('search/boolean/', BooleanSearchView.as_view(), name='boolean-search'),
    path('search/elastic/', ElasticSearchView.as_view()),
]