from django.db import models
from django.contrib.auth.models import User

class Mutargy(models.Model):
    MEGNEVEZES_TIPUSOK = [
        ('festmény', 'Festmény'),
        ('ékszer', 'Ékszer'),
        ('porcelán', 'Porcelán'),
    ]

    tipus = models.CharField(max_length=20, choices=MEGNEVEZES_TIPUSOK)
    megnevezes = models.CharField(max_length=200)
    indulo_ar = models.IntegerField()
    arveres_ideje = models.DateTimeField()
    kep = models.ImageField(upload_to='mutargyak/', blank=True, null=True)
    legmagasabb_licit = models.IntegerField(default=0)
    arveres_folyamatban = models.BooleanField(default=False)
    lezarva = models.BooleanField(default=False)
    vevo = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='megvasarolt_targyak'
    )
    leuto_ar = models.IntegerField(null=True, blank=True)
    kiemelt = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.megnevezes} ({self.tipus})"


class Licit(models.Model):
    targy = models.ForeignKey(Mutargy, on_delete=models.CASCADE, related_name="licitek")
    felhasznalo = models.ForeignKey(User, on_delete=models.CASCADE)
    osszeg = models.IntegerField()
    idopont = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.felhasznalo.username} – {self.osszeg} Ft"


class Velemeny(models.Model):
    nev = models.CharField(max_length=100)
    email = models.EmailField()
    uzenet = models.TextField()
    csillag = models.IntegerField(default=5)
    kuldve = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nev} ({self.csillag}⭐)"

class Munkatars(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    nev = models.CharField(max_length=100)
    beosztas = models.CharField(max_length=100)
    kep = models.ImageField(upload_to='munkatarsak/', blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
