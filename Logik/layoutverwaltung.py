from Daten import layout_persistenz, zettelstore_adapter
from Logik import klassenverwaltung
import config

DatenquelleFehler = zettelstore_adapter.ZettelstoreFehler

SPALTEN = 5
ABSTAND_X = 220
ABSTAND_Y = 120
MIN_BREITE = 120
MIN_HOEHE = 60


def _ist_zahl(wert):
    return not isinstance(wert, bool) and isinstance(wert, (int, float))


def _layout_werte_bereinigen(x=None, y=None, width=None, height=None):
    werte = {}
    if x is not None:
        if not _ist_zahl(x):
            raise ValueError("Ungültiger x-Wert.")
        werte["x"] = max(0, int(round(x)))
    if y is not None:
        if not _ist_zahl(y):
            raise ValueError("Ungültiger y-Wert.")
        werte["y"] = max(0, int(round(y)))
    if width is not None:
        if not _ist_zahl(width):
            raise ValueError("Ungültige Breite.")
        werte["width"] = max(MIN_BREITE, int(round(width)))
    if height is not None:
        if not _ist_zahl(height):
            raise ValueError("Ungültige Höhe.")
        werte["height"] = max(MIN_HOEHE, int(round(height)))
    if not werte:
        raise ValueError("Keine gültigen Layout-Werte angegeben.")
    return werte


def zettel_fuer_schreibtisch():
    zettel = zettelstore_adapter.alle_zettel_laden()
    zettel = klassenverwaltung.klassen_anwenden(zettel)
    zettel.sort(key=lambda z: z["id"])

    gespeichert = layout_persistenz.layout_laden()

    for nummer, z in enumerate(zettel):
        standard_x = (nummer % SPALTEN) * ABSTAND_X
        standard_y = (nummer // SPALTEN) * ABSTAND_Y

        eintrag = gespeichert.get(z["id"])
        if not isinstance(eintrag, dict):
            eintrag = {}

        z["x"] = int(round(eintrag["x"])) if _ist_zahl(eintrag.get("x")) and eintrag["x"] >= 0 else standard_x
        z["y"] = int(round(eintrag["y"])) if _ist_zahl(eintrag.get("y")) and eintrag["y"] >= 0 else standard_y

        if _ist_zahl(eintrag.get("width")) and eintrag["width"] >= MIN_BREITE:
            z["width"] = int(round(eintrag["width"]))
        if _ist_zahl(eintrag.get("height")) and eintrag["height"] >= MIN_HOEHE:
            z["height"] = int(round(eintrag["height"]))

        z["link"] = link_alte_ansicht(z["id"])
    return zettel


def position_speichern(zettel_id, x=None, y=None, width=None, height=None):
    if not isinstance(zettel_id, str) or not zettel_id.strip():
        raise ValueError("Ungültige Zettel-ID.")
    werte = _layout_werte_bereinigen(x=x, y=y, width=width, height=height)
    return layout_persistenz.zettel_layout_aktualisieren(zettel_id.strip(), werte)


def layout_batch_speichern(eintraege):
    if not isinstance(eintraege, dict) or not eintraege:
        raise ValueError("Ungültige Layout-Daten.")
    bereinigt = {}
    for zettel_id, rohdaten in eintraege.items():
        if not isinstance(zettel_id, str) or not zettel_id.strip() or not isinstance(rohdaten, dict):
            raise ValueError("Ungültiger Eintrag in Layout-Daten.")
        bereinigt[zettel_id.strip()] = _layout_werte_bereinigen(
            x=rohdaten.get("x"),
            y=rohdaten.get("y"),
            width=rohdaten.get("width"),
            height=rohdaten.get("height"),
        )
    return layout_persistenz.mehrere_layouts_aktualisieren(bereinigt)


def link_alte_ansicht(zettel_id=None):
    adresse = config.ZETTELSTORE_URL
    if zettel_id is None:
        return adresse
    else:
        return f"{adresse}/h/{zettel_id}"


def anzahl_zettel_ermitteln(zettel):
    return len(zettel)
