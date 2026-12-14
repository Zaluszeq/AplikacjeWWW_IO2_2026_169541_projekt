from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .viewsets import ProductViewSet, ShoppingListViewSet, ShoppingListItemViewSet
from .cbv_views import ShoppingSummaryAPIView, UserRegisterView

app_name = 'shopping'

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'shopping-lists', ShoppingListViewSet, basename='shopping-list')
router.register(r'shopping-items', ShoppingListItemViewSet, basename='shopping-item')

urlpatterns = [
    path('', views.shopping_list, name='shopping-list'),
    path('api/v1/', include(router.urls)),
    path('api/v1/summary/', ShoppingSummaryAPIView.as_view(), name='api-summary'),
    path('api/register/', UserRegisterView.as_view(), name='api-register'),
]