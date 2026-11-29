# -*- coding: utf-8 -*-
"""Seria „De ce se strică sistemul AdBlue” (25.11.2026): textele celor 17 episoade.
EP = lista episoadelor: n, nume (din formulă), titlu (al filmului), cauze (numerele din cauze.py), rows = (text rostit, imagine, pe ecran, sursa).
"@F" = formula de început, "@FF" = formula episodului final; C1, C2 = cele două rânduri de final, puse de statx.rows_full."""
N = 17
SERIA = "De ce se strică sistemul AdBlue"
def formula(n, nume):
    return f"Seria „{SERIA}”. Episodul {n} din {N}: {nume}."
FF = f"Seria „{SERIA}”. Episodul final: ce facem noi la Turbo Doctor."
C1 = "Același mesaj în bord poate avea zeci de cauze. Codul de eroare nu este diagnoza."
C2 = "La Turbo Doctor căutăm cauza înainte să schimbăm piesa. Iar diagnoza, la noi, este gratuită."
from ep_a import A
from ep_b import B
from ep_c import C
EP = A + B + C
