from django.contrib.auth.models import Group, User
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Licit, Mutargy


class MutargyListViewTests(TestCase):
    def setUp(self):
        self.targy = Mutargy.objects.create(
            megnevezes="Teszt festmény",
            tipus="festmény",
            indulo_ar=1000,
            arveres_ideje=timezone.now()
        )

    def test_lista_oldal_el_erni(self):
        response = self.client.get(reverse("mutargyak"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.targy.megnevezes)


class LicitalasPermissionTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.targy = Mutargy.objects.create(
            megnevezes="Próba tárgy",
            tipus="ékszer",
            indulo_ar=5000,
            arveres_ideje=timezone.now()
        )

    def test_anonimus_redirect(self):
        response = self.client.get(reverse("licitalas", args=[self.targy.id]))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)


class AuctionLifecycleTests(TestCase):
    def setUp(self):
        self.group = Group.objects.create(name="arverezok")
        self.arverező = User.objects.create_user(username="arverező", password="titok")
        self.arverező.groups.add(self.group)
        self.bidder = User.objects.create_user(username="licitelo", password="titok")
        self.targy = Mutargy.objects.create(
            megnevezes="Minta porcelán",
            tipus="porcelán",
            indulo_ar=10000,
            arveres_ideje=timezone.now()
        )
        self.client.force_login(self.arverező)

    def test_start_and_close_auction(self):
        start_url = reverse("start_auction", args=[self.targy.id])
        close_url = reverse("close_auction", args=[self.targy.id])

        response = self.client.post(start_url)
        self.assertEqual(response.status_code, 302)
        self.targy.refresh_from_db()
        self.assertTrue(self.targy.arveres_folyamatban)
        self.assertFalse(self.targy.lezarva)

        Licit.objects.create(targy=self.targy, felhasznalo=self.bidder, osszeg=20000)

        response = self.client.post(close_url)
        self.assertEqual(response.status_code, 302)
        self.targy.refresh_from_db()
        self.assertTrue(self.targy.lezarva)
        self.assertFalse(self.targy.arveres_folyamatban)
        self.assertEqual(self.targy.vevo, self.bidder)
        self.assertEqual(self.targy.leuto_ar, 20000)
