#!/usr/bin/env python3

import os
import argparse
import cv2
import numpy as np
import pandas as pd
from scipy.interpolate import interp1d
from scipy.signal import find_peaks

# important waves, then all waves
MAIN_FEATS = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"]
ALL_TRACKS = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6", "COI", "HIS d"]

# 200 ms is 226 pixels
PIXELS_TO_MS = 200.0 / 226.0

def preprocess_image(path):
    img = cv2.imread(path)
    if img is None:
        raise FileNotFoundError(f"no such file: {path}")
    # convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # threshold non adaptive since only screenshots
    _, binary = cv2.threshold(gray, 40, 255, cv2.THRESH_BINARY)
    return img, binary

def extract_waveform(full_binary, global_baseline, left, right):
    # extracts single waveform between left and right columns
    w = right - left
    raw_signal = np.zeros(w)
    
    # value from last frame, initially baseline
    last_known_global_y = global_baseline
    
    # max allowed vertical jump between adjacent horizontal columns
    search_radius = 24 

    # loop over every horizontal column in the grid region
    for x_local in range(w):
        global_x = left + x_local
        
        # vertical window centered on previous timestamps value
        scan_top = max(0, last_known_global_y - search_radius)
        scan_bottom = min(full_binary.shape[0], last_known_global_y + search_radius)
        
        # extract that columns strip
        # find rows where the pixel is white
        column_pixels = full_binary[scan_top:scan_bottom, global_x]
        white_rows_local = np.where(column_pixels == 255)[0]
        
        # if at least one pixel exists
        if len(white_rows_local) > 0:
            global_white_rows = scan_top + white_rows_local

            # select  pixel closest to last y          
            target_global_y = global_white_rows[np.argmin(np.abs(global_white_rows - last_known_global_y))]
            last_known_global_y = target_global_y

            # compute signal value
            raw_signal[x_local] = global_baseline - target_global_y
        else:
            # fallback to previous sample and pull tracking y gently back toward the baseline if trace drops out
            raw_signal[x_local] = raw_signal[x_local-1] if x_local > 0 else 0
            last_known_global_y = int(0.95 * last_known_global_y + 0.05 * global_baseline)
            
    return raw_signal

def process_screenshot(image_path):
    img, binary = preprocess_image(image_path)

    # pixels of the actual grid
    top, bottom, left, right = 119, 1039, 37, 1912
    total_height = bottom - top

    # avg height of track if there were 14
    track_height_14 = total_height / 14.0

    # flat region at the beginning
    flat_x_start = left
    flat_x_end   = left + 213

    # from where 13 and 14 wouldve been, check if there are traces of their signals
    has_extra_tracks = False
    for idx in [12, 13]:
        y_start = int(top + idx * track_height_14)
        y_end   = int(top + (idx + 1) * track_height_14)
        strip_bgr = img[y_start:y_end, flat_x_start:flat_x_end]
        blue_mask = (strip_bgr[:, :, 0] > 60) & (strip_bgr[:, :, 1] < 30) & (strip_bgr[:, :, 2] < 30)
        if np.count_nonzero(blue_mask) > 10:
            has_extra_tracks = True
            break

    # set number of tracks
    num_tracks = 14 if has_extra_tracks else 12
    print(f"\n  detected {num_tracks} tracks")

    # choose names from appropriate set
    track_names = ALL_TRACKS if num_tracks == 14 else MAIN_FEATS

    # for visual debugging only
    debug_canvas = img.copy()
    data = {}
    max_len = 0

    # for each row in the zone count white pixels since baselines produce many white horizontally
    flat_zone_full = binary[top:bottom, flat_x_start:flat_x_end]
    row_sums_full = np.sum(flat_zone_full == 255, axis=1)

    # minimum distance between consecutive baselines, rather liberal
    min_peak_dist = max(25, int(total_height / (num_tracks * 3)))

    # find rows with most white pixels in abs coordinates, ignore small noise, peaks must be separated by min distance
    white_peaks, white_props = find_peaks(row_sums_full, height=15, distance=min_peak_dist)
    white_baselines = top + white_peaks
    white_heights = white_props['peak_heights']

    all_baseline_ys = np.array(white_baselines)
    all_baseline_str = np.array(white_heights)

    # select only strongest if too much detected
    if len(all_baseline_ys) > num_tracks:
        strongest_idx = np.argsort(all_baseline_str)[::-1][:num_tracks]
        all_baseline_ys = all_baseline_ys[strongest_idx]

    # sort baselines from top to bottom
    baselines = sorted(int(y) for y in all_baseline_ys)


    print("\n  [LEAD EXTRACTION]")

    # iterate through detected rows. skip the non-main ones
    for i in range(num_tracks):

        global_baseline = baselines[i]
        feat_name = track_names[i]

        if feat_name not in MAIN_FEATS:
            continue

        # extract waveform for this lead
        signal = extract_waveform(binary, global_baseline, left, right)
        
        print(f"    Lead {feat_name:5s}: min={np.min(signal):5.1f} px, max={np.max(signal):5.1f} px (Global Baseline Y={global_baseline})")

        # debug image
        pts = []
        for x_local in range(len(signal)):
            global_x = left + x_local
            global_y = global_baseline - int(signal[x_local])
            pts.append([global_x, global_y])
        pts = np.array(pts, dtype=np.int32).reshape((-1, 1, 2))
        cv2.polylines(debug_canvas, [pts], isClosed=False, color=(255, 0, 255), thickness=2)
        cv2.line(debug_canvas, (left, global_baseline), (right, global_baseline), (0, 255, 255), 1)
        cv2.putText(debug_canvas, f"{feat_name} baseline", (left + 10, global_baseline - 5), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)

        data[feat_name] = signal
    if len(signal) > max_len:
        max_len = len(signal)

    # for I and V6 estimate bpm
    bpm_values = []
    for lead_name in ["I", "II", "V5", "V6"]:
        if lead_name in data:
            lead_signal = data[lead_name]

            # detect peaks with min 250 ms distance
            peaks, _ = find_peaks(lead_signal, height=15, distance=250.0 / PIXELS_TO_MS)
            if len(peaks) >= 2:
                # calculate avg distance then convert to bpm
                distances = np.diff(peaks)
                avg_distance = np.mean(distances) * PIXELS_TO_MS
                lead_bpm = 60000 / avg_distance
                bpm_values.append(lead_bpm)
    
    if len(bpm_values) > 0:
        bpm = np.mean(bpm_values)
        print(f"    bpm is {bpm}")
    else:
        print(f"    not enough peaks to calculate bpm")

    if not data:
        print("  ERROR: no valid leads extracted")
        return None

    # debug image save
    debug_out_path = os.path.splitext(os.path.basename(image_path))[0] + "_debug.jpg"
    cv2.imwrite(debug_out_path, debug_canvas)
    print(f"\n  debug image saved to {debug_out_path}")

    # create time grid 1ms 
    pixel_indices = np.arange(max_len)
    time = pixel_indices * PIXELS_TO_MS
    max_time = int(np.floor(time[-1]))
    time_grid = np.arange(0.0, max_time + 1, 1.0)

    # for each lead create linear interpolator and evaluate on the 1ms grid
    output_df = pd.DataFrame({"time_ms": time_grid})
    for feature in MAIN_FEATS:
        if feature in data:
            sig = data[feature]
            t_raw = time[:len(sig)]
            interp_func = interp1d(t_raw, sig, kind='linear', fill_value='extrapolate')
            interp_vals = interp_func(time_grid)
            # round to the nearest integer
            output_df[feature] = np.round(interp_vals).astype(int)
        else:
            # give missing leads 0
            output_df[feature] = 0

    return output_df

def main():
    # two mandatory args
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_dir", required=True)
    parser.add_argument("--output_dir", required=True)
    args = parser.parse_args()

    # create output dir if not exists
    os.makedirs(args.output_dir, exist_ok=True)

    # iterate through all images
    for file_name in os.listdir(args.input_dir):
        if file_name.lower().endswith(('.jpg', '.jpeg', '.png')):
            input_path = os.path.join(args.input_dir, file_name)
            print(f"\nprocessing: {file_name}")
            try:
                result_df = process_screenshot(input_path)
                if result_df is not None:
                    csv_name = os.path.splitext(file_name)[0] + ".csv"
                    output_path = os.path.join(args.output_dir, csv_name)
                    result_df.to_csv(output_path, index=False)
                    print(f"saved to {output_path}")
                else:
                    print(f"WARNING no output for {file_name}")
            except Exception as e:
                print(f"error: {e}")

if __name__ == "__main__":
    main()