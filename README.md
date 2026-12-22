# Fuel-Ethanol Biorefinery — Design Study

A complete process design for a 50 million gal/yr corn dry-grind fuel-ethanol
plant: mass balance, fermentation kinetics, separation, heat integration,
capital cost, process control, a bench apparatus to validate the control
strategy, and carbon intensity with a Monte Carlo on the economics.

![Block flow diagram](figures/00-block-flow-diagram.png)

Everything here is my own work. Every number traces to a workbook cell or a
notebook line, every workbook recalculates with zero formula errors, and
assumptions that are not sourced are marked as assumptions in the file where
they are used.

**Start with [`docs/final-report.pdf`](docs/final-report.pdf)** — 18 pages,
nine figures.

---

## Three results worth reading for

**The pinch lands exactly on the rectifier condenser.** At ΔT<sub>min</sub> = 10 °C
the pinch sits at 78.39 °C hot / 68.39 °C cold, which is the rectifier
condenser, and both reboilers are 21.5 °C above it. That puts 29.7 MW of
condensing ethanol out of reach of the thing it could most usefully heat. No
exchanger network closes that gap; moving the beer column to 217 mmHg does, at
seven times the reboiler area.

**The control problem is a utility problem.** The fermenter exchanger was sized
without anyone stating the cooling-water supply temperature. Working backwards,
the exchanger implies 22.0 °C and gives exactly the 3.00 °C of broth return
swing the peak duty needs — zero margin at its own design point. At 28 °C it
covers 40 % of peak duty and no PID setting recovers the batch. What saves it is
a constraint controller that throttles the fill, costing 7.4 % of batch time.

**Heat integration buys carbon, not margin.** Across 200,000 correlated price
draws, EBITDA correlates with the natural-gas price at −0.011. The exchanger
network that took the plant from 23,083 to 17,278 Btu/gal is worth
5.6 gCO₂e/MJ and almost nothing in dollars. The case for it has to be made on
carbon, not on this year's EBITDA.

## Headline numbers

| | |
|---|---|
| Ethanol | 50.0 MM gal/yr denatured, 330 d/yr |
| Corn | 1,364 t/day, 2.82 gal/bu |
| Fermentation | 5 × 2,489 m³, 32 °C, 55 h, peak 4.1 MW |
| Steam | 17,278 Btu/gal with the exchanger network; 7,028 with a vacuum beer column |
| Total investment | $183M (Class 4, ±30 %) |
| EBITDA | $16.1M/yr, 8.75 % on investment |
| Carbon intensity | 42.2 gCO₂e/MJ — 56.1 % below the 96 gasoline baseline |
| With CO₂ capture | 6.8 gCO₂e/MJ — 93 % below, and 45Q worth $12.3M/yr |
| NPV, P50 | −$62.5M without 45Q, +$20.0M with it |

## Layout

```
docs/        final report, lab article, functional specification, lab request form
workbooks/   seven Excel models, one per design phase
notebooks/   seven Jupyter notebooks that reproduce every computed number
firmware/    Arduino sketch for the bench rig controller
figures/     every figure, with SVG beside each drawing
src/         scripts that draw the block flow diagram and the article figures
```

| Phase | Workbook | Notebook |
|---|---|---|
| 1 Design basis and mass balance | `01-design-basis-and-mass-balance.xlsx` | — |
| 2 Fermenter kinetics and mixing | `02-fermenter-kinetics-and-mixing.xlsx` | `01-fermenter-kinetics.ipynb` |
| 3 Ethanol separation | `03-ethanol-separation.xlsx` | `02-column-design.ipynb` |
| 4 Heat integration and cost | `04-heat-integration-and-cost.xlsx` | `03-heat-integration.ipynb` |
| 5 Control design | `05-control-design.xlsx` | `04-control-loops.ipynb`, `05-pid-drawings.ipynb` |
| 6 Bench test design | `06-bench-test-design.xlsx` | `06-bench-rig.ipynb` |
| 7 Carbon and economics | `07-carbon-and-economics.xlsx` | `07-carbon-and-economics.ipynb` |

## Running the notebooks

```bash
pip install -r requirements.txt
jupyter lab
```

Each notebook is self-contained and runs top to bottom. They need SciPy; they
read nothing from the workbooks, so a notebook and its workbook are two
independent routes to the same numbers, which is how they check each other.

## The bench apparatus

Phase 6 designs a 975 mL stirred tank matched to the 2,000 m³ plant fermenter by
one dimensionless group, θ/τ = 0.0244, so a 6.27 min run reproduces five hours
of a 55 h batch driven by the plant's own computed heat-release curve. Ten runs
of a 2² factorial fit in a 78 minute laboratory session, for a $359 bill of
materials.

The apparatus has not been built. `docs/lab-article.pdf` is written in journal
format with every response in two columns — a prediction from the model, and a
blank for the measurement.

![Bench design](figures/07-bench-design.png)

## What is assumed, and what is open

Five design-basis inputs — plant size, operating days, corn starch, slurry
solids and glucose-to-ethanol conversion — are provisional and are live input
cells in every workbook. So are the CEPCI index (875, estimated after the index
went behind a paywall at 798.8), the corn oil price, and the upstream emission
factors for gas and grid power. Section 9 of the report lists all of them.

Still to do: converge the columns in Aspen Plus; size the cooling tower, which
settles both the 22 °C basis and the 28 °C summer case; heat integrate the
evaporator train; get vendor quotes for the centrifuge, the DDGS dryer and the
sieve bed depth; cost carbon capture, which decides whether the project is
financeable; and build the rig.

## Sources

Carbon intensity follows Scully et al., *Environ. Res. Lett.* **16** 043001
(2021), with the plant energy term computed from this design. Grid factors are
EPA eGRID2023 (MROW). Prices are December 2026 (CBOT, USDA AMS, EIA STEO).
Costing follows Towler & Sinnott, 2nd ed. Controller tuning follows the IMC rule
of Rivera, Morari & Skogestad (1986) and Skogestad (2003). Full list in the
report.
