from django.contrib.postgres.fields import ArrayField
from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Categorie(models.Model):
    class Meta:
        ordering = ["nume_categorie"]
        verbose_name_plural = "Categorii"
    nume_categorie = models.CharField(
        max_length=100,
        unique=True,
        error_messages={"unique": "exista deja o categorie cu acest nume"},
    )
    descriere = models.TextField(null=True, blank=True)
    tip_categorie = models.SlugField(
        max_length=50,
        help_text="scris cu litere mici si cratima in loc de spatiu, de exemplu: ingrijire-ten",
    )
    # culoarea si iconul se vad in afisajul produselor, ca sa recunosti categoria fara sa citesti textul
    culoare = models.CharField(
        max_length=7,
        default="#B9BCB6",
        validators=[RegexValidator(r"^#[0-9A-Fa-f]{6}$", "scrie culoarea in format hex, de exemplu #C8A97E")],
        help_text="culoare in format hex, de exemplu #C8A97E",
    )
    icon = models.CharField(
        max_length=60,
        blank=True,
        help_text="clasele FontAwesome ale iconului, de exemplu: fa-solid fa-droplet",
    )

    def __str__(self):
        return self.nume_categorie


class Eveniment(models.Model):
    class Meta:
        ordering = ["-data_inceput"]
        verbose_name_plural = "Evenimente"
        indexes = [
            models.Index(fields=["data_inceput"], name="eveniment_inceput_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(data_sfarsit__gt=models.F("data_inceput")),
                name="eveniment_sfarsit_dupa_inceput",
                violation_error_message="data de sfarsit trebuie sa fie dupa data de inceput",
            ),
        ]
    nume_eveniment = models.CharField(
        max_length=100,
        unique=True,
        error_messages={"unique": "exista deja un eveniment cu acest nume"},
    )
    data_inceput = models.DateTimeField()
    data_sfarsit = models.DateTimeField()

    def __str__(self):
        return f"{self.nume_eveniment} ({self.data_inceput:%d.%m.%Y})"


class Brand(models.Model):
    nume_brand = models.CharField(
        max_length=100,
        unique=True,
        default="Brand Generic",
        error_messages={
            "unique": "exista deja un brand cu acest nume",
            "blank": "numele brandului nu poate fi gol",
            "max_length": "numele brandului are maxim 100 de caractere",
        },
    )
    class CategorieCumparator(models.TextChoices):
        FEMEI = "femei", "femei"
        BARBATI = "barbati", "barbati"
        UNISEX = "unisex", "unisex"

    class Meta:
        verbose_name_plural = "Branduri"

    categorie_cumparator = models.CharField(
        max_length=20,
        choices=CategorieCumparator.choices,
        default=CategorieCumparator.UNISEX,
        help_text="tipul de clienti carora li se adreseaza brandul",
        error_messages={"invalid_choice": "alege una dintre categoriile din lista"},
    )
    descriere = models.TextField()
    sigla = models.ImageField(upload_to="branduri/", null=True, blank=True)

    def __str__(self):
        return self.nume_brand


class Contract(models.Model):
    class Meta:
        verbose_name_plural = "Contracte"
        indexes = [
            models.Index(fields=["end_date"], name="contract_sfarsit_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end_date__isnull=True) | models.Q(end_date__gt=models.F("begin_date")),
                name="contract_sfarsit_dupa_inceput",
                violation_error_message="data de final trebuie sa fie dupa data de inceput",
            ),
        ]

    #un brand are mai multe contracte, un contract apartine unui singur brand (one-to-many)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE)

    begin_date = models.DateTimeField(default=timezone.now)

    end_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="lasa gol daca contractul nu are inca o data de final",
    )

    def __str__(self):
        return f"contract {self.pk} - {self.brand}"


class Produs(models.Model):
    class TipImpachetare(models.TextChoices):
        TUB = "tub", "tub"
        FLACON = "flacon", "flacon"
        BORCAN = "borcan", "borcan"
        CUTIE = "cutie", "cutie"

    class Meta:
        ordering = ["nume_produs"]
        verbose_name_plural = "Produse"
        #filtrez des dupa pret si dupa tipul de impachetare
        indexes = [
            models.Index(fields=["pret"], name="produs_pret_idx"),
            models.Index(fields=["tip_impachetare"], name="produs_impachetare_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pret__gt=0),# pretul trebuie sa fie mai mare ca 0
                name="produs_pret_pozitiv",
                violation_error_message="pretul trebuie sa fie mai mare decat 0",
            ),
            models.CheckConstraint(
                condition=models.Q(gramaj__gt=0),# gramajul trebuie sa fie mai mare ca 0
                name="produs_gramaj_pozitiv",
                violation_error_message="gramajul trebuie sa fie mai mare decat 0",
            ),
            models.CheckConstraint(
                condition=~(models.Q(este_noutate=True) & models.Q(este_bestseller=True)),
                name="produs_noutate_sau_bestseller",
                violation_error_message="un produs nu poate fi si noutate, si bestseller",
            ),
        ]

    nume_produs = models.CharField(
        max_length=100,
        unique=True,
        error_messages={
            "unique": "exista deja un produs cu acest nume",
            "blank": "numele produsului nu poate fi gol",
            "max_length": "numele produsului are maxim 100 de caractere",
        },
    )
    pret = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        error_messages={
            "invalid": "scrie un numar valid, de exemplu 49.90",
            "max_digits": "pretul nu poate avea mai mult de 8 cifre",
            "max_decimal_places": "pretul poate avea maxim 2 zecimale",
        },
    )

    tip_impachetare = models.CharField(
        max_length=20,
        choices=TipImpachetare.choices,
        default=TipImpachetare.TUB,
    )
    gramaj = models.PositiveIntegerField(
        help_text="greutatea produsului in grame",
        error_messages={"invalid": "gramajul trebuie sa fie un numar intreg"},
    )
    stoc_disponibil = models.PositiveIntegerField(
        default=0,
        help_text="numarul de bucati care se pot vinde acum",
        error_messages={"invalid": "stocul trebuie sa fie un numar intreg"},
    )
    ingrediente = models.TextField(
        null=True,
        blank=True,
        help_text="ingredientele scrise separat prin virgula",
    )
    descriere = models.TextField(null=True, blank=True)
    este_activ = models.BooleanField(
        default=True,
        help_text="debifeaza daca produsul nu mai trebuie afisat in magazin",
    )
    este_noutate = models.BooleanField(
        default=False,
        help_text="bifeaza pentru produsele lansate recent",
    )
    este_bestseller = models.BooleanField(default=False)

    imagine = models.ImageField(upload_to="produse/", null=True, blank=True)
    #cuvinte cheie: in admin se scriu separate prin virgula
    taguri = ArrayField(
        models.CharField(max_length=30),
        default=list,
        blank=True,
        help_text="cuvinte cheie separate prin virgula, scrise cu litere mici, de exemplu: hidratare,serum,anti-aging",
    )
    #un brand are mai multe produse, un produs are un singur brand (one-to-many)
    #protect = nu pot sterge un brand cat timp mai are produse
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT)

    #many-to-many (un produs poate fi in mai multe categorii si invers)
    categorii = models.ManyToManyField(Categorie, blank=True)

    #many-to-many (un eveniment promoveaza mai multe produse si invers)
    evenimente = models.ManyToManyField(Eveniment, blank=True)

    def __str__(self):
        return self.nume_produs

    def get_absolute_url(self):
        return reverse("produs", args=[self.pk])

    @property
    def stoc_limitat(self):
        #sub STOC_MIN (din settings.py) produsul e in stoc limitat
        from django.conf import settings
        return self.stoc_disponibil < settings.STOC_MIN


class SpecificatieProdus(models.Model):
    class Meta:
        verbose_name = "Specificatie produs"
        verbose_name_plural = "Specificatii produse"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(factor_protectie__isnull=True) | models.Q(factor_protectie__lte=100), #factorul de protectie nu poate depasi 100
                name="specificatie_factor_maxim_100",
                violation_error_message="factorul de protectie trebuie sa fie intre 0 si 100",
            ),
        ]

    #un produs are mai multe specificatii, o specificatie apartine unui singur produs (one-to-many)
    produs = models.ForeignKey(Produs, on_delete=models.CASCADE)

    factor_protectie = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="factorul spf, de la 0 la 100; lasa gol daca produsul nu are protectie solara",
    )

    nuanta = models.CharField(
        max_length=50,
        default="universala",
        blank=True,
        help_text="nuanta produsului, de exemplu: bej deschis; poate fi lasata goala",
    )
    def __str__(self):
        return f"{self.produs} - {self.nuanta}"


#---------- laborator 5, task 3: departamente si tipuri de mesaje ----------
class Departament(models.Model):
    class Meta:
        ordering = ["nume_departament"]
        verbose_name_plural = "Departamente"

    nume_departament = models.CharField(
        max_length=100,
        unique=True,
        error_messages={"unique": "exista deja un departament cu acest nume"},
    )
    descriere = models.TextField(null=True, blank=True)
    #in laboratorul 6 se adauga aici si seful departamentului (ForeignKey spre Angajat, null=True)

    def __str__(self):
        return self.nume_departament


class TipMesaj(models.Model):
    class Meta:
        ordering = ["nume_tip"]
        verbose_name = "Tip de mesaj"
        verbose_name_plural = "Tipuri de mesaje"

    nume_tip = models.CharField(
        max_length=50,
        unique=True,
        error_messages={"unique": "exista deja un tip de mesaj cu acest nume"},
    )
    zile_min_asteptare = models.PositiveIntegerField(
        help_text="numarul minim de zile de asteptare pe care il poate alege utilizatorul pentru acest tip de mesaj",
    )
    #many-to-many: un tip de mesaj poate ajunge la mai multe departamente si un departament primeste mai multe tipuri
    #(Django creeaza singur tabelul de legatura dintre ele)
    departamente = models.ManyToManyField(Departament, blank=True, related_name="tipuri_mesaje")

    def __str__(self):
        return self.nume_tip
