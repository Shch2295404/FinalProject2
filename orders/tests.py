from django.test import TestCase, Client
from django.urls import reverse
from decimal import Decimal
from users.models import CustomUser, Address
from orders.models import Product, ProductCategory, Cart, CartItem, Order, OrderProduct


class CartTestCase(TestCase):
    """Тесты для корзины"""

    def setUp(self):
        self.client = Client()
        self.category = ProductCategory.objects.create(
            name='Букеты',
            description='Букеты цветов'
        )
        self.product = Product.objects.create(
            name='Розы',
            price=Decimal('1500.00'),
            category=self.category,
            image='products/test.jpg'
        )
        self.user = CustomUser.objects.create_user(
            username='testuser',
            password='testpass123'
        )

    def test_create_cart_for_guest(self):
        """Тест создания корзины для гостя"""
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)

        session_key = self.client.session.session_key
        cart = Cart.objects.filter(session_key=session_key).first()
        self.assertIsNotNone(cart)

    def test_create_cart_for_user(self):
        """Тест создания корзины для авторизованного пользователя"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)

        cart = Cart.objects.filter(user=self.user).first()
        self.assertIsNotNone(cart)

    def test_add_product_to_cart(self):
        """Тест добавления товара в корзину"""
        self.client.login(username='testuser', password='testpass123')

        response = self.client.get(reverse('add_to_cart', args=[self.product.id]))
        self.assertEqual(response.status_code, 302)

        cart = Cart.objects.get(user=self.user)
        cart_item = CartItem.objects.get(cart=cart, product=self.product)
        self.assertEqual(cart_item.quantity, 1)

    def test_add_product_to_cart_increases_quantity(self):
        """Тест увеличения количества товара при повторном добавлении"""
        self.client.login(username='testuser', password='testpass123')

        self.client.get(reverse('add_to_cart', args=[self.product.id]))
        self.client.get(reverse('add_to_cart', args=[self.product.id]))

        cart = Cart.objects.get(user=self.user)
        cart_item = CartItem.objects.get(cart=cart, product=self.product)
        self.assertEqual(cart_item.quantity, 2)

    def test_remove_product_from_cart(self):
        """Тест удаления товара из корзины"""
        self.client.login(username='testuser', password='testpass123')

        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=1)

        response = self.client.get(reverse('remove_from_cart', args=[self.product.id]))
        self.assertEqual(response.status_code, 302)

        self.assertFalse(CartItem.objects.filter(cart=cart, product=self.product).exists())


class OrderTestCase(TestCase):
    """Тесты для заказов"""

    def setUp(self):
        self.client = Client()
        self.category = ProductCategory.objects.create(
            name='Букеты',
            description='Букеты цветов'
        )
        self.product = Product.objects.create(
            name='Розы',
            price=Decimal('1500.00'),
            category=self.category,
            image='products/test.jpg'
        )
        self.user = CustomUser.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.address = Address.objects.create(
            user=self.user,
            street='Тверская',
            city='Москва',
            state='Московская область',
            postal_code='123456',
            house='1',
            flat='10',
            is_default=True
        )

    def test_checkout_creates_order(self):
        """Тест оформления заказа"""
        self.client.login(username='testuser', password='testpass123')

        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=2)

        response = self.client.post(reverse('checkout'), {
            'delivery_address': self.address.id
        })

        self.assertEqual(response.status_code, 302)

        order = Order.objects.filter(user=self.user).first()
        self.assertIsNotNone(order)
        self.assertEqual(order.status, 'P')
        self.assertEqual(order.delivery_address, self.address)

    def test_order_contains_products(self):
        """Тест наличия товаров в заказе"""
        self.client.login(username='testuser', password='testpass123')

        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=3)

        self.client.post(reverse('checkout'), {
            'delivery_address': self.address.id
        })

        order = Order.objects.get(user=self.user)
        order_product = OrderProduct.objects.get(order=order, product=self.product)
        self.assertEqual(order_product.quantity, 3)

    def test_cart_cleared_after_checkout(self):
        """Тест очистки корзины после оформления заказа"""
        self.client.login(username='testuser', password='testpass123')

        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=1)

        self.client.post(reverse('checkout'), {
            'delivery_address': self.address.id
        })

        self.assertEqual(cart.items.count(), 0)

    def test_cancel_order(self):
        """Тест отмены заказа"""
        self.client.login(username='testuser', password='testpass123')

        order = Order.objects.create(user=self.user, status='P')
        OrderProduct.objects.create(order=order, product=self.product, quantity=1)

        response = self.client.get(reverse('cancel_order', args=[order.id]))
        self.assertEqual(response.status_code, 302)

        order.refresh_from_db()
        self.assertEqual(order.status, 'X')

    def test_cannot_cancel_completed_order(self):
        """Тест невозможности отмены завершенного заказа"""
        self.client.login(username='testuser', password='testpass123')

        order = Order.objects.create(user=self.user, status='C')
        OrderProduct.objects.create(order=order, product=self.product, quantity=1)

        self.client.get(reverse('cancel_order', args=[order.id]))

        order.refresh_from_db()
        self.assertEqual(order.status, 'C')
