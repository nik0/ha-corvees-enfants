"""Tirage équitable de la mise de table, pour l'intégration pyscript.

À copier dans /config/pyscript/corvees.py
"""
import random
from datetime import datetime, timedelta

# Prénoms sans accent ni espace : ils servent aussi à former les entités
# counter.table_<prénom en minuscules>.
CHILDREN = ["Alice", "Bob"]

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]


def lire_compteurs_table():
    return {c: int(state.get(f"counter.table_{c.lower()}") or 0) for c in CHILDREN}


def choisir_enfant(compteurs, exclure=None):
    """Prend l'enfant qui a le moins mis la table, au hasard en cas d'égalité."""
    candidats = [c for c in CHILDREN if c != exclure] or CHILDREN[:]
    minimum = min([compteurs[c] for c in candidats])
    meilleurs = [c for c in candidats if compteurs[c] == minimum]
    return random.choice(meilleurs)


@service
def generer_planning_semaine():
    """Génère le planning de mise de table de la semaine en cours (lundi à dimanche)."""
    aujourdhui = datetime.now().date()
    lundi = aujourdhui - timedelta(days=aujourdhui.weekday())

    # Lus une seule fois puis tenus à jour localement pendant tout le tirage
    compteurs = lire_compteurs_table()
    planning = []

    for i, jour in enumerate(JOURS):
        ligne = {"date": (lundi + timedelta(days=i)).strftime("%d/%m"), "jour": jour.capitalize()}
        precedent = None
        for repas in ["midi", "soir"]:
            enfant = None
            if state.get(f"input_boolean.{jour}_{repas}") == "on":
                # le soir, on exclut l'enfant tiré à midi
                enfant = choisir_enfant(compteurs, exclure=precedent)
                compteurs[enfant] += 1
                counter.increment(entity_id=f"counter.table_{enfant.lower()}")
            precedent = enfant
            ligne[repas] = enfant or "—"
            input_text.set_value(entity_id=f"input_text.{jour}_{repas}", value=enfant or "—")
        planning.append(ligne)

    state.set("pyscript.planning_semaine", "OK", {"jours": planning})
