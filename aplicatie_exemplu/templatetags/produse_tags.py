from urllib.parse import urlencode

from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def interogare(context, **schimbari):
    """Construieste un query string pornind de la cel curent, cu modificarile cerute.
    Asa linkurile de sortare, de taguri si de paginare pastreaza restul parametrilor.

      {% interogare pagina=3 %}          -> aceeasi cautare, pagina 3
      {% interogare adauga_tag='serum' %} -> mai adauga un tag activ
      {% interogare scoate_tag='serum' %} -> scoate tagul din filtrare
      {% interogare col='pret' sort='d' %} -> schimba sortarea
    Orice schimbare in afara de 'pagina' intoarce utilizatorul la pagina 1."""
    cerere = context["request"].GET
    parametri = {cheie: cerere.getlist(cheie) for cheie in cerere}

    for cheie, valoare in schimbari.items():
        if cheie == "adauga_tag":
            lista = parametri.setdefault("tag", [])
            if valoare not in lista:
                lista.append(valoare)
        elif cheie == "scoate_tag":
            parametri["tag"] = [t for t in parametri.get("tag", []) if t != valoare]
        elif valoare is None or valoare == "":
            parametri.pop(cheie, None)
        else:
            parametri[cheie] = [str(valoare)]

    if "pagina" not in schimbari:
        parametri.pop("pagina", None)
    parametri = {cheie: valori for cheie, valori in parametri.items() if valori}
    return "?" + urlencode(parametri, doseq=True) if parametri else "?"
