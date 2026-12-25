"""Die Urteilssätze unter den Experimenten folgen den gezeigten Zahlen, auch bei anderen Einstellungen als der Voreinstellung."""

import os

from streamlit.testing.v1 import AppTest

import mtt_verdicts as V

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = 300


def test_offset_verdict_claims_no_reversal_where_the_numbers_show_none():
    """Preset „Steiler Winkel“: bei 60 Grad vertauscht bei 0 s und bei 4 s Zeitversatz keine der Regeln etwas; der Text darf weder
    „öfter“ noch eine Umkehr behaupten."""
    at = AppTest.from_file(APP_PATH)
    at.run(timeout=TIMEOUT)
    at.button(key="preset_Steiler Winkel").click().run(timeout=TIMEOUT)
    at.button(key="run_offset").click().run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    texts = [i.value for i in at.info if "Zeitversatz" in i.value and "Noch nicht gerechnet" not in i.value]
    assert texts, [i.value for i in at.info]
    assert "öfter" not in texts[0] and "kehrt" not in texts[0], texts[0]


def _pct(x):
    return f"{100 * x:.0f} %"


def _row(key, value, nn_swap, gnn_swap, nn_wrong=0.2, gnn_wrong=0.1):
    return {key: value, "nn": {"swap": nn_swap, "wrong": nn_wrong}, "gnn": {"swap": gnn_swap, "wrong": gnn_wrong}}


def test_offset_text_names_the_reversal_only_when_the_order_flips():
    flipped = V.offset_text([_row("dt", 0.0, 0.13, 0.30), _row("dt", 4.0, 0.28, 0.06)], _pct)
    assert "globale Zuordnung öfter (30 % gegen 13 %)" in flipped and "nächste Messung öfter (28 % gegen 6 %)" in flipped and "kehrt sich also um" in flipped
    same = V.offset_text([_row("dt", 0.0, 0.0, 0.06), _row("dt", 4.0, 0.0, 0.03)], _pct)
    assert "kehrt" not in same


def test_angle_text_counts_when_the_global_rule_is_not_better_everywhere():
    rows = [_row("angle", a, 0.1, 0.1) for a in (10.0, 45.0)]
    assert "bei jedem Winkel" in V.angle_text(rows, _pct)
    rows[1]["gnn"]["wrong"] = 0.3
    assert "bei 1 von 2 Winkeln" in V.angle_text(rows, _pct)


def test_unrest_text_claims_a_reversal_only_when_there_is_one():
    assert "kehrt" in V.unrest_text([_row("q", 0.0, 0.0, 0.23), _row("q", 0.3, 0.49, 0.30)], _pct)
    assert "kehrt" not in V.unrest_text([_row("q", 0.0, 0.0, 0.05), _row("q", 0.3, 0.23, 0.23)], _pct)


def test_clutter_text_says_not_the_bottleneck_only_below_the_limits():
    small = [_row("clutter", 0.0, 0.1, 0.1, 0.38, 0.26), _row("clutter", 3.0, 0.1, 0.1, 0.40, 0.29)]
    big = [_row("clutter", 0.0, 0.1, 0.1, 0.38, 0.26), _row("clutter", 3.0, 0.1, 0.1, 0.55, 0.29)]
    assert "nicht der Engpass" in V.clutter_text(small, _pct)
    assert "nicht der Engpass" not in V.clutter_text(big, _pct)
    # genau 10 Punkte sind nicht „weniger als 10“, auch wenn die Gleitkommadifferenz knapp darunter liegt
    exact = [_row("clutter", 0.0, 0.28, 0.1), _row("clutter", 3.0, 0.38, 0.1)]
    assert "nicht der Engpass" not in V.clutter_text(exact, _pct)
