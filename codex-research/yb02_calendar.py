"""Generate both E-YB02 calendars using the archived E-YB01 geometry."""

import argparse
from collections import Counter
from datetime import date, datetime
import json

import yb01_calendar as geometry


EARLY = (date(2030, 1, 1), date(2032, 12, 31))
PRIMARY = (date(2030, 1, 1), date(2037, 12, 31))
GRID_START = datetime(2029, 12, 10, tzinfo=geometry.UTC)
GRID_STOP = datetime(2038, 1, 23, tzinfo=geometry.UTC)
DE421_HASH = 'a20a7139da04cbc462454634918e9a9ca69127044e2cc9d4f9c16e238d2deedc'


def stats(rows):
    return dict(group_count=len(rows),
                year_counts=dict(sorted(Counter(r['D'][:4] for r in rows).items())),
                season_counts=dict(sorted(Counter(r['season'] for r in rows).items())))


def make_calendar(kernel, shift):
    geometry.GRID_START, geometry.GRID_STOP = GRID_START, GRID_STOP
    geometry.WINDOW_START, geometry.WINDOW_STOP = PRIMARY
    result = geometry.calendar(kernel, shift)
    if result['ephemeris_sha256'] != DE421_HASH:
        raise ValueError('The primary calendar requires the archived JPL DE421 SPK')
    early_intersection = [
        row['D'] for row in result['events']
        if EARLY[0] <= date.fromisoformat(row['D_minus_7'])
        and date.fromisoformat(row['D_plus_7']) <= EARLY[1]
    ]
    early_boundary_exclusions = [
        row['D'] for row in result['events']
        if EARLY[0] <= date.fromisoformat(row['D']) <= EARLY[1]
        and row['D'] not in early_intersection
    ]
    early_dates = set(early_intersection)
    early_rows = [row for row in result['events'] if row['D'] in early_dates]
    result.update(
        study='E-YB02 v1.0 prospective HK HKO calendar',
        ephemeris='JPL DE421',
        primary=dict(start=str(PRIMARY[0]), end=str(PRIMARY[1]), **stats(result['events'])),
        early=dict(start=str(EARLY[0]), end=str(EARLY[1]), **stats(early_rows),
                   date_ids=early_intersection, boundary_exclusions=early_boundary_exclusions),
    )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kernel', help='archived DE421 SPK, local path')
    parser.add_argument('output', help='output JSON path')
    parser.add_argument('--utc-offset-seconds', type=float, default=0)
    args = parser.parse_args()
    result = make_calendar(args.kernel, args.utc_offset_seconds)
    with open(args.output, 'w', encoding='utf-8', newline='\n') as out:
        json.dump(result, out, indent=2)
        out.write('\n')


if __name__ == '__main__':
    main()
