import json
import os
import tempfile

STANDARD_LAYOUT_PFAD = os.path.join(os.path.dirname(__file__), "layout.json")


def layout_laden(pfad=STANDARD_LAYOUT_PFAD):
    if not os.path.exists(pfad):
        return {}
    try:
        with open(pfad, "r", encoding="utf-8") as datei:
            daten = json.load(datei)
        return daten if isinstance(daten, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def layout_speichern(daten, pfad=STANDARD_LAYOUT_PFAD):
    ordner = os.path.dirname(os.path.abspath(pfad))
    os.makedirs(ordner, exist_ok=True)
    fd, tmp_pfad = tempfile.mkstemp(dir=ordner, prefix=".layout_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as datei:
            json.dump(daten, datei, indent=2, ensure_ascii=False)
        os.replace(tmp_pfad, pfad)
    except Exception:
        if os.path.exists(tmp_pfad):
            os.remove(tmp_pfad)
        raise


def zettel_layout_aktualisieren(zettel_id, werte, pfad=STANDARD_LAYOUT_PFAD):
    daten = layout_laden(pfad)
    eintrag = dict(daten.get(zettel_id, {})) if isinstance(daten.get(zettel_id), dict) else {}
    eintrag.update(werte)
    daten[zettel_id] = eintrag
    layout_speichern(daten, pfad)
    return eintrag


def mehrere_layouts_aktualisieren(eintraege, pfad=STANDARD_LAYOUT_PFAD):
    daten = layout_laden(pfad)
    for zettel_id, werte in eintraege.items():
        eintrag = dict(daten.get(zettel_id, {})) if isinstance(daten.get(zettel_id), dict) else {}
        eintrag.update(werte)
        daten[zettel_id] = eintrag
    layout_speichern(daten, pfad)
    return daten
