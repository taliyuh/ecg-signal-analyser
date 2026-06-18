# Extraction of Digital ECG Signals from Screen Recordings

## Project Goal

The goal of this project was to develop a program that, based on a screenshot from medical software, extracts the ECG signal for each measurement channel.

![Example result](/resources/P3_1_debug.jpg)
## Running the Script

To run the script, provide in the terminal the location of the screenshots to process and the folder where the `.csv` files should be saved (if it does not exist, the program will create it). Example command:

```bash
python3 main.py --input_dir ./images --output_dir ./output_csvs
```

Remember to install the required dependencies:

```bash
pip install -r requirements.txt
```

## How does the Script Works
1. ### Screenshot Preprocessing

Since the input data is of good quality (no need to remove shadows, transform the image, etc.), only minimal processing is required. The image is converted to grayscale and then thresholded.

2. ### Baseline Detection

Because screenshots from the software are uniformly formatted, fixed frame coordinates are used. First, the script detects whether 12 or 14 signals are present. Then, for each row, the number of white pixels is counted. Rows with the highest counts are considered baselines, and they are sorted from top to bottom to match the order of signal labels. Based on these baselines, the signal value for each one is computed.

3. ### Signal Extraction

For each step, the previous signal value is stored. A maximum step value (i.e., the maximum change allowed between two consecutive samples) is defined. Then, columns that contain at least one white pixel within the ± step range are selected. The pixel whose value is closest to the previous step's value is chosen as the next valid value. This approach accounts for overlapping wave regions (in extreme cases, a signal may be closer to another signal's baseline than its own), so simply picking the pixel nearest to its baseline would lead to mismatches.

4. ### Converting Samples to Milliseconds

Based on a reference image, it was determined that 200 milliseconds correspond to 226 pixels on the screenshot. A grid with 1 ms step is created, and a linear interpolator is used to map the pixel‑based signals onto this grid. Results are rounded to the nearest integer.

5. ### BPM Calculation

BPM (beats per minute) is calculated from leads I, II, V5, and V6. Lead II is the standard for heart rhythm assessment because its main electrical axis is almost perfectly aligned with that lead. However, in some cases the local maxima of lead II are barely above the baseline, so other leads are also considered. This is especially true for V6, a precordial lead that directly faces the lateral wall of the left ventricle – the thickest part of the myocardium, which typically yields high and sharp peaks. Using four leads also improves robustness against noise.

In each selected lead, local maxima at least 15 pixels high and at least 250 pixels apart (≈280 ms, corresponding to a difficult‑to‑achieve heart rate of 214 BPM) are detected. If at least two maxima are found for a lead, the average distance between them is computed to derive BPM. The BPM values from leads where calculation succeeded are then averaged and printed to the console.
Script Outputs

The script can save a debug preview showing the baseline detection and signal extraction:

https://./P5_1_debug.jpg

The extracted signals are drawn in purple, and the detected baselines in yellow.

The console also outputs the number of detected signals, details about them, and the calculated BPM.

BPM results for the training set images:
```bash
    P3_1.JPG: 69.90

    P5_1.JPG: 90.16

    P6_1.JPG: 110.24

    P7_1.JPG: 60.60
```

![Example result](/resources/P7_1_debug.jpg)


All results fall within a reasonable range (60–120 BPM), suggesting the correctness of the approach.

Signal values at each time step are saved to `.csv` files.