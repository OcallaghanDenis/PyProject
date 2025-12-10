import random
from .models import Velemeny

def random_velemeny(request):
    velemenyek = list(Velemeny.objects.all())
    if not velemenyek:
        return {"random_velemeny": None}
    return {"random_velemeny": random.choice(velemenyek)}
