# Simulació de la circulació de MONTO

Codi de la simulació del Treball de Recerca (apartat 5.2 i annex 6).

- `simulacio_monto.py`: model d'agents (40 comerços, 600 clients, 52 setmanes). La funció `simula(adopcio_inicial, seed, params)` retorna, setmana a setmana, la proporció de comerços que accepten MONTO i altres indicadors.
- `grafics.py`: repeteix cada escenari 40 vegades (llavors 0 a 39) i genera els gràfics de la figura 5.1 del treball i de l'efecte de la confiança.

Requisits: Python 3, NumPy i Matplotlib.

```
pip install numpy matplotlib
python simulacio_monto.py   # prova ràpida de tres escenaris
python grafics.py           # genera els gràfics en PNG
```

Tots els paràmetres són supòsits raonables, no dades reals de Montornès del Vallès.
