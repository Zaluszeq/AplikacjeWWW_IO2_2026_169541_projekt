from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, serializers
from django.db.models import Avg
from drf_spectacular.utils import extend_schema, inline_serializer
from .models import Category, Store, Product, ShoppingList, ShoppingListItem
from django.contrib.auth.models import User
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from .serializers import UserRegistrationSerializer, CurrentUserSerializer

@extend_schema(
    responses={
        200: inline_serializer(
            name='ShoppingSummary',
            fields={
                'products_count': serializers.IntegerField(),
                'free_products_count': serializers.IntegerField(),
                'categories_count': serializers.IntegerField(),
                'stores_count': serializers.IntegerField(),
                'shopping_lists_count': serializers.IntegerField(),
                'shopping_items_count': serializers.IntegerField(),
                'average_product_price': serializers.FloatField(),
            },
        )
    }
)
class ShoppingSummaryAPIView(APIView):
    def get(self, request):
        avg_price = Product.objects.aggregate(avg=Avg('default_price'))['avg']
        average = round(float(avg_price), 2) if avg_price is not None else 0.0

        return Response({
            'products_count': Product.objects.count(),
            'free_products_count': Product.objects.filter(default_price=0).count(),
            'categories_count': Category.objects.count(),
            'stores_count': Store.objects.count(),
            'shopping_lists_count': ShoppingList.objects.count(),
            'shopping_items_count': ShoppingListItem.objects.count(),
            'average_product_price': average,
        }, status=status.HTTP_200_OK)

class UserRegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]

class CurrentUserProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = CurrentUserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user