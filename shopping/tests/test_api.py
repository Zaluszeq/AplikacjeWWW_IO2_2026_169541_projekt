from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from shopping.models import Category, Product, ShoppingList


class ShoppingAPITestCase(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(username='admin', password='AdminPass123!')
        self.user = User.objects.create_user(username='adam', password='SilneHaslo123!')
        self.other = User.objects.create_user(username='ewa', password='SilneHaslo123!')

        self.category = Category.objects.create(name='Nabiał', slug='nabial')
        self.product = Product.objects.create(
            name='Mleko', slug='mleko', category=self.category,
            default_price=3.50, stock=5
        )
        self.list = ShoppingList.objects.create(owner=self.user, name='Lista Adama')
        self.other_list = ShoppingList.objects.create(owner=self.other, name='Lista Ewy')

    def test_create_product_requires_auth(self):
        response = self.client.post(
            '/api/v1/products/',
            {'name': 'X', 'slug': 'x', 'category': self.category.id},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_product_non_admin_forbidden(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            '/api/v1/products/',
            {'name': 'X', 'slug': 'x', 'category': self.category.id},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_list_isolation_404(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f'/api/v1/shopping-lists/{self.other_list.id}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_product_validation_400(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            '/api/v1/products/',
            {'name': 'A', 'slug': 'x', 'category': self.category.id},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_purchase_decrements_stock(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(f'/api/v1/products/{self.product.id}/purchase/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 4)

    def test_purchase_out_of_stock_409(self):
        self.product.stock = 0
        self.product.save()
        self.client.force_authenticate(user=self.user)
        response = self.client.post(f'/api/v1/products/{self.product.id}/purchase/')
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)

    def test_create_shopping_list_201(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            '/api/v1/shopping-lists/',
            {'name': 'Nowa lista'},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ShoppingList.objects.get(name='Nowa lista').owner, self.user)

    def test_filter_products_by_price_range(self):
        Product.objects.create(
            name='Drogie', slug='drogie', category=self.category,
            default_price=100.00, stock=5
        )
        Product.objects.create(
            name='Tanie', slug='tanie', category=self.category,
            default_price=1.00, stock=5
        )
        response = self.client.get(
            '/api/v1/products/',
            {'min_price': 50, 'max_price': 150}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        names = [p['name'] for p in response.data['results']]
        self.assertIn('Drogie', names)
        self.assertNotIn('Tanie', names)
        self.assertNotIn('Mleko', names)