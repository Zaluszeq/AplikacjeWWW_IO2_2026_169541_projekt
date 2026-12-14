from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.utils import timezone
from django.db import transaction
from django.db.models import Q, Count, Sum, Avg, F, Value, DecimalField
from django.db.models.functions import Coalesce
from django_filters.rest_framework import DjangoFilterBackend
from .models import Product, ShoppingList, ShoppingListItem
from .serializers import ProductSerializer, ProductListSerializer, ShoppingListSerializer, ShoppingListItemSerializer
from .permissions import IsAdminOrReadOnly, IsOwnerOrReadOnly, IsListItemOwnerOrReadOnly
from .filters import ProductFilter
from .pagination import StandardResultsSetPagination
from drf_spectacular.utils import extend_schema, OpenApiResponse

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related('category').prefetch_related('stores').distinct()
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ProductFilter
    search_fields = ['name', 'slug']
    ordering_fields = ['name', 'default_price', 'stock']
    ordering = ['name']

    def get_serializer_class(self):
        if self.action in ['list', 'free_products']:
            return ProductListSerializer
        return ProductSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'free_products']:
            return [AllowAny()]
        if self.action == 'purchase':
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAdminOrReadOnly()]

    @action(detail=False, methods=['get'])
    def free_products(self, request):
        free = self.get_queryset().filter(default_price=0)
        serializer = self.get_serializer(free, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def duplicate(self, request, pk=None):
        product = self.get_object()
        new_product = Product.objects.create(
            name=f"{product.name} (Kopia)",
            slug=f"{product.slug}-kopia-{int(timezone.now().timestamp())}",
            category=product.category,
            unit=product.unit,
            default_price=product.default_price,
        )
        new_product.stores.set(product.stores.all())
        serializer = ProductSerializer(new_product)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @extend_schema(
        summary="Zakup produktu",
        description="Transakcyjnie zmniejsza stan magazynowy produktu o 1.",
        responses={
            200: OpenApiResponse(description="Kupiono"),
            409: OpenApiResponse(description="Brak produktu w magazynie"),
        },
    )

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def purchase(self, request, pk=None):
        with transaction.atomic():
            product = Product.objects.select_for_update().get(pk=pk)
            if product.stock <= 0:
                return Response(
                    {"error": "Brak produktu w magazynie."},
                    status=status.HTTP_409_CONFLICT
                )
            product.stock -= 1
            product.save(update_fields=['stock'])
        return Response(
            {"message": f"Kupiono 1 szt. produktu '{product.name}'.", "stock": product.stock},
            status=status.HTTP_200_OK
        )

class ShoppingListViewSet(viewsets.ModelViewSet):
    serializer_class = ShoppingListSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return ShoppingList.objects.none()
        user = self.request.user
        qs = ShoppingList.objects.prefetch_related('items')
        if user.is_staff:
            return qs.all()
        return qs.filter(Q(owner=user))

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @extend_schema(
        summary="Statystyki listy zakupów",
        description="Agregaty: liczba pozycji, kupione, łączna ilość i koszt.",
        responses={200: OpenApiResponse(description="Statystyki listy")},
    )

    @action(detail=True, methods=['get'])
    def list_stats(self, request, pk=None):
        shopping_list = self.get_object()
        stats = shopping_list.items.aggregate(
            total_items=Count('id'),
            bought_items=Count('id', filter=Q(is_bought=True)),
            total_quantity=Sum('quantity'),
            total_cost=Sum(
                F('quantity') * Coalesce(F('product__default_price'), Value(0)),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            ),
            avg_quantity=Avg('quantity'),
        )
        return Response({
            'list_id': shopping_list.id,
            'name': shopping_list.name,
            'total_items': stats['total_items'],
            'bought_items': stats['bought_items'],
            'total_quantity': stats['total_quantity'],
            'total_cost': stats['total_cost'],
            'avg_quantity': stats['avg_quantity'],
        }, status=status.HTTP_200_OK)

class ShoppingListItemViewSet(viewsets.ModelViewSet):
    serializer_class = ShoppingListItemSerializer
    permission_classes = [IsAuthenticated, IsListItemOwnerOrReadOnly]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return ShoppingListItem.objects.none()
        user = self.request.user
        qs = ShoppingListItem.objects.select_related('shopping_list', 'product')
        if user.is_staff:
            return qs.all()
        return qs.filter(Q(shopping_list__owner=user))

    @action(detail=True, methods=['post'])
    def toggle_bought(self, request, pk=None):
        item = self.get_object()
        item.is_bought = not item.is_bought
        item.save(update_fields=['is_bought'])
        serializer = self.get_serializer(item)
        return Response(serializer.data, status=status.HTTP_200_OK)