from django_elasticsearch_dsl import Document, fields
from django_elasticsearch_dsl.registries import registry
from .models import Product, Category


@registry.register_document
class ProductDocument(Document):
    category_name = fields.TextField()
    category_id   = fields.IntegerField()

    class Index:
        name = 'products'
        settings = {
            'number_of_shards': 1,
            'number_of_replicas': 0,
        }

    class Django:
        model  = Product
        fields = ['id', 'p_name', 'desc', 'price', 'date']

    def prepare_category_name(self, instance):
        return instance.category.name

    def prepare_category_id(self, instance):
        return instance.category.id