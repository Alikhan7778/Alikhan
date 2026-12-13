# project2-kaspi

**Question:** after Kaspi's 1 January 2026 delivery tariff change, where do sellers lose profit?

**Answer (on simulated orders):** the biggest hit is at 10,000-14,999 ₸ orders (-47% profit per order). The fee jumps at 10,000 ₸, so a 9,990 ₸ price can earn more than 10,500 ₸.

> Order data is simulated. Tariffs are real. See `data_note.pdf`.

| File | What it is |
|---|---|
| `memo.pdf` | 1-page result and advice |
| `data_note.pdf` | sources, data dictionary, gaps, bias |
| `analysis.ipynb` | cleaning, 3 hypothesis tests, robustness, sensitivity |
| `data_raw.csv` / `data_clean.csv` | 12,240 raw rows / 11,456 clean rows |
| `generate_data.py` | builds `data_raw.csv` (seed 42) |
| `tariffs.csv`, `sources.csv`, `data_dictionary.csv` | real inputs, links, columns |

## Reproduce
```
pip install pandas numpy scipy matplotlib jupyter
python generate_data.py
jupyter nbconvert --to notebook --execute --inplace analysis.ipynb
```
