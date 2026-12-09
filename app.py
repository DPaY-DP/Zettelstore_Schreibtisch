import config
from flask import Flask, jsonify, render_template, request
from Logik import layoutverwaltung
from Darstellung import schreibtisch_ui 

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def startseite():
    try:
        zettel = layoutverwaltung.zettel_fuer_schreibtisch()
        fehler = None
    except layoutverwaltung.DatenquelleFehler as e:
        zettel, fehler = [], str(e)

    anzahl_zettel = layoutverwaltung.anzahl_zettel_ermitteln(zettel)

    return render_template(
        "index.html",
        zettel=zettel,
        fehler=fehler,
        alte_ansicht_url=layoutverwaltung.link_alte_ansicht(),
        anzahl_zettel=anzahl_zettel,
        spalten=layoutverwaltung.SPALTEN,
        abstand_x=layoutverwaltung.ABSTAND_X,
        abstand_y=layoutverwaltung.ABSTAND_Y,
    )

@app.route("/api/layout/<zettel_id>", methods=["POST"])
def zettel_layout_speichern(zettel_id):
    daten = request.get_json(silent=True)
    if not isinstance(daten, dict):
        return jsonify({"ok": False, "fehler": "JSON-Objekt erwartet."}), 400
    try:
        eintrag = layoutverwaltung.position_speichern(
            zettel_id,
            x=daten.get("x"),
            y=daten.get("y"),
            width=daten.get("width"),
            height=daten.get("height"),
        )
    except ValueError as e:
        return jsonify({"ok": False, "fehler": str(e)}), 400
    return jsonify({"ok": True, "id": zettel_id, "layout": eintrag})


@app.route("/api/layout", methods=["POST"])
def alle_layouts_speichern():
    daten = request.get_json(silent=True)
    if not isinstance(daten, dict):
        return jsonify({"ok": False, "fehler": "JSON-Objekt erwartet."}), 400
    try:
        layoutverwaltung.layout_batch_speichern(daten)
    except ValueError as e:
        return jsonify({"ok": False, "fehler": str(e)}), 400
    return jsonify({"ok": True})


if __name__ == "__main__":
    
    
    app.run(port=config.PORT, debug=True,  use_reloader=False)
