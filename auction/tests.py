# Create your tests here.
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Mutargy, Licit
from django.utils import timezone


class MutargyModelTest(TestCase):
    def test_licit_emeles(self):
        """Teszt: a legmagasabb licit helyesen frissül"""

        targy = Mutargy.objects.create(
            megnevezes="Festmény 1",
            tipus="festmény",
            indulo_ar=1000,
            arveres_ideje=timezone.now()
        )

        # nincs licit még
        self.assertEqual(targy.legmagasabb_licit, 0)

        # licit érkezik
        targy.legmagasabb_licit = 2000
        targy.save()

        targy.refresh_from_db()
        self.assertEqual(targy.legmagasabb_licit, 2000)


class MutargyakViewTest(TestCase):
    def test_mutargyak_page_loads(self):
        """Teszt: a műtárgyak oldal visszaad-e 200-as választ"""

        response = self.client.get(reverse('mutargyak'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'auction/mutargyak.html')


class LicitPermissionTest(TestCase):
    def setUp(self):
        self.client = Client()

        # Tárgy létrehozása
        self.targy = Mutargy.objects.create(
            megnevezes="Próba ékszer",
            tipus="ékszer",
            indulo_ar=5000,
            arveres_ideje=timezone.now()
        )

    def test_licit_requires_login(self):
        """Teszt: csak bejelentkezett felhasználó licitálhat"""

        response = self.client.get(reverse('licit', args=[self.targy.id]))

        # A nem bejelentkezett felhasználót átirányítja a login oldalra
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login', response.url)

    def test_logged_in_user_can_access_licit_page(self):
        """Teszt: bejelentkezett felhasználó eléri a licit oldalt"""

        user = User.objects.create_user(username='teszt', password='12345')
        self.client.login(username='teszt', password='12345')

        response = self.client.get(reverse('licit', args=[self.targy.id]))
        self.assertEqual(response.status_code, 200)
