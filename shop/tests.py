from django.test import TestCase, Client
from django.urls import reverse
from .models import Product

class ShopViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.product = Product.objects.create(
            name="Poulet Test",
            description="Un bon poulet",
            base_price=15.99
        )

    def test_home_page(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Poulet Test")

    def test_add_to_cart(self):
        response = self.client.post(reverse('add_to_cart'), {
            'product_id': self.product.id,
            'quantity': 2
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn('cart', self.client.session)