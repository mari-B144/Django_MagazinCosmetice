from datetime import date, datetime
from decimal import Decimal

from django.apps import apps
from django.core.management.base import BaseCommand


def sql(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, float, Decimal)):
        return str(v)
    if isinstance(v, (datetime, date)):
        return "'" + v.isoformat() + "'"
    if isinstance(v, list):  # ArrayField (taguri)
        return "ARRAY[" + ", ".join(sql(x) for x in v) + "]::varchar[]"
    return "'" + str(v).replace("'", "''") + "'"


class Command(BaseCommand):
    help = "Scrie backup_insert.sql cu INSERT-uri pentru tabelele aplicatiei"

    def handle(self, *args, **optiuni):
        modele = apps.get_app_config("aplicatie_exemplu").get_models(include_auto_created=True)

        # tabelele la care trimit cheile externe se insereaza primele
        ordonate, vazute = [], set()

        def adauga(m):
            if m in vazute:
                return
            vazute.add(m)
            for f in m._meta.concrete_fields:
                if f.remote_field and f.remote_field.model is not m:
                    adauga(f.remote_field.model)
            if m._meta.app_label == "aplicatie_exemplu":
                ordonate.append(m)

        for m in modele:
            adauga(m)

        linii = ["SET search_path TO django;"]
        for m in ordonate:
            campuri = m._meta.concrete_fields
            coloane = ", ".join(f'"{f.column}"' for f in campuri)
            randuri = m._base_manager.order_by("pk").values_list(*[f.attname for f in campuri])
            for rand in randuri:
                valori = ", ".join(sql(v) for v in rand)
                linii.append(f'INSERT INTO "{m._meta.db_table}" ({coloane}) VALUES ({valori});')

        with open("backup_insert.sql", "w", encoding="utf-8") as fisier:
            fisier.write("\n".join(linii) + "\n")
        self.stdout.write(self.style.SUCCESS(f"{len(linii) - 1} randuri salvate in backup_insert.sql"))