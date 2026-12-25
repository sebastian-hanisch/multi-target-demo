"""Die Sätze unter den vier Experimenten. Jeder folgt den gerade gerechneten Zahlen: Die Seitenleiste ändert die Einstellungen, also darf kein
Vergleich („öfter“, „kehrt sich um“, „nicht der Engpass“) fest im Text stehen. `pct` formatiert einen Anteil als Prozentzahl."""

CLUTTER_WRONG_LIMIT = 0.06      # bis zu diesem Unterschied der falschen Zuordnungen (Anteil) gelten Fehlalarme als nicht der Engpass
CLUTTER_SWAP_LIMIT = 0.10       # dasselbe für den Anteil vertauschter Identitäten


def angle_text(rows, pct):
    r10, r45 = rows[0], next(r for r in rows if r["angle"] == 45.0)
    fewer = sum(r["gnn"]["wrong"] < r["nn"]["wrong"] for r in rows)
    claim = ("**Die globale Zuordnung macht bei jedem Winkel weniger falsche Zuordnungen.**" if fewer == len(rows)
             else f"Die globale Zuordnung macht bei {fewer} von {len(rows)} Winkeln weniger falsche Zuordnungen.")
    steep = max(max(r["nn"]["swap"], r["gnn"]["swap"]) for r in rows if r["angle"] >= 30.0)
    return (
        f"Bei {r10['angle']:.0f} Grad sind {pct(r10['nn']['wrong'])} (nächste Messung) und {pct(r10['gnn']['wrong'])} (global) der Korrekturen falsch zugeordnet, bei 45 Grad "
        f"{pct(r45['nn']['wrong'])} und {pct(r45['gnn']['wrong'])}. {claim} Vertauschte Identitäten: bei {r10['angle']:.0f} Grad {pct(r10['nn']['swap'])} gegen "
        f"{pct(r10['gnn']['swap'])}, ab 30 Grad bei keiner Regel mehr als {pct(steep)}."
    )


def _more_swaps(row, pct):
    gnn, nn = row["gnn"]["swap"], row["nn"]["swap"]
    if gnn > nn:
        return f"vertauscht die globale Zuordnung öfter ({pct(gnn)} gegen {pct(nn)})"
    if nn > gnn:
        return f"vertauscht die nächste Messung öfter ({pct(nn)} gegen {pct(gnn)})"
    return f"vertauschen beide Regeln gleich viele Begegnungen ({pct(nn)})"


def offset_text(rows, pct):
    o0, o4 = rows[0], next(r for r in rows if r["dt"] == 4.0)
    sign0 = o0["gnn"]["swap"] - o0["nn"]["swap"]
    sign4 = o4["gnn"]["swap"] - o4["nn"]["swap"]
    text = f"Bei Zeitversatz 0 {_more_swaps(o0, pct)}; mit **4 s** Zeitversatz {_more_swaps(o4, pct)}."
    if sign0 * sign4 < 0:
        text += " Die Reihenfolge der beiden Regeln kehrt sich also um."
    if sign0 > 0:
        text += (" Eine Deutung, hier nicht gemessen: Die globale Zuordnung muss zwei nahe Messungen auf die beiden Spuren verteilen und kann sie "
                 "über Kreuz zuweisen, die einfache Regel darf beiden Spuren dieselbe Messung geben.")
    return text


def unrest_text(rows, pct):
    q0, q3 = rows[0], next(r for r in rows if r["q"] == 0.3)
    keep = {(q, m): 1 - row[m]["swap"] for q, row in ((0, q0), (3, q3)) for m in ("nn", "gnn")}
    text = (
        f"Bei exakt geraden Bahnen (0 m/s²) behält die einfache Regel die Identitäten in {pct(keep[0, 'nn'])} der Begegnungen, die globale in {pct(keep[0, 'gnn'])}; "
        f"bei 0,3 m/s² sind es {pct(keep[3, 'nn'])} und {pct(keep[3, 'gnn'])}."
    )
    if keep[0, "nn"] > keep[0, "gnn"] and keep[3, "gnn"] > keep[3, "nn"]:
        text += (" Die Reihenfolge der beiden Regeln kehrt sich also um. Eine Deutung, hier nicht gemessen: Bei Fahrunruhe hilft die Geschwindigkeit als "
                 "Gedächtnis weniger, und die globale Zuordnung kommt mehr zum Tragen.")
    return text


def clutter_text(rows, pct):
    c0, c3 = rows[0], rows[-1]
    text = (
        f"Von 0 auf {c3['clutter']:.0f} Fehlalarme je Sekunde, jeweils nächste Messung / global: falsch zugeordnete Korrekturen "
        f"{pct(c0['nn']['wrong'])} → {pct(c3['nn']['wrong'])} / {pct(c0['gnn']['wrong'])} → {pct(c3['gnn']['wrong'])}, Begegnungen mit vertauschten "
        f"Identitäten {pct(c0['nn']['swap'])} → {pct(c3['nn']['swap'])} / {pct(c0['gnn']['swap'])} → {pct(c3['gnn']['swap'])}. "
    )
    limits = (("wrong", CLUTTER_WRONG_LIMIT), ("swap", CLUTTER_SWAP_LIMIT))
    # round: ein Unterschied von genau 10 Punkten darf nicht durch Gleitkommareste als „unter 10“ zählen
    small = all(round(abs(c3[m][k] - c0[m][k]), 9) < limit for m in ("nn", "gnn") for k, limit in limits)
    wrong_pp, swap_pp = f"{100 * CLUTTER_WRONG_LIMIT:.0f}", f"{100 * CLUTTER_SWAP_LIMIT:.0f}"
    if small:
        return text + (f"Die falschen Zuordnungen ändern sich um weniger als {wrong_pp}, die Vertauschungen um weniger als {swap_pp} Prozentpunkte: "
                       "**in diesem Aufbau (Fehlalarme im Quadrat ±150 m, 99-%-Tor) sind Fehlalarme nicht der Engpass**.")
    return text + (f"Bei diesen Einstellungen ändert sich mindestens eine Kennzahl deutlicher: die falschen Zuordnungen um {wrong_pp} oder mehr "
                   f"oder die Vertauschungen um {swap_pp} oder mehr Prozentpunkte.")
