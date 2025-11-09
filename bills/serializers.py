from rest_framework import serializers
from .models import Bill, Product

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'price']


class BillSerializer(serializers.ModelSerializer):
    products = ProductSerializer(many=True)

    class Meta:
        model = Bill
        fields = ['id', 'bill_number', 'total', 'products']

    def create(self, validated_data):
        products_data = validated_data.pop('products', [])
        bill = Bill.objects.create(**validated_data)  # 'total' already inside validated_data

        # Create related product entries
        for product_data in products_data:
            Product.objects.create(bill=bill, **product_data)

        # Recalculate total from products (optional)
        total = sum(p['price'] for p in products_data)
        bill.total = total
        bill.save()

        return bill


    def update(self, instance, validated_data):
        products_data = validated_data.pop('products', None)
        instance.bill_number = validated_data.get('bill_number', instance.bill_number)
        instance.save()

        if products_data is not None:
            instance.products.all().delete()
            total = 0
            for product_data in products_data:
                Product.objects.create(bill=instance, **product_data)
                total += product_data['price']
            instance.total = total
            instance.save()

        return instance
