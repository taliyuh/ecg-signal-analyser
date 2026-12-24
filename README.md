<div align="center">

# ecg-signal-analyser

**A screenshot of an ECG goes in. Twelve clean signals and a heart rate come out.**

[![Language](https://img.shields.io/badge/Python-3-3776AB)](https://www.python.org/)
[![Vision](https://img.shields.io/badge/OpenCV-4-5C3EE8)](https://opencv.org/)
[![Signals](https://img.shields.io/badge/SciPy-signal-1F6FEB)](https://scipy.org/)
[![No training](https://img.shields.io/badge/Training-none-1FA27A)](#how-it-works)

<img src="docs/media/hero.webp" width="100%" alt="A tracer sweeps over a twelve-lead ECG screenshot and redraws every lead as a clean signal, then marks the beats and shows 110 beats per minute">

*All 12 leads of `P6_1.JPG`, traced and read: 110 bpm.*

</div>

Medical software often shows an ECG but does not let you export it. This script reads the numbers back **from the pixels**,
one CSV column per lead, ready for any other tool.

<img src="docs/media/numbers.svg" width="100%" alt="12 leads traced from one screenshot; 1 ms time grid in the CSV, 1 658 ms per lead; 60–110 bpm read from the four example screenshots; 0 training plain image processing, every step can be checked">

<div align="center">

[How it works](#how-it-works) · [Does it work?](#does-it-work) · [Limits](#limits) · [Quick start](#quick-start)

</div>

---

## How it works

<img src="docs/media/how-it-works.svg" width="100%" alt="Screenshot, threshold, find the baselines, follow each trace column by column, resample to one millisecond, measure the heart rate.">

### The hard part: waves that overlap

A tall beat reaches into the row above it. Taking “the pixel nearest to the baseline” would jump to the wrong lead.

<img src="docs/media/tracking.svg" width="100%" alt="Two traces overlap in one column. The tracker looks only 24 pixels above and below its last value and takes the nearest bright pixel, so it stays on its own trace.">

### Who decides what

| Question | Answered by | Because |
|---|---|---|
| Where does each lead start? | the rows with the most bright pixels | a trace rests on its baseline most of the time |
| Which pixel belongs to this lead? | the one nearest to the previous value | a signal cannot jump |
| How long is a pixel? | 226 px = 200 ms, measured on the screen | the software always draws at the same scale |
| Which leads give the heart rate? | I, II, V5 and V6, averaged | their peaks are high, and four are safer than one |

---

## Does it work?

| Screenshot | Heart rate |
|---|---|
| `P7_1` | 60.6 bpm |
| `P3_1` | 69.9 bpm |
| `P5_1` | 90.2 bpm |
| `P6_1` | 110.2 bpm |

The tracer was written a second time, independently. On all four screenshots both versions agree **to within half a pixel**,
which is rounding. This is what the program sees, baselines in yellow and signals in purple:

<img src="resources/P6_1_debug.jpg" width="100%" alt="Debug image: detected baselines in yellow and traced signals in purple over the original screenshot">

---

## Limits

- **One screen layout.** It expects 1920×1080 screenshots of one program, with 12 or 14 leads.
- **Four screenshots.** The heart rates are plausible, but there was no reference to compare them with.
- **Height is in pixels**, not millivolts.
- **Not a medical device.** Do not use it for diagnosis.

---

## Quick start

```bash
pip install -r requirements.txt
```

```bash
python3 main.py --input_dir ./images --output_dir ./output_csvs
```

It writes one CSV per screenshot, one row per millisecond, and prints the heart rate.

<details>
<summary><b>What is where</b></summary>
<br>

| | |
|---|---|
| `main.py` | the whole pipeline |
| `images/` | four example screenshots, patient data blacked out |
| `output_csvs/` | what the script makes of them |
| `resources/` | debug images with the detected baselines and traces |

</details>

---

<div align="center">

**More of my work**<br>
[drone-control](https://github.com/taliyuh/drone-control) · [semantic-grasp-sort](https://github.com/taliyuh/semantic-grasp-sort) · [moveit-servo-pose-tracking](https://github.com/taliyuh/moveit-servo-pose-tracking) · [tiago-collision-prediction](https://github.com/taliyuh/tiago-collision-prediction) · [swarm-herding-drone](https://github.com/taliyuh/swarm-herding-drone) · [lol-match-predictor](https://github.com/taliyuh/lol-match-predictor)

</div>
