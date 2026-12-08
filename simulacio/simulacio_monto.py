"""
Simulació de la circulació de MONTO a Montornès del Vallès
Model d'agents senzill (Treball de Recerca)

Regles del model (una iteració = una setmana):
  1. Hi ha N_COMERCOS comerços i N_CLIENTS clients. Al principi, una part
     dels comerços (adopcio_inicial) accepta MONTO.
  2. Quan un comerç s'adhereix rep una petita dotació inicial de MONTO.
     No hi ha cap euro al darrere: el valor el dona que altres comerços
     l'acceptin.
  3. Cada setmana, cada client fa COMPRES_SETMANA compres d'IMPORT_COMPRA
     euros en comerços del poble triats a l'atzar.
       - Si el comerç accepta MONTO, el client hi paga fins a un
         PCT_PAGAMENT de la compra amb els MONTO que tingui.
       - El client rep una recompensa de PCT_RECOMPENSA de la compra en
         MONTO nous, que emet el sistema.
  4. Els MONTO que cobra un comerç només li serveixen si els pot gastar en
     altres comerços o proveïdors del poble (B2B).
     Cada comerç fa INTENTS_B2B intents; cada intent és un comerç a l'atzar
     i només funciona si aquest també accepta MONTO.
  5. Confiança: si un comerç té MONTO sobrants i no els pot gastar durant
     SETMANES_PACIENCIA setmanes seguides, perd la confiança i abandona.
     Els seus MONTO queden aturats.
  6. Efecte xarxa: un comerç que no accepta MONTO s'hi apunta amb una
     probabilitat que creix amb la proporció de comerços que ja l'accepten.

Tots els valors són supòsits raonables, no dades reals de Montornès.
"""

import numpy as np

# ---------------- Paràmetres (supòsits) ----------------
N_COMERCOS = 40
N_CLIENTS = 600
SETMANES = 52
COMPRES_SETMANA = 2
IMPORT_COMPRA = 25.0        # €
PCT_PAGAMENT = 0.20         # part màxima de la compra pagada en MONTO
PCT_RECOMPENSA = 0.05       # MONTO regalats per compra
DOTACIO_INICIAL = 50.0      # MONTO per comerç quan s'adhereix
RESERVA = 20.0              # per sota d'aquesta quantitat no li preocupa tenir MONTO
INTENTS_B2B = 2
MAX_B2B = 40.0              # MONTO màxims per pagament a un proveïdor
SETMANES_PACIENCIA = 4
PROB_ADHESIO = 0.10         # probabilitat d'apuntar-se si tothom l'accepta


def simula(adopcio_inicial, seed=None, params=None):
    p = dict(N_COMERCOS=N_COMERCOS, N_CLIENTS=N_CLIENTS, SETMANES=SETMANES,
             PCT_PAGAMENT=PCT_PAGAMENT, PCT_RECOMPENSA=PCT_RECOMPENSA,
             SETMANES_PACIENCIA=SETMANES_PACIENCIA, PROB_ADHESIO=PROB_ADHESIO)
    if params:
        p.update(params)
    rng = np.random.default_rng(seed)
    nc, ncl = p["N_COMERCOS"], p["N_CLIENTS"]

    adherit = np.zeros(nc, bool)
    adherit[rng.choice(nc, max(1, round(adopcio_inicial * nc)), replace=False)] = True
    ha_abandonat = np.zeros(nc, bool)     # qui abandona ja no torna
    saldo_com = np.where(adherit, DOTACIO_INICIAL, 0.0)
    saldo_cli = np.zeros(ncl)
    frustracio = np.zeros(nc, int)
    aturats = 0.0

    hist = {"adherits": [], "pagaments_monto": [], "monto_circulant": [],
            "monto_aturats": [], "euros_monto": []}

    for _ in range(p["SETMANES"]):
        n_pag = 0
        euros_monto = 0.0
        # --- 3. compres dels clients ---
        for _ in range(COMPRES_SETMANA):
            botigues = rng.integers(0, nc, ncl)
            for cl in range(ncl):
                b = botigues[cl]
                if not adherit[b]:
                    continue
                paga = min(saldo_cli[cl], p["PCT_PAGAMENT"] * IMPORT_COMPRA)
                if paga > 0:
                    saldo_cli[cl] -= paga
                    saldo_com[b] += paga
                    n_pag += 1
                    euros_monto += paga
                # la recompensa són MONTO nous que emet el sistema
                saldo_cli[cl] += p["PCT_RECOMPENSA"] * IMPORT_COMPRA
        # --- 4. pagaments entre comerços (B2B) ---
        for b in np.flatnonzero(adherit):
            sobrant = saldo_com[b] - RESERVA
            if sobrant <= 1:
                frustracio[b] = 0
                continue
            ha_pogut = False
            for _ in range(INTENTS_B2B):
                prov = rng.integers(0, nc)
                if prov != b and adherit[prov] and sobrant > 1:
                    q = min(sobrant, MAX_B2B)
                    saldo_com[b] -= q
                    saldo_com[prov] += q
                    sobrant -= q
                    n_pag += 1
                    ha_pogut = True
            frustracio[b] = 0 if ha_pogut else frustracio[b] + 1
        # --- 5. pèrdua de confiança ---
        marxen = adherit & (frustracio >= p["SETMANES_PACIENCIA"])
        aturats += saldo_com[marxen].sum()
        saldo_com[marxen] = 0
        adherit[marxen] = False
        ha_abandonat[marxen] = True
        frustracio[marxen] = 0
        # --- 6. efecte xarxa ---
        frac = adherit.mean()
        candidats = ~adherit & ~ha_abandonat
        nous = candidats & (rng.random(nc) < p["PROB_ADHESIO"] * frac ** 2)
        adherit[nous] = True
        saldo_com[nous] += DOTACIO_INICIAL

        hist["adherits"].append(adherit.mean())
        hist["pagaments_monto"].append(n_pag)
        hist["monto_circulant"].append(saldo_com[adherit].sum() + saldo_cli.sum())
        hist["monto_aturats"].append(aturats)
        hist["euros_monto"].append(euros_monto)
    return {k: np.array(v) for k, v in hist.items()}


if __name__ == "__main__":
    for a in (0.10, 0.25, 0.50):
        r = simula(a, seed=1)
        print(f"inici {a:.0%}: final {r['adherits'][-1]:.0%}, "
              f"pagaments setm. 52 = {r['pagaments_monto'][-1]}")
