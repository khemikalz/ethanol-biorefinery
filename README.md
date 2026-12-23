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

## Four results worth reading for

**The pinch lands exactly on the rectifier condenser.** At ΔT<sub>min</sub> = 10 °C
the pinch sits at 78.39 °C hot / 68.39 °C cold, which is the rectifier
condenser, and both reboilers are 21.5 °C above it. That puts 29.7 MW of
condensing ethanol out of reach of the thing it could most usefully heat. No
exchanger network closes that gap; moving the beer column to 217 mmHg does, at
seven times the reboiler area.

**The control problem is a utility problem.** The fermenter exchanger was sized
without anyone stating the cooling-water supply temperature. Working backwards,
the exchanger implies 22.0 °C and gives exactly the 3.00 °C of broth return
swing the peak duty needs — zero margin at its own design point. That 22.0 °C is
a definition, so the weather is the test: at a 5 °F tower approach it needs a
19.2 °C wet bulb, and Des Moines is above that wet bulb for 1,291 hours a year.
At the 1 % design wet bulb of 25.0 °C a tower makes 28 °C, where the same
exchanger covers 40 % of peak duty and no PID setting recovers the batch. What
saves it is HC-203, a constraint controller that cuts the NEXT vessel's charge
before inoculation — 85 % at a 28 °C tower — for 0.269 % of a year’s output.

**Heat integration buys carbon, not margin.** Across 200,000 correlated price
draws, EBITDA correlates with the ethanol price at +0.730 and with the natural-gas price at only −0.050, below corn oil (+0.267) and DDGS (+0.190) and level with corn (−0.046). The exchanger
network that took the plant from 42,077 to 37,157 Btu/gal is worth
3.8 gCO₂e/MJ and almost nothing in dollars. The case for it has to be made on
carbon, not on this year's EBITDA.

**The DDGS dryer decides the carbon intensity, and it was missing.** The energy
ladder in this project was built on steam alone and left out the stillage
evaporators and the DDGS dryer. As fuel they take 30.0 MW — 10.3 MW of boiler
gas for the evaporators' steam and 19.7 MW fired directly in the dryer and its
oxidizer — against 38.9 MW for all the column steam services. Not more than the
columns, but 44 % of the plant's 68.9 MW of gas, and the dryer is the largest
single direct-fired unit on the site. Counted properly, the plant uses 37,157 Btu/gal against 26,307 for
the 2021 industry average across 60-plus dry mills, and its carbon intensity is
54.6 gCO₂e/MJ against a 51.4 fleet average. **The design is 41 % above a modern
plant on fuel and slightly worse than the fleet on carbon.** What recovers it is
the vacuum beer column, once its overhead compressor is paid for: 26,014 Btu/gal
and 47.1 gCO₂e/MJ, 50.9 % below gasoline
— about par with a 2021 plant rather than comfortably ahead of it. That option
stops being an interesting aside and becomes the result the project rests on.

One caveat on that comparison, because it matters. This plant's dryer duty is
built from EPA's own 10,500 Btu/gal, so the dryer term lands within 1 % of EPA's
by construction and 28 % of any comparison of totals is EPA against itself. The
part this design actually controls is steam: 26,560 Btu/gal against EPA's
21,830, 22 % high. That narrower claim is the one that survives scrutiny.

## Headline numbers

| | |
|---|---|
| Ethanol | 50.0 MM gal/yr denatured, 330 d/yr |
| Corn | 1,364 t/day, 2.82 gal/bu |
| Fermentation | 5 × 2,489 m³, 32 °C, 55 h, peak 4.1 MW |
| Energy, whole plant | 37,157 Btu/gal with the exchanger network; 26,014 with a vacuum beer column and its 2.44 MW overhead compressor. Benchmarks: EPA 2007 32,330, USDA 2015 29,421, 2021 industry average 26,307 |
| Steam alone | 17,278 Btu/gal; 7,028 under vacuum. Not comparable to the line above — it excludes the DDGS dryer |
| Total investment | $193.0M (Class 4, ±30 %), $3.86 per annual gallon. $9.3M of that came from reviews: the cooling tower had been sized on one fermenter's 199 L/s rather than the plant's whole duty, then on a single 10 °C rise where phase 2 specifies a 5 °C one (1,038 L/s at each service's own rise); the molecular sieve was priced on its 2,831 kg equilibrium capacity rather than the ~32,000 kg a 3.5 m bed holds; and the fermenter was priced at 2,756 m³, a figure matching neither phase 2's 2,489 m³ working volume nor the 2,928 m³ vessel that holds it |
| EBITDA | $28.0M/yr, $0.5600/gal, 14.5 % on investment, 6.9 yr payback, on 23 Oct 2026 Iowa prices, with corn at the USDA plant input price of $4.37/bu |
| Carbon intensity | 54.6 gCO₂e/MJ — 43.1 % below the 96 gasoline baseline; 47.1 with the vacuum column |
| With CO₂ capture | 21.0 gCO₂e/MJ — 78 % below, net of 2.0 MW of compression, and 45Q worth $12.3M/yr over twelve years |
| NPV, P50 | +$7.1M without 45Q (IRR 10.5 %, P(loss) 47.1 %), +$80.9M with it (IRR 16.4 %, P(loss) 19.2 %). Capture compression costs $1.45M/yr for twenty years while the credit runs twelve, and the $85/t rate needs the §45Q(h) wage rules met — otherwise $17/t |
| The price date | decides this more than the design. The same model: with the credit, Oct 2026 Iowa average +$80.9M, Iowa east +$60.7M, December 2026 +$4.1M; without it only the October average clears, at +$7.1M against −$13.1M and −$69.7M. Charge the uncosted capture capital and December goes to −$20.1M to −$39.6M even WITH the credit, so the credit widens the range of weeks that work rather than covering them all. December is run across USDA's whole $1.50–1.89 Iowa range for that week, and its sign turns between $1.75 and $1.84. A spot week is not an investment case; a forward strip is, and this project has none |
| Uncosted | the vacuum column's 2.44 MW compressor and its 3.92 m shell, $12.81M installed, and carbon-capture capital |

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
| 8 Decanter centrifuge | `08-centrifuge-design.xlsx` | `08-centrifuge.ipynb` |
| 9 Virtual experiment | `09-virtual-experiment.xlsx` | `09-virtual-experiment.ipynb` |

## Running the notebooks

```bash
pip install -r requirements.txt
jupyter lab
```

Each notebook is self-contained and runs top to bottom, with its outputs
saved as committed. They need SciPy; they
read nothing from the workbooks, so a notebook and its workbook are two
independent routes to the same numbers, which is how they check each other.

## The bench apparatus

Phase 6 designs a 975 mL stirred tank matched to the 2,000 m³ plant fermenter by
one dimensionless group, θ/τ = 0.0244, so an 8.15 min run reproduces 0.5 to
7.0 hours of a 55 h batch driven by the plant's own computed heat-release
curve. That window contains the heat peak at 6.60 h; an earlier revision ran
only to 5.5 h, stopping at 98.8 % of the way up the curve while claiming the
peak was inside. Fourteen runs of a 2² factorial — each corner twice,
plus six centre points — take about 135 minutes, for a $398 bill of
materials.

The apparatus has not been built. `docs/lab-article.pdf` is written in journal
format with every response in two columns — a prediction from the model, and a
blank for the measurement.

The cooling-water levels are matched to the plant by capacity ratio, not by
what an ice bucket holds: the plant exchanger gives 100 % of peak duty at 22 °C
and 40 % at 28 °C, and 22.6 and 28.2 °C put the bench coil at the same
fractions of its 250 W heater peak. That mattered more than any instrument. At
the old 15 and 24 °C levels — plant-equivalent 14.0 and 23.5 °C — the rig
never reached the zero-margin condition the plant fails at, the curvature was
twelve times smaller, and the error budget was dominated by cooling-water flow.
At the matched levels bath drift dominates instead. But the decisive change is
not a purchase: carrying the run past the heat peak makes every run 30 % longer
and raises the effects and their error together, and at ten runs the curvature
clears on no apparatus at all. Running each corner twice clears it by 36 % on a
thermostat and still by 14 % on a plain bucket, because the two largest terms in
the budget — coil U and heater calibration — are fixed once the rig is
built and only repetition reaches the rest. At these levels controller tuning no longer clears the threshold
at all, which is the same verdict the virtual experiment reaches
independently.

![Bench design](figures/07-bench-design.png)

## The same experiment, run on the model

Because the rig does not exist, the designed experiment was also run on the
plant model itself, with instrument error added so that the factorial analysis
means what it would mean on real hardware: four factors at three levels, 81
design points, run twice.

Controller tuning turns out not to be a lever at all — over a sevenfold range
in λ/θ its effect does not clear the minimum significant effect for any
response. Cooling-water temperature dominates, cooler area is second, and their
interaction is two thirds of the latter: a one-factor sweep puts the knee at
21 °C, and below it area buys nothing. The third best of all 81 points is the
design exactly as drawn, which sits right at that knee with no margin for
warmer water.

![Virtual experiment](figures/09-virtual-experiment.png)

## Water, and the cheapest carbon on the site

Two things the process balance never counted.

**The plant draws 7.8 times the water its process balance shows.** The process
side needs 11,187 kg/hr of fresh make-up. The cooling tower needs 55,410, the
boiler 17,783 and CIP 3,171, for an intake of 87,551 kg/hr — 386 gal/min, 183
million gallons a year, 562 acre-feet. Take out the 14,626 kg/hr of blowdown,
which is discharged rather than evaporated, and consumption is 3.05 gal of
water per gallon of ethanol against the published survey average of 3.0. That
agreement is the best independent check in the whole package: the draw is set
almost entirely by the cooling duty, so a plant-wide heat balance that was
materially wrong could not land on the published figure.

**Selling 37 % of the distillers grains wet is the cheapest carbon available.**
It costs $0.53M/yr — $0.87M of fuel and power saved against $1.39M of revenue
given up — and cuts 3.06 gCO₂e/MJ, which is $43 per tonne of CO₂e avoided
against the $85/t that 45Q pays for capture. It needs no capital at all, where
the vacuum beer column needs a new column, a vacuum system and a compressor.
Against that column it does better than an earlier version of this note
allowed: the column saves 7.5 gCO₂e/MJ net of its compressor, not 9.6, so
37 % wet buys about 40 % of it and 100 % wet, at 8.27, beats it outright —
for no capital. But 100 % wet means no sales outside the truck radius.

An earlier version of this calculation charged the plant freight — a 40-mile
haul for wet against 400 for dried — and made wet sale look like a $5.6M/yr
win. The USDA prices are plant gate, the buyer pays the haul, and the $29 per
dry ton discount on wet grains already is the market's price for the shorter
radius and the spoilage risk. Counting freight as well counts it twice.

## What is assumed, and what is open

Five design-basis inputs — plant size, operating days, corn starch, slurry
solids and glucose-to-ethanol conversion — are provisional and are live input
cells in every workbook. So are the CEPCI index (875, estimated after the index
went behind a paywall at 798.8), the corn oil price, and the upstream emission
factors for gas and grid power. Section 9 of the report lists all of them.

Still to do: converge the columns in Aspen Plus; size the cooling tower, whose
approach temperature is the last assumption behind the 22 °C basis and the
28 °C summer case; heat integrate the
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
