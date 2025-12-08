from django.db import models
from django.core.validators import MinValueValidator

class Mutargy(models.Model):
    MEGNEVEZES_TIPUSOK = [
        ('festmény', 'Festmény'),
        ('ékszer', 'Ékszer'),
        ('porcelán', 'Porcelán'),
    ]

    tipus = models.CharField(max_length=20, choices=MEGNEVEZES_TIPUSOK)
    megnevezes = models.CharField(max_length=200)
    indulo_ar =models.IntegerField(
        validators=[MinValueValidator(1)]  # Nem lehet 0 vagy kevesebb
    )
    arveres_ideje = models.DateTimeField()
    kep = models.ImageField(upload_to='mutargyak/', blank=True, null=True)

    def __str__(self):
        return f"{self.megnevezes} ({self.tipus})"

class Velemeny(models.Model):
    nev = models.CharField(max_length=100)
    email = models.EmailField()
    uzenet = models.TextField()
    kuldve = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nev} - {self.kuldve.strftime('%Y-%m-%d')}"

class Munkatars(models.Model):
    nev = models.CharField(max_length=100)
    beosztas = models.CharField(max_length=100)
    kep = models.ImageField(upload_to='munkatarsak/', blank=True, null=True)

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

    # ÚJ MEZŐ
    legmagasabb_licit = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.megnevezes} ({self.tipus})"
