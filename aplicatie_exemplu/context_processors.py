from .models import Categorie


def categorii_meniu(request):
    """Categoriile din meniu se citesc din baza de date (se actualizeaza singure).
    Apar doar categoriile care au cel putin un produs activ."""
    return {
        "categorii_meniu": Categorie.objects.filter(produs__este_activ=True).distinct(),
    }
