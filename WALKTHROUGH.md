# Walkthrough – how the project was decided on

For the team. It explains **why** the pipeline and dashboards look the way they do, so each of us
can defend them at the oral exam and write our part of the report.

Related documents:
- [RESEARCH_QUESTIONS.md](RESEARCH_QUESTIONS.md): the options and the chosen one.
- [CLEANING.md](CLEANING.md): the cleaning steps.
- [GOLD.md](GOLD.md): the gold-table decisions.
- [README.md](README.md): how to run everything.

---

## 1. How we got here (for the report's "design process" section)

The brief asks for "we did this, then this, then went back". This is that story.

1. **First direction: EU regional siting.** We started with Eurostat NUTS-2 indicators for a European Commission investment dashboard and built a first prototype. We then switched to a dataset closer to the brief's spatio-temporal requirement.
2. **New dataset, first question rejected.** The Berkeley Earth data holds **temperature only**, so a first idea about electricity mixes and carbon intensity could not be answered.
3. **A warming question, built as scripts.** A first single-user version (warming by place and season, for EEA analysts) tested the ideas that survived:
   - grid cells instead of cities;
   - anomalies against 1951–80;
   - seasonal warming rates;
   - k-means groups;
   - four linked views.
4. **Team pipeline.**
   - A teammate explored and cleaned all Berkeley Earth files (`Exploration.ipynb`, `Cleaning.ipynb`).
   - We rebuilt everything as notebooks on top of that cleaning, plus `dashkit/`, a small shared package, so every dashboard looks and behaves the same.
5. **Four research options → Option A.** `RESEARCH_QUESTIONS.md` compared four options. We chose **A, "Do trends and extremes cluster alike?"**, because it splits the work most evenly:
   - R1: how fast;
   - R2: how extreme;
   - R3: why there.

   The audience became **science journalists and climate communicators**.
6. **The shared basis was redesigned for Option A.** One monthly anomaly table now serves all three requirements (`Gold_Shared.ipynb`). Each member derives their own measures in their own gold notebook, so we don't edit the same file.
7. **Problems found and fixed along the way.** Each one is a defensible "we checked" story:
   - The first clustering accidentally included the 2010s, which hold only 3 years. Fixing it changed the best k from 4 to **3**.
   - Plotly 7 compresses numeric arrays, which silently broke click selection. We fixed it with `linking.ids()` in `dashkit`.
   - A very short brushed period gave absurd rates (−4 °C/decade over 2 years). The R1 dashboard now widens periods to at least 10 years and says so.

---

## 2. Research question, users and requirements

**Research question:** *How has warming since 1900 changed both typical and extreme temperatures across European cities, and do places that warm in similar ways also show similar changes in extremes?*

**Users:** science journalists and climate communicators. They need:
- defensible numbers, such as "this region warmed X °C per decade";
- pictures the public already understands, such as warming stripes and maps;
- the ability to find a local story: a place, a season, a period.

| Req | Owner | User task | Gold | Dashboard | Status |
|---|---|---|---|---|---|
| R1 | Member 1 | Compare how fast places warmed since 1900, by season; see which places warmed alike | `Gold_R1_Trends` | R1 card + `Dashboard_R1_Trends` | **done** |
| R2 | Member 2 | See how often extreme warm and cold months occur over time and where; cluster places by extreme profile | `Gold_R2_Extremes` | R2 card | skeleton |
| R3 | Member 3 | Check whether the trend and extreme clusters follow geography (north–south, west–east) | `Gold_R3_Geography` | R3 card + `Dashboard_R3_Geography` | **done** |

**Storyline:** Europe is warming (R1) → extremes shift too (R2) → do the two cluster maps agree? (R1 + R2) → does geography explain why? (R3) → drill down to one place.

---

## 3. Data pipeline: raw → clean → gold → dashboards

```
Data/*.csv (raw Berkeley Earth, ~600 MB)
   │  Exploration.ipynb   findings only
   │  Cleaning.ipynb      drop missing, fix country aggregates, numeric coordinates, grid_id …
   ▼
Data/clean/ (all countries, ~620 MB, not committed)
   │  Gold_Shared.ipynb   Europe 1900-2013, one row per grid cell, monthly anomaly vs 1951-80
   ▼
Data/gold/cells.csv + monthly.csv (shared basis, committed)
   ├─ Gold_R1_Trends.ipynb     → r1_seasonal.csv, r1_trends.csv   (Member 1)
   ├─ Gold_R2_Extremes.ipynb   → r2_*.csv                         (Member 2, to build)
   └─ Gold_R3_Geography.ipynb  → r3_geography.csv, r3_normals.csv (Member 3; reads R2 once built)
   ▼
Dashboard_Team.ipynb (one linked page, all requirements)
Dashboard_R1_Trends.ipynb (R1 in depth)   Dashboard_R3_Geography.ipynb (R3 in depth)
```

The brief asks for "clustering, segmentation, classification or normalization". The table names the technique and where it happens:

| Technique | Where | One-sentence use |
|---|---|---|
| Aggregation / deduplication | Gold_Shared, step 2 | Cities that share a Berkeley Earth grid cell are merged, so no area counts twice. This is the non-standard step worth explaining. |
| **Normalisation** | Gold_Shared, step 3 | Each temperature becomes an anomaly against that cell's own 1951–80 mean for the same calendar month. |
| **Segmentation** | Gold_R1, step 1; Gold_R3, step 2; the dashboards | Months are grouped into seasons; years into decades and user-brushed periods; places into latitude, longitude and continentality bands. |
| **Clustering** | Gold_R1, step 3 (R2 will add its own) | k-means on decade paths, with k chosen by silhouette. |
| Classification (R2) | Gold_R2 | Months are labelled extreme warm, extreme cold or normal. |

The data is **spatio-temporal** (latitude and longitude × 114 years of months) and **multidimensional** (cell × year × month or season). It is **multivariate** in its derived measures: temperature, anomaly, uncertainty, rates per season, clusters, continentality (annual temperature range), and extreme counts (R2).

---

## 4. The dashboards and how they connect

All dashboards are built from `dashkit/`:
- `theme`: colour-blind-safe colours plus a shape and line style per category;
- `layout`: accessible chart cards with a caption, and a status line;
- `linking`: shared place selection and time period.

### `Dashboard_Team.ipynb`: the one linked page the brief asks for

| Card | Owner | Shows | Interaction |
|---|---|---|---|
| Map | shared | Mean anomaly in the chosen period; shape = trend cluster | click = select a place |
| R1 | Member 1 | Yearly anomaly per trend cluster | **time brush**: drag horizontally |
| R2 | Member 2 | *Placeholder*: monthly anomalies (to become extreme counts) | **time brush** |
| R3 | Member 3 | Geography plane: continentality (west–east) against latitude (north–south); shape = trend cluster | box-select places |

- **Shared state:** one store holds the **selected places** and another the **period**. Every card reads both, so there is one map and one time brush for the whole team, as the research-question document asks.
- **Status line:** states the current filters in words.
- **Replacing a placeholder:** a member edits only their view function and keeps its signature.

### `Dashboard_R1_Trends.ipynb`: R1 in depth (Member 1)

It has five views, one per user task:
- **T1:** a full-width timeline, which is the **time brush**.
- **T2:** a map of warming rates.
- **T3:** warming stripes.
- **T4:** winter against summer rate.
- **T5:** trend-cluster paths.

When the user brushes a period, **every warming rate on the page is recalculated for that period**. The question then becomes "how fast did places warm between 1980 and 2012?". The status line reads the answer aloud in a sentence, for example:

> Whole year, all of Europe, 1980-2012: places warmed by a median +0.39 °C per decade (range +0.17 to +0.59); winters warmed faster than summers in 12% of places.

### `Dashboard_R3_Geography.ipynb`: R3 in depth (Member 3)

Port **8053**; the team dashboard's *Geography* button opens it and its *Team dashboard* button goes back, carrying the filters both ways. It has six views, one per user task:
- **G1:** a map coloured by continentality, shape = cluster.
- **G2:** the geography plane, continentality against latitude (the same view as the team card).
- **G3:** stacked bars, the cluster mix per latitude, longitude or continentality band.
- **G4:** each place's warming rate, or its rise in warm-extreme months, against the chosen geography measure, with a fit line and Spearman ρ.
- **G5:** the yearly temperature cycle (1951–80 normals) per cluster.
- **G6:** each trend cluster split by extreme cluster: do the two cluster maps agree?

**Controls follow one rule: a control in the top bar changes every chart; a control inside a card changes only that card.**
- **Top bar:** *Group places by*, how they warmed (R1's trend clusters) or how their extremes changed (R2's extreme clusters), plus country, *Clear places* and *Team dashboard*. R3 has no groups of its own: its requirement is to test whether R1's and R2's groups follow geography, so this switch chooses which one is tested. G6 always compares both and says so.
- **G3 card:** *Bands of* latitude, longitude or continentality.
- **G4 card:** *Compare* (warming since 1900 in the whole year, winter or summer, or the rise in warm-extreme months) *against* a geography measure.
- **Why there is no season in the top bar:** only G4 uses a season, so it became one of G4's *Compare* choices. An earlier version had season, measure and outcome in the top bar; most charts ignored them, which made the page look broken. A hidden field still carries the team dashboard's season both ways, as in the R2 dashboard.

Places are selected by map clicks or by box-selecting in G2 or G4. There is no time brush, because geography does not change over time; a hidden period store keeps the team's period for the way back. The status line states the answer, for example:

> Trend clusters (R1), all of Europe: latitude explains 52% and continentality 52% of the differences between clusters (η²). Summer (Jun-Aug) warming since 1900 vs latitude: ρ = -0.72 (strongly negative).

---

## 5. R1 design rationale (Member 1)

For each view: what it shows, why, the alternatives considered, and why they were rejected. The brief asks for at least one alternative per view.

### T1 · Timeline (the time brush)
- **Shows:** the yearly anomaly per trend cluster. The selection gets its own line, with a dashed least-squares trend for the chosen period.
- **Why:** the honest, uneven shape (warm 1930s, cool 1960s–70s, steep rise after 1980) is what a straight-line rate hides. Showing it next to the rate keeps the rate honest.
- **Alternatives:**
  - **One line per place (211 lines).** Rejected: overplotting.
  - **A Europe-only average.** Rejected: it hides the differences between clusters.

### T2 · Map of warming rates
- **Shows:** each grid cell coloured by its rate (°C/decade) in the chosen period, on a diverging scale centred on 0, because short periods can show cooling. Shape = trend cluster.
- **Projection:** equal-area, so the north is not inflated.
- **Alternatives:**
  - **A choropleth by country.** Rejected: it hides differences within countries, for example between north and south Russia.
  - **Small multiples per decade.** Rejected: too small at 211 points; the time brush replaces them.
- **Honest scales:** the colour range adapts to the period, because rates over 1980–2012 are about 4× those since 1900, and the legend states the values. The trade-off is that colours are not comparable between periods; the status line gives the numbers.

### T3 · Warming stripes
- **Shows:** rows are countries (north at the top), columns are years, colour = anomaly. With a country filter, the rows become that country's places. The selection adds a row; the period is outlined.
- **Why:** Ed Hawkins' format is familiar to the public, which suits our journalist users and the brief's visual-literacy point. It shows 36 countries × 114 years without overplotting.
- **Alternative:** a line chart with 36 lines. Rejected: overplotting, and it needs a legend.

### T4 · Winter against summer
- **Shows:** a scatter of winter against summer rate in the chosen period, on equal axes, with a "winter = summer" diagonal and labelled halves.
- **Why:** the research question asks "by season". The diagonal turns that into "which side of the line is the point on?".
- **Alternatives:**
  - **Grouped bars per place.** Rejected: 211 pairs of bars won't fit.
  - **A map of winter minus summer.** Rejected: it loses the size of each rate. It could be a future view.

### T5 · Trend clusters
- **Shows:** the decade path of each k-means cluster, with colour, line style **and** marker. These are exactly the vectors the clustering compared, so the view shows *why* places were grouped together.
- **Alternatives:**
  - **A dendrogram.** Rejected: hard to read for non-experts, and it shows how groups merge, not what their warming looks like.
  - **Parallel coordinates over 211 places.** Rejected: overplotting.
- **Wording:** clusters show similarity, not cause; the caption says so.

### Rules applied to every R1 view
- **Rates need at least 10 years.** Shorter brushes are widened, and the status line explains why.
- **Fixed definitions.** The "since 1900" default period is the one the research question names, and the baseline is always 1951–80.

---

## 5b. R3 design rationale (Member 3)

**The key decision: west–east is measured as continentality, not only longitude.** The research question says "Atlantic vs. continental", which is about the ocean's influence, not a meridian. The annual temperature range measures exactly that: the ocean damps the seasonal cycle. It follows longitude (ρ = +0.88) but also separates places at the same longitude: Trondheim (9° E) is maritime (14 °C), Oslo (10° E) is not (21 °C). One honest nuance: Norway's maritime coast still belongs to T3, so in the far north latitude outweighs the Atlantic. Longitude stays available in G3 and G4. Conrad's continentality index was rejected because it divides by sin(latitude), mixing north–south into the west–east measure.

### G1 · Map coloured by continentality
- **Shows:** where Europe is maritime (dark) and continental (yellow); the cluster as shape. Where shapes change where colours change, the clusters follow the Atlantic–continental gradient.
- **Colour:** the team's sequential heat scale (Palette C): dark = maritime, bright = continental. Sequential, because continentality runs from small to large with no meaningful midpoint.
- **Alternatives:**
  - **Colour = cluster, no continentality.** Rejected: the shared map already shows clusters; this view must show the geography they are compared with.
  - **A choropleth of continentality by country.** Rejected: Russia and France each span maritime and continental parts.

### G2 · Geography plane (continentality × latitude), also the team card
- **Shows:** R3's two directions as two axes. Clusters in separate corners follow geography; overlap means they do not. Dotted lines mark the band limits.
- **Why not latitude × longitude?** That plane *is* the map (G1). Replacing longitude by continentality turns position into climate.
- **Alternatives:**
  - **The placeholder: warming rate against latitude.** Rejected: T1 and T2 sit at the same latitudes, so it could not show the west–east split, which is half of the answer.
  - **Box plots of latitude per cluster.** Rejected: one direction at a time, and no single places to select.

### G3 · Cluster mix per band (100 % stacked bars)
- **Shows:** for each band (south / centre / north, west / centre / east, maritime / transitional / continental) the share of places in each cluster, with counts. The caption gives η².
- **Why:** gives the quotable numbers ("49 of 54 maritime places are T1") and an effect size, not just a picture.
- **Accessibility:** hatching repeats the colour; counts are written in the bars.
- **Alternatives:**
  - **A heatmap cross-table.** Rejected: colour intensity is harder to compare than bar length.
  - **Grouped bars.** Rejected: part-to-whole is the question, which stacked 100 % bars show directly.

### G4 · Warming rate or rise in extremes against a geography measure
- **Shows:** whether the *pace* of warming (R1, per season) or the *rise in warm-extreme months* (R2) follows geography. A dashed fit line and Spearman ρ.
- **Key findings:** summer warming falls with latitude (ρ = −0.72); winter warming rises with continentality (ρ = +0.68); but the rise in warm extremes *falls* with continentality (ρ = −0.68). Inland places warmed fastest yet gained the fewest warm extremes, because their temperatures swing so much that the same warming crosses their own 90th percentile less often.
- **Alternatives:**
  - **A map of rates.** Rejected: R1's T2 already shows it; a scatter shows the *relation* with one geography measure.
  - **Pearson r.** Rejected: the relation is curved (continental places speed up steeply above about 25 °C).
- **Wording:** the caption says a relation shows where it warmed faster, not why.

### G5 · Yearly cycle per cluster
- **Shows:** the 1951–80 average temperature of each cluster, month by month, and its annual range in the legend.
- **Why:** turns "continentality" into the year a reader knows: mild winters by the Atlantic, cold winters and hot summers inland. This serves the brief's visual-literacy point.
- **Alternative:** a polar (circular) year chart. Rejected: less familiar, and it makes the amplitude harder to compare.

### G6 · Agreement of trend and extreme clusters
- **Shows:** one bar per trend cluster, split by extreme cluster, with Cramér's V in the caption. This is the second half of the research question: do places that warmed alike also change alike in extremes?
- **Finding:** partly (V = 0.56). The continental south-east (T2) and the maritime west (T1) agree; the north-east (T3) splits between E1 and E2.
- **Colours:** extreme clusters use green, white and grey, exactly as in the R2 dashboard, so E1 looks the same everywhere.
- **Alternatives:**
  - **Two maps side by side.** Rejected: the reader has to compare 211 points by eye; the bars count them.
  - **A heatmap of the cross-table.** Rejected: colour intensity is harder to read than bar length, and the colour channel is already used for the clusters.

### Rules applied to every R3 view
- **Same baseline:** continentality uses the same 1951–80 normal as the anomalies.
- **Same look as the team:** Palette C via `dashkit.theme`; extreme clusters styled as in R2; filters carried between dashboards via `dashkit.linking`.

---

## 6. Accessibility (brief: vision, visual literacy, age)

- **Colour vision:**
  - Anomalies and rates use a blue-to-red scale, which stays readable for red-green colour blindness.
  - Clusters use Okabe-Ito colours **plus** a shape and a line style, so they never rely on colour alone.
  - The palette check passes for protanopia and deuteranopia. Blue and green are close under tritanopia, which is why shapes are also used.
- **Contrast:** every text and mark colour passes WCAG AA (≥ 3:1 for marks) on white.
- **Screen readers:**
  - Every chart is an HTML `<figure>` with a caption.
  - The status line is announced whenever it changes (`role="status"`, `aria-live`).
  - Controls have labels.
- **Visual literacy:**
  - Each view's subtitle is the question it answers.
  - The status line gives the answer as a sentence.
  - Familiar formats: warming stripes and maps.
  - R1/T4 label the halves of the plot; R3/G2 labels the maritime, transitional and continental bands.

---

## 7. Example use case (R1, for the report's "use cases" section)

All numbers below come from the dashboard. Add a screenshot of each step.

1. **Open `Dashboard_R1_Trends`** (whole year, 1900–2013): places warmed by a median **+0.11 °C/decade** (range +0.06 to +0.18). Winters warmed faster than summers in 33% of places.
2. **Brush 1980–2012 on the timeline:** the median rate rises to **+0.39 °C/decade** (range +0.17 to +0.59), about 3.5× the century rate, so warming accelerated. Winters warmed faster in only **12%** of places, so recent warming is led by summers.
3. **Box-select the T3 points** (Russia, Poland, Germany) in the season scatter: their median rate over 1980–2012 is +0.42 °C/decade. The selection's trend line on the timeline confirms it.
4. **Across clusters since 1900:**
   - T2 (Russia, Ukraine, Romania) warmed fastest in winter (median 0.148 °C/decade);
   - T1 (Spain, France, Italy) warmed fastest in summer (0.135).

   This is a seasonal story a journalist can localise.

### Example use case (R3)

1. **Open `Dashboard_R3_Geography`** (trend clusters, whole year): latitude explains 52% and continentality 52% of the differences between clusters. G2 shows three areas: T1 on the maritime left, T3 at the top right, T2 at the bottom right.
2. **G3, bands of continentality:** 49 of the 54 maritime places are T1; only 1 of the 82 continental places is. Switch G3 to longitude: all 51 places west of 5° E are T1.
3. **G4, compare summer warming against latitude:** ρ = −0.72. The south warmed fastest in summer. **Compare winter warming against continentality:** ρ = +0.68. Inland places warmed fastest in winter.
4. **Box-select the continental north-east in G2** (annual range above 24 °C, north of 55° N): 20 places, all T3. G5 shows their January normal near −10 °C against about +4 °C for T1. That is the room continental winters have to warm.
5. **Group places by how their extremes changed (R2):** latitude now explains only 31 %, continentality 62 %. **G4, compare the rise in warm extremes against continentality:** ρ = −0.68. Inland places warmed fastest but gained the fewest warm-extreme months.
6. **G6:** T2 is almost all E1 and T1 almost all E2/E3, but T3 splits (Cramér's V = 0.56). The answer to the research question is "partly", and geography says where.

---

## 8. Brief checklist and what's left

| Brief asks for | Status |
|---|---|
| Spatio-temporal, multivariate data; clustering / segmentation / normalisation | ✅ Section 3 |
| One RQ, ≥ 1 requirement per member, one storyline | ✅ Section 2 (R2 to build) |
| Domain users and literature | ✅ Journalists and communicators; add references for R2 |
| Linked views, brushing, filters | ✅ Shared place selection + time brush (Section 4) |
| Accessibility | ✅ Section 6 |
| Alternatives per view | ✅ R1 (Section 5), R3 (Section 5b); R2 to add |
| Five Design Sheets | ⬜ Each member sketches their views; sheets 2–4 can use the rejected alternatives |
| Report (2–4 pages, double column), use case + snapshot | ⬜ Sections 1, 3, 5, 7 are drafts |
| Video ≤ 4 min; zip + PDF to DigitalEksam by **22 Dec, 08:00** | ⬜ |

**Next steps per member:**
- **Member 2:** fill in `Gold_R2_Extremes.ipynb` (extreme definition → counts → E-clusters), then replace `r2_view` in `Dashboard_Team`.
- **Member 3:** done, including R2's extreme clusters. Rerun `Gold_R3_Geography.ipynb` whenever R1 or R2 change their gold tables.
- **Everyone:** write a section in `GOLD.md` for each new decision.

---

## 9. Questions to expect at the exam (R1 and the shared parts)

- **"Why anomalies, not temperatures?"** Temperatures mostly show climate zones and seasons. Anomalies show change and make Lisbon and Moscow, January and July, comparable.
- **"Why grid cells, not cities?"** Berkeley Earth gives every city its grid cell's series, so cities in one cell are identical. Counting them separately would overweight dense areas.
- **"Why k = 3?"** It had the best silhouette of 3, 4 and 5 (0.39). The clusters also differ by season, which the clustering never saw: T1 summer-led, T2 winter-led. That is independent evidence they are meaningful.
- **"Isn't a straight-line rate misleading?"** It summarises pace for comparison. The timeline shows the real shape next to it, and the time brush lets the user measure any period of 10 or more years.
- **"Why does the data stop in 2013?"** That is where the Berkeley Earth release ends. We use complete years and seasons only. Updating to ERA5 or a newer Berkeley Earth release is the first extension.
- **"Why continentality, not longitude?" (R3)** The question is "Atlantic vs. continental": the ocean's influence, not a meridian. The annual temperature range measures that influence directly; it follows longitude (ρ = +0.88) but also separates places at the same longitude, such as Trondheim and Oslo. Longitude is still offered in G3 and G4.
- **"How do you know the clusters follow geography and it isn't chance?" (R3)** η² ≈ 0.5 for both directions (Kruskal–Wallis p < 10⁻²⁴), and the cross-tables are near-clean: all 51 places west of 5° E are T1. The clustering never saw coordinates, only temperature paths, so the geographic split is independent evidence. The p-values are optimistic because neighbouring cells are correlated, so the argument rests on η² and the tables.
- **"Inland places warmed fastest, so why did they get the fewest new warm extremes?" (R3)** An extreme month is defined against the place's own 1951–80 spread (R2). Continental temperatures swing widely from year to year, so the same warming crosses that place's 90th percentile less often; by the steady Atlantic, a small warming already makes warm extremes common.
- **"Why several dashboards?" The team page answers the whole research question in one linked view (the brief's coherent storyline). The R1 and R3 pages are the in-depth tools for one requirement each. Both use the same data and `dashkit`.

## 10. Limits and future work

- **Limits:**
  - temperature only;
  - the data ends in 2013;
  - grid cells, not stations, so no urban heat island;
  - straight-line rates;
  - no distance-to-coast (R3 note).
- **Future work:**
  - newer data;
  - precipitation or heat-index data;
  - a winter-minus-summer map;
  - an uncertainty view (Option B's idea).

## References (verify before citing)

- Rohde, R. et al. (2013). Berkeley Earth Temperature Averaging Process. *Geoinformatics & Geostatistics: An Overview*. (data)
- Hawkins, E. (2018). *Warming stripes*, showyourstripes.info. (T3 format)
- Roberts, J. C., Headleand, C., Ritsos, P. D. (2016). Sketching designs using the Five Design-Sheet methodology. *IEEE TVCG* 22(1). (design method)
- Munzner, T. (2014). *Visualization Analysis and Design*. CRC Press. (tasks, marks, channels)
- Shneiderman, B. (1996). The eyes have it. *IEEE Symposium on Visual Languages*. (overview first, zoom and filter, details on demand)
- Okabe, M., Ito, K. (2008). *Color Universal Design*. (colour-blind-safe palette)
- Conrad, V. (1946). Usual formulas of continentality and their limits of validity. *Trans. Am. Geophys. Union* 27(5). (continentality index, R3)
- Rousseeuw, P. J. (1987). Silhouettes. *J. Comput. Appl. Math.* 20. (choice of k)
- W3C (2018). *WCAG 2.1*. (contrast, text alternatives)
