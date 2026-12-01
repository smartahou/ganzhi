// Recompute E-YB02's eligible hours and dates with Astronomy Engine 2.1.19.
const fs = require('node:fs');
const path = require('node:path');
const astro = require(path.resolve(process.argv[2]));
const expected = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));

const hour = 3600000;
const first = Date.parse('2029-12-10T00:00:00Z');
const last = Date.parse('2038-01-23T00:00:00Z');
const rad = Math.PI / 180;
const ra = (4 + 35 / 60 + 55.23907 / 3600) * 15 * rad;
const dec = (16 + 30 / 60 + 33.4885 / 3600) * rad;
const star = [Math.cos(dec) * Math.cos(ra), Math.cos(dec) * Math.sin(ra), Math.sin(dec)];
const day = (t) => new Date(t).toISOString().slice(0, 10);
const angles = [];
for (let t = first; t <= last; t += hour) {
    const {x, y, z} = astro.GeoMoon(new Date(t));
    const cosine = (x * star[0] + y * star[1] + z * star[2]) / Math.hypot(x, y, z);
    angles.push(Math.acos(Math.min(1, Math.max(-1, cosine))) / rad);
}

const groups = [];
let lastQualified = -Infinity;
for (let i = 1; i + 1 < angles.length; i++) {
    if (!(angles[i] <= 6 && angles[i] < angles[i - 1] && angles[i] <= angles[i + 1])) continue;
    if (i - lastQualified >= 20 * 24) groups.push(i);
    else if (angles[i] < angles[groups[groups.length - 1]]) groups[groups.length - 1] = i;
    lastQualified = i;
}
const triplets = groups.map(i => {
    const utc = first + i * hour;
    const target = utc + (8 + 24) * hour;
    return {utc, D: day(target), before: day(target - 7 * 24 * hour),
            after: day(target + 7 * 24 * hour), angle: angles[i]};
});
const inside = (start, stop) => triplets.filter(row => start <= row.before && row.after <= stop);
const early = inside('2030-01-01', '2032-12-31');
const primary = inside('2030-01-01', '2037-12-31');
const dateMatch = (rows, dates) => rows.length === dates.length
    && rows.every((row, i) => row.D === dates[i]);
const sameEarlyDates = dateMatch(early, expected.early.date_ids);
const samePrimaryDates = dateMatch(primary, expected.events.map(row => row.D));
const hourDifferences = primary.filter((row, i) => row.utc !== Date.parse(expected.events[i]?.utc))
    .map(({D, utc}) => ({D, independentUTC: new Date(utc).toISOString()}));
console.log(JSON.stringify({hourly_points: angles.length, early: early.length, primary: primary.length,
                            sameEarlyDates, samePrimaryDates, hourDifferences}, null, 2));
if (!sameEarlyDates || !samePrimaryDates || hourDifferences.length) process.exitCode = 1;
