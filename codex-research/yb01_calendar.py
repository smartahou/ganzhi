"""Generate E-YB01's prospective calendar from a local JPL SPK, without rain data."""

import argparse
from datetime import date, datetime, timedelta, timezone
import hashlib
import json

import numpy as np
from jplephem.spk import SPK


UTC = timezone.utc
HONG_KONG = timezone(timedelta(hours=8))
GRID_START = datetime(2026, 12, 10, tzinfo=UTC)
GRID_STOP = datetime(2030, 1, 23, tzinfo=UTC)
WINDOW_START = date(2027, 1, 1)
WINDOW_STOP = date(2029, 12, 31)
STAR_RA = (4 + 35 / 60 + 55.23907 / 3600) * 15
STAR_DEC = 16 + 30 / 60 + 33.4885 / 3600
LIGHT_SPEED_KM_S = 299792.458


def moon_angles(kernel, utc, utc_offset_seconds):
    tt = 2440587.5 + (utc + 69.184 + utc_offset_seconds) / 86400
    anomaly = np.deg2rad(357.53 + 0.9856003 * (tt - 2451545.0))
    tdb = tt + (0.001658 * np.sin(anomaly) + 0.000014 * np.sin(2 * anomaly)) / 86400
    emb = kernel[0, 3]
    earth = emb.compute(tdb) + kernel[3, 399].compute(tdb)
    moon = kernel[3, 301]
    light_time = np.zeros(len(tdb))
    for _ in range(4):
        vector = emb.compute(tdb, -light_time) + moon.compute(tdb, -light_time) - earth
        length = np.linalg.norm(vector, axis=0)
        light_time = length / (LIGHT_SPEED_KM_S * 86400)
    ra, dec = np.deg2rad([STAR_RA, STAR_DEC])
    star = np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    cosine = star @ (vector / length)
    return np.rad2deg(np.arccos(np.clip(cosine, -1, 1)))


def closest_hours(angles):
    minima = [i for i in range(1, len(angles) - 1)
              if angles[i] < angles[i - 1] and angles[i] <= angles[i + 1]]
    eligible = [i for i in minima if angles[i] <= 6]
    clusters = []
    for i in eligible:
        if not clusters or i - clusters[-1][-1] >= 20 * 24:
            clusters.append([])
        clusters[-1].append(i)
    selected = [min(cluster, key=lambda i: (angles[i], i)) for cluster in clusters]
    return minima, selected


def calendar(kernel_path, utc_offset_seconds):
    utc = np.arange(GRID_START.timestamp(), GRID_STOP.timestamp() + 1, 3600)
    kernel = SPK.open(kernel_path)
    try:
        angles = moon_angles(kernel, utc, utc_offset_seconds)
    finally:
        kernel.close()
    if not np.all(np.isfinite(angles)):
        raise ValueError("A grid point lacks a finite angle; do not fill gaps")
    minima, selected = closest_hours(angles)
    events = []
    excluded = []
    for i in selected:
        instant = datetime.fromtimestamp(utc[i], UTC)
        local = instant.astimezone(HONG_KONG)
        target = local.date() + timedelta(days=1)
        before, after = target - timedelta(days=7), target + timedelta(days=7)
        row = dict(utc=instant.isoformat(), local=local.isoformat(),
                   angle_deg=round(float(angles[i]), 8), D_minus_7=before.isoformat(),
                   D=target.isoformat(), D_plus_7=after.isoformat(),
                   season=('DJF', 'MAM', 'JJA', 'SON')[(target.month % 12) // 3])
        (events if WINDOW_START <= before and after <= WINDOW_STOP else excluded).append(row)
    with open(kernel_path, 'rb') as data:
        checksum = hashlib.sha256(data.read()).hexdigest()
    annual_minima = {}
    for year in range(WINDOW_START.year, WINDOW_STOP.year + 1):
        i = min((index for index in range(len(utc))
                 if datetime.fromtimestamp(utc[index], HONG_KONG).year == year),
                key=lambda index: angles[index])
        annual_minima[year] = dict(utc=datetime.fromtimestamp(utc[i], UTC).isoformat(),
                                  angle_deg=round(float(angles[i]), 8))
    near_threshold = min(minima, key=lambda i: abs(float(angles[i]) - 6))
    return dict(ephemeris_sha256=checksum, utc_grid_first=GRID_START.isoformat(),
                utc_grid_last=GRID_STOP.isoformat(), hourly_points=len(utc),
                assumed_tai_minus_utc_s=37 + utc_offset_seconds,
                star_ra_deg=STAR_RA, star_dec_deg=STAR_DEC,
                closest_minimum_to_threshold_deg=round(float(angles[near_threshold]), 8),
                closest_minimum_to_threshold_utc=datetime.fromtimestamp(utc[near_threshold], UTC).isoformat(),
                annual_minima_hong_kong=annual_minima,
                groups_in_window=len(events), events=events, excluded_by_window=excluded)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kernel', help='local JPL SPK path')
    parser.add_argument('output', help='output UTF-8 JSON path')
    parser.add_argument('--utc-offset-seconds', type=float, default=0)
    arguments = parser.parse_args()
    result = calendar(arguments.kernel, arguments.utc_offset_seconds)
    with open(arguments.output, 'w', encoding='utf-8', newline='\n') as output:
        json.dump(result, output, indent=2)
        output.write('\n')


if __name__ == '__main__':
    main()
