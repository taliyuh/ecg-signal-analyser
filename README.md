<div align="center">

# ecg-signal-analyser

**A screenshot of an ECG goes in. Twelve clean signals and a heart rate come out.**

[![Python 3](https://img.shields.io/badge/Python-3-3b6a67?style=flat-square&labelColor=1f2328)](https://www.python.org/)
[![OpenCV 4](https://img.shields.io/badge/OpenCV-4-3b6a67?style=flat-square&labelColor=1f2328)](https://opencv.org/)
[![SciPy signal](https://img.shields.io/badge/SciPy-signal-3b6a67?style=flat-square&labelColor=1f2328)](https://scipy.org/)
[![Training none](https://img.shields.io/badge/Training-none-3b6a67?style=flat-square&labelColor=1f2328)](#how-it-works)

[How it works](#how-it-works) · [Results](#results) · [Limits](#limits) · [Quick start](#quick-start)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/hero-dark.webp">
  <img src="docs/media/hero-light.webp" width="100%" alt="A tracer sweeps over a twelve-lead ECG screenshot and redraws every lead as a clean signal, then marks the beats and shows 110 beats per minute">
</picture>

<div align="center">

*All 12 leads of `P6_1.JPG`, traced and read: 110 bpm.*

</div>

Medical software often shows an ECG but does not let you export it. This script reads the numbers back **from the pixels**:
one CSV column per lead, one row per millisecond, ready for any other tool.

---

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/system-dark.svg">
  <img src="docs/media/system-light.svg" width="100%" alt="Block diagram. A screenshot is thresholded, the baseline of every lead is found, each trace is followed column by column, and pixels are rescaled to milliseconds. The result is a CSV file. Peaks in leads I, II, V5 and V6 give the heart rate.">
</picture>

It is plain image processing without any training, so every step can be checked.

### The hard part: waves that overlap

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/media/tracking-dark.svg">
  <img src="docs/media/tracking-light.svg" width="100%" alt="Real pixels of the screenshot P3_1. The wave of lead V4 dips to the baseline of lead V5. In the marked column the pixel nearest to the baseline belongs to V4. The tracker looks only 24 pixels above and below its last value, so it takes the pixel of V5.">
</picture>

A tall beat reaches into the row above or below. Taking “the pixel nearest to the baseline” would jump to the wrong lead.

---

## Results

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
[drone-control](https://github.com/taliyuh/drone-control) · [precise-manipulation](https://github.com/taliyuh/precise-manipulation) · [semantic-grasp-sort](https://github.com/taliyuh/semantic-grasp-sort) · [moveit-servo-pose-tracking](https://github.com/taliyuh/moveit-servo-pose-tracking) · [tiago-collision-prediction](https://github.com/taliyuh/tiago-collision-prediction) · [swarm-herding-drone](https://github.com/taliyuh/swarm-herding-drone) · [lol-match-predictor](https://github.com/taliyuh/lol-match-predictor)

</div>
