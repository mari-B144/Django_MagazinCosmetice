from django.core.management.base import BaseCommand

from aplicatie_exemplu.models import Departament, TipMesaj

DEPARTAMENTE = [
    ("Relații clienți", "Răspunde întrebărilor și reclamațiilor clienților."),
    ("Comenzi", "Se ocupă de comenzi, livrări și retururi."),
    ("Calitate (QA)", "Verifică calitatea produselor și analizează recenziile."),
    ("Administrație", "Probleme generale, parteneriate și cereri oficiale."),
    ("Angajări", "Cereri legate de locuri de muncă și colaborări."),
    ("Programări", "Programări pentru consultații și evenimente."),
]

# tip de mesaj -> (zile minime de asteptare, departamentele care il pot primi)
# seturile se intersecteaza, dar nu sunt identice
TIPURI = {
    "reclamatie": (2, ["Relații clienți", "Comenzi", "Calitate (QA)"]),
    "intrebare": (2, ["Relații clienți", "Comenzi"]),
    "review": (4, ["Calitate (QA)", "Administrație"]),
    "cerere": (4, ["Angajări", "Administrație", "Comenzi"]),
    "programare": (2, ["Programări", "Relații clienți"]),
}


class Command(BaseCommand):
    help = "Adauga departamentele si tipurile de mesaje (cu legaturile dintre ele). Se poate rula de mai multe ori."

    def handle(self, *args, **optiuni):
        for nume, descriere in DEPARTAMENTE:
            Departament.objects.get_or_create(nume_departament=nume, defaults={"descriere": descriere})

        for nume, (zile, departamente) in TIPURI.items():
            tip, _ = TipMesaj.objects.get_or_create(nume_tip=nume, defaults={"zile_min_asteptare": zile})
            tip.departamente.set(Departament.objects.filter(nume_departament__in=departamente))

        self.stdout.write(self.style.SUCCESS(
            f"{Departament.objects.count()} departamente si {TipMesaj.objects.count()} tipuri de mesaje in baza de date."
        ))
