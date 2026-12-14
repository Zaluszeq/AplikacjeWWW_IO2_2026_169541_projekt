from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Nazwa kategorii")
    slug = models.SlugField(max_length=120, unique=True, verbose_name="Slug (URL)")

    class Meta:
        verbose_name = "Kategoria"
        verbose_name_plural = "Kategorie"
        ordering = ['name']

    def __str__(self):
        return self.name


class Store(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Nazwa sklepu")
    slug = models.SlugField(max_length=120, unique=True, verbose_name="Slug (URL)")
    address = models.CharField(max_length=255, blank=True, verbose_name="Adres")

    class Meta:
        verbose_name = "Sklep"
        verbose_name_plural = "Sklepy"
        ordering = ['name']

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name="Nazwa produktu")
    slug = models.SlugField(max_length=220, unique=True, verbose_name="Slug (URL)")
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="products",
        verbose_name="Kategoria"
    )
    stores = models.ManyToManyField(
        Store,
        related_name="products",
        blank=True,
        verbose_name="Sklepy"
    )
    unit = models.CharField(max_length=20, blank=True, verbose_name="Jednostka")
    default_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0)],
        verbose_name="Cena domyślna (PLN)"
    )
    stock = models.PositiveIntegerField(default=0, verbose_name="Stan magazynowy")

    class Meta:
        verbose_name = "Produkt"
        verbose_name_plural = "Produkty"
        ordering = ['name']

    def __str__(self):
        return self.name


class ShoppingList(models.Model):
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="shopping_lists",
        verbose_name="Właściciel"
    )
    name = models.CharField(max_length=100, verbose_name="Nazwa listy")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Data utworzenia")

    class Meta:
        verbose_name = "Lista zakupów"
        verbose_name_plural = "Listy zakupów"
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class ShoppingListItem(models.Model):
    shopping_list = models.ForeignKey(
        ShoppingList,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Lista zakupów"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="items",
        verbose_name="Produkt"
    )
    name = models.CharField(max_length=200, verbose_name="Nazwa produktu")
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)], verbose_name="Ilość")
    is_bought = models.BooleanField(default=False, verbose_name="Kupione")

    class Meta:
        verbose_name = "Pozycja listy"
        verbose_name_plural = "Pozycje list"
        ordering = ['is_bought', 'name']
        constraints = [
            models.UniqueConstraint(
                fields=['shopping_list', 'product'],
                name='unique_shopping_list_product'
            )
        ]

    def __str__(self):
        return f"{self.name} (x{self.quantity})"