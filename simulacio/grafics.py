"""Genera els gràfics de la simulació de MONTO (per al TDR)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from simulacio_monto import simula

INK, MUTED, GRID = "#22302B", "#6B746F", "#E6E3DC"
COL = {"baix": "#B24A28", "mig": "#B8860B", "alt": "#00876C"}
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "text.color": INK,
    "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "figure.dpi": 200, "savefig.bbox": "tight",
})
N_RUNS = 40

# ---------- Figura A: evolució setmanal en tres escenaris ----------
escenaris = [(0.20, "baix", "Comencen el 20 %"),
             (0.35, "mig", "Comencen el 35 %"),
             (0.50, "alt", "Comencen el 50 %")]
fig, ax = plt.subplots(figsize=(8, 4.6))
setm = np.arange(1, 53)
resum_A = {}
for a, k, etiqueta in escenaris:
    runs = np.array([simula(a, seed=s)["adherits"] for s in range(N_RUNS)]) * 100
    for r in runs:
        ax.plot(setm, r, color=COL[k], alpha=0.10, lw=1)
    med = np.median(runs, axis=0)
    ax.plot(setm, med, color=COL[k], lw=2.4)
    exit_a = np.mean(runs[:, -1] > 50)
    resultat = ("s'apaga sempre" if exit_a == 0 else
                "s'estén sempre" if exit_a == 1 else
                f"s'estén en el {exit_a:.0%} dels casos".replace("%", " %"))
    ax.text(53, med[-1], f"{etiqueta}:\n{resultat}",
            color=INK, va="center", fontsize=9.5)
    resum_A[a] = (np.median(runs[:, -1]), exit_a)
ax.set_xlim(1, 52); ax.set_ylim(0, 102)
ax.set_xlabel("Setmana"); ax.set_ylabel("Comerços que accepten MONTO (%)")
ax.set_title("Si comencen pocs comerços, MONTO s'apaga; si en comencen prou, s'estén",
             loc="left", fontsize=12.5, fontweight="bold", pad=12)
fig.text(0.0, -0.04, "Línia gruixuda: mediana de 40 simulacions. Línies fines: cada "
         "simulació. Paciència dels comerços: 4 setmanes.", fontsize=8.5, color=MUTED)
fig.savefig("figura_A_evolucio.png"); plt.close(fig)

# ---------- Figura B: llindar segons la confiança (paciència) ----------
inicis = np.arange(0.05, 0.61, 0.05)
pacs = [(4, "baix", "4 setmanes"), (8, "mig", "8 setmanes"), (12, "alt", "12 setmanes")]
fig, ax = plt.subplots(figsize=(8, 4.6))
resum_B = {}
for pac, k, etiqueta in pacs:
    exit_ = []
    for a in inicis:
        f = [simula(a, seed=s, params={"SETMANES_PACIENCIA": pac})["adherits"][-1]
             for s in range(N_RUNS)]
        exit_.append(np.mean(np.array(f) > 0.5) * 100)
    exit_ = np.array(exit_)
    resum_B[pac] = dict(zip(np.round(inicis * 100).astype(int), exit_))
    ax.plot(inicis * 100, exit_, color=COL[k], lw=2.2, marker="o", ms=5,
            markeredgecolor="white", markeredgewidth=1.2)
    lx, ly, ha = {4: (41.5, 80, "left"), 8: (26.5, 62, "left"),
                  12: (23.5, 96, "right")}[pac]
    ax.text(lx, ly, f"Paciència:\n{etiqueta}", ha=ha, va="center",
            fontsize=9.5, color=INK)
ax.axhline(50, color=MUTED, lw=0.8, ls=(0, (3, 3)))
ax.set_xlim(4, 61); ax.set_ylim(-2, 102)
ax.set_xlabel("Comerços que accepten MONTO al principi (%)")
ax.set_ylabel("Simulacions on MONTO s'estén (%)")
ax.set_title("Com més confiança tenen els comerços, menys n'han de començar",
             loc="left", fontsize=12.5, fontweight="bold", pad=12)
fig.text(0.0, -0.04, "«S'estén» = més de la meitat dels comerços l'accepten a la "
         "setmana 52. 40 simulacions per punt.", fontsize=8.5, color=MUTED)
fig.savefig("figura_B_llindar.png"); plt.close(fig)

# ---------- Resum numèric ----------
with open("resultats.txt", "w") as f:
    f.write("Figura A (paciència 4 setmanes): mediana final i % de simulacions >50 %\n")
    for a, (m, p) in resum_A.items():
        f.write(f"  inici {a:.0%}: mediana final {m:.0f} %, s'estén en {p:.0%}\n")
    f.write("\nFigura B: % de simulacions on s'estén, per inici\n")
    for pac, d in resum_B.items():
        f.write(f"  paciència {pac} setm.: " +
                ", ".join(f"{k}%→{v:.0f}" for k, v in d.items()) + "\n")
print(open("resultats.txt").read())
