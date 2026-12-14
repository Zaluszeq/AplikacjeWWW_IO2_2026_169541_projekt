from django.contrib import admin
from .models import Category, Store, Product, ShoppingList, ShoppingListItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'products_count')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

    @admin.display(description="Liczba produktów")
    def products_count(self, obj):
        return obj.products.count()


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'address', 'products_count')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

    @admin.display(description="Liczba produktów")
    def products_count(self, obj):
        return obj.products.count()


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'unit', 'default_price')
    list_filter = ('category', 'stores')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ('stores',)


@admin.register(ShoppingList)
class ShoppingListAdmin(admin.ModelAdmin):
    list_display = ('name', 'items_count', 'created_at')
    search_fields = ('name',)

    @admin.display(description="Liczba pozycji")
    def items_count(self, obj):
        return obj.items.count()


@admin.register(ShoppingListItem)
class ShoppingListItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'shopping_list', 'product', 'quantity', 'is_bought')
    list_filter = ('is_bought', 'shopping_list')
    search_fields = ('name',)
    list_editable = ('is_bought', 'quantity')