from rest_framework import serializers
from .models import Category, Store, Product, ShoppingList, ShoppingListItem
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password

class CategorySerializer(serializers.ModelSerializer):
    products_count = serializers.IntegerField(source='products.count', read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'products_count']
        read_only_fields = ['id', 'products_count']


class StoreSerializer(serializers.ModelSerializer):
    products_count = serializers.IntegerField(source='products.count', read_only=True)

    class Meta:
        model = Store
        fields = ['id', 'name', 'slug', 'address', 'products_count']
        read_only_fields = ['id', 'products_count']


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source='category.name')

    stores_details = StoreSerializer(source='stores', many=True, read_only=True)
    store_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Store.objects.all(),
        source='stores',
        write_only=True,
        required=False
    )

    is_free = serializers.SerializerMethodField()
    stores_count = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'category', 'category_name',
            'stores_details', 'store_ids', 'unit', 'default_price',
            'stock', 'is_free', 'stores_count'
        ]
        read_only_fields = ['id']

    def get_is_free(self, obj) -> bool:
        return obj.default_price == 0

    def get_stores_count(self, obj) -> int:
        return obj.stores.count()

    def validate_name(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Nazwa produktu musi mieć co najmniej 2 znaki.")
        return value

    def validate_default_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Cena produktu nie może być ujemna.")
        return value

    def validate(self, attrs):
        name = attrs.get('name', getattr(self.instance, 'name', ''))
        price = attrs.get('default_price', getattr(self.instance, 'default_price', 0))
        unit = attrs.get('unit', getattr(self.instance, 'unit', ''))

        if any(word in name.lower() for word in ['darmow', 'bezpłatn', 'free']) and price > 0:
            raise serializers.ValidationError({
                'default_price': 'Produkt oznaczony jako darmowy nie może mieć ceny wyższej niż 0.00 PLN.'
            })

        if price > 0 and not unit.strip():
            raise serializers.ValidationError({
                'unit': 'Produkt płatny musi mieć określoną jednostkę (np. szt., kg, l).'
            })

        return attrs

class ProductListSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source='category.name')
    is_free = serializers.SerializerMethodField()
    stores_count = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['id', 'name', 'slug', 'category_name', 'unit', 'default_price', 'stock', 'is_free', 'stores_count']
        read_only_fields = ['id']

    def get_is_free(self, obj) -> bool:
        return obj.default_price == 0

    def get_stores_count(self, obj) -> int:
        return obj.stores.count()

class ShoppingListSerializer(serializers.ModelSerializer):
    items_count = serializers.IntegerField(source='items.count', read_only=True)

    class Meta:
        model = ShoppingList
        fields = ['id', 'name', 'created_at', 'items_count']
        read_only_fields = ['id', 'created_at', 'items_count']


class ShoppingListItemSerializer(serializers.ModelSerializer):
    shopping_list_name = serializers.ReadOnlyField(source='shopping_list.name')
    product_name = serializers.SerializerMethodField()

    class Meta:
        model = ShoppingListItem
        fields = [
            'id', 'shopping_list', 'shopping_list_name',
            'product', 'product_name', 'name', 'quantity', 'is_bought'
        ]
        read_only_fields = ['id', 'shopping_list_name', 'product_name']

    def get_product_name(self, obj) -> str:
        return obj.product.name if obj.product else None

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'password', 'password_confirm']

    def validate_email(self, value):
        if value and User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Użytkownik z tym adresem e-mail już istnieje.")
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password_confirm": "Podane hasła nie są identyczne."})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        return User.objects.create_user(**validated_data)

class CurrentUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id', 'username']