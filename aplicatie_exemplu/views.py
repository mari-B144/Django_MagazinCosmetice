import datetime
import random
from collections import Counter
from django.conf import settings
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse

from .models import Categorie, Produs
from django.core.mail import send_mail

def trimite_email():
    send_mail(
        subject='Salutare!',
        message='Salut. Ce mai faci?',
        from_email=settings.DEFAULT_FROM_EMAIL,  # <-- Această linie este obligatorie
        recipient_list=['cireasa.django@gmail.com'],
        html_message='<h1>Salut</h1><p>Ce mai faci?</p>',
        fail_silently=False,
    )
    
def index(request):
    
    #trimite_email()
    return render(request, 'aplicatie_exemplu/index.html')
    #return HttpResponse(f"""<html><body><h1>Magazin de cosmetice</h1><p>Acesta este un magazin online de unde se pot achizitiona produse cosmetice si de ingrijire personala. Exista o selectie vasta de produse organizate pe categorii sau in functie de brand.</p></body></html>""")

def autentificare(request):
    return render(request, 'aplicatie_exemplu/login.html')

def cos(request):
    return render(request, 'aplicatie_exemplu/cos.html')


#valorile parametrului ?col= si campul din baza de date dupa care se sorteaza
COLOANE_SORTARE = {
    "nume": "nume_produs",
    "pret": "pret",
    "gramaj": "gramaj",
    "stoc": "stoc_disponibil",
    "brand": "brand__nume_brand",
}

OPTIUNI_SORTARE = [
    ("nume", "a", "Nume, A–Z"),
    ("nume", "d", "Nume, Z–A"),
    ("pret", "a", "Preț crescător"),
    ("pret", "d", "Preț descrescător"),
    ("gramaj", "a", "Gramaj crescător"),
    ("gramaj", "d", "Gramaj descrescător"),
    ("stoc", "a", "Stoc crescător"),
    ("stoc", "d", "Stoc descrescător"),
    ("brand", "a", "Brand, A–Z"),
    ("brand", "d", "Brand, Z–A"),
]


def _eroare(request, mesaj):
    return render(request, "aplicatie_exemplu/eroare.html", {"mesaj": mesaj}, status=404)


def _taburi(sectiune, categorie):
    """Meniul de sectiuni din pagina de produse: New, Bestsellers, Skincare, Makeup.
    Punctul de deasupra apare la tabul in care ne aflam (cheia 'activ')."""
    taburi = [
        {"eticheta": "New", "url": reverse("produse") + "?sectiune=noutati", "activ": sectiune == "noutati"},
        {"eticheta": "Bestsellers", "url": reverse("produse") + "?sectiune=bestseller", "activ": sectiune == "bestseller"},
    ]
    for eticheta, nume_categorie in settings.TABURI_CATEGORII:
        taburi.append({
            "eticheta": eticheta,
            "url": reverse("categorie", args=[nume_categorie]),
            "activ": categorie is not None and categorie.nume_categorie.lower() == nume_categorie.lower(),
        })
    return taburi


def _context_lista(request, categorie=None, sectiune=None):
    """Aceeasi logica pentru pagina cu toate produsele si pentru paginile categoriilor."""
    cerere = request.GET
    baza = Produs.objects.filter(este_activ=True)
    if categorie is not None:
        baza = baza.filter(categorii=categorie)
    if sectiune == "noutati":
        baza = baza.filter(este_noutate=True)
    elif sectiune == "bestseller":
        baza = baza.filter(este_bestseller=True)

    #tagurile din setul curent (inainte sa filtram dupa ele), ca sa le putem afisa ca linkuri
    #(interogare separata, fara select_related/prefetch_related, ca sa mearga values_list)
    taguri_disponibile = sorted({
        tag for lista in baza.order_by().values_list("taguri", flat=True) for tag in (lista or [])
    })
    produse = baza.select_related("brand").prefetch_related("categorii")

    #taguri active: ?tag=a&tag=b  (se afiseaza doar produsele care le contin pe toate)
    taguri_active = []
    for tag in cerere.getlist("tag"):
        if tag and tag not in taguri_active:
            taguri_active.append(tag)
    if taguri_active:
        produse = produse.filter(taguri__contains=taguri_active)

    #sortare: ?sort=a|d  si  ?col=nume|pret|gramaj|stoc|brand
    sens = cerere.get("sort", "a")
    if sens not in ("a", "d"):
        sens = "a"
    col = cerere.get("col", "nume")
    if col not in COLOANE_SORTARE:
        col = "nume"
    camp = COLOANE_SORTARE[col]
    #"id" la final: ordinea ramane stabila intre pagini si cand valorile coloanei se repeta
    produse = produse.order_by(camp if sens == "a" else "-" + camp, "id")

    #paginarea se face pe produsele deja filtrate si sortate
    paginator = Paginator(produse, settings.PROD_PER_PAG)
    pagina = paginator.get_page(cerere.get("pagina"))

    if categorie is not None:
        titlu = categorie.nume_categorie
    elif sectiune == "noutati":
        titlu = "Noutăți"
    elif sectiune == "bestseller":
        titlu = "Bestsellers"
    else:
        titlu = "Toate produsele"

    return {
        "titlu": titlu,
        "categorie": categorie,
        "sectiune": sectiune,
        "taburi": _taburi(sectiune, categorie),
        "pagina": pagina,
        "taguri_active": taguri_active,
        "taguri_disponibile": taguri_disponibile,
        "sort": sens,
        "col": col,
        "optiuni_sortare": [
            {"col": c, "sort": s, "eticheta": e, "activ": c == col and s == sens}
            for c, s, e in OPTIUNI_SORTARE
        ],
    }


def lista_produse(request):
    sectiune = request.GET.get("sectiune")
    if sectiune not in ("noutati", "bestseller"):
        sectiune = None
    return render(request, "aplicatie_exemplu/produse.html", _context_lista(request, None, sectiune))


def pagina_categorie(request, nume):
    categorie = Categorie.objects.filter(nume_categorie__iexact=nume).first()
    if categorie is None:
        return _eroare(request, f"Categoria „{nume}” nu există.")
    return render(request, "aplicatie_exemplu/produse.html", _context_lista(request, categorie, None))


def detaliu_produs(request, id):
    produs = (
        Produs.objects.filter(pk=id, este_activ=True)
        .select_related("brand")
        .prefetch_related("categorii", "specificatieprodus_set")
        .first()
    )
    if produs is None:
        return _eroare(request, "Produsul căutat nu există sau nu mai este disponibil.")

    #K produse alese aleator din aceeasi categorie (K = NR_PRODUSE_SIMILARE din settings.py)
    ids = set(
        Produs.objects.filter(categorii__in=produs.categorii.all(), este_activ=True)
        .exclude(pk=produs.pk)
        .order_by()
        .values_list("pk", flat=True)
    )
    alese = random.sample(sorted(ids), min(len(ids), settings.NR_PRODUSE_SIMILARE))
    similare = Produs.objects.filter(pk__in=alese).select_related("brand")

    return render(request, "aplicatie_exemplu/produs.html", {
        "produs": produs,
        "specificatii": produs.specificatieprodus_set.all(),
        "ingrediente": [i.strip() for i in (produs.ingrediente or "").split(",") if i.strip()],
        "similare": similare,
        "taburi": _taburi(None, None),
    })
