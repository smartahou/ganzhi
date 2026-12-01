// Use astronomy-engine 2.1.19 for an independent angular-separation check.
const astro = require(require('node:path').resolve(process.argv[2]));

const rad = Math.PI / 180;
const ra = (4 + 35 / 60 + 55.23907 / 3600) * 15 * rad;
const dec = (16 + 30 / 60 + 33.4885 / 3600) * rad;
const star = [Math.cos(dec) * Math.cos(ra), Math.cos(dec) * Math.sin(ra), Math.sin(dec)];
const hour = 3600000;
const first = Date.parse('2026-12-10T00:00:00Z');
const last = Date.parse('2030-01-23T00:00:00Z');
const annual_minima_hong_kong = {};
let buffered_minimum;
let hourly_points = 0;
let hours_within_six_degrees = 0;

for (let t = first; t <= last; t += hour) {
    const when = new Date(t);
    const {x, y, z} = astro.GeoMoon(when);
    const cosine = (x * star[0] + y * star[1] + z * star[2]) / Math.hypot(x, y, z);
    const angle_deg = Math.acos(Math.min(1, Math.max(-1, cosine))) / rad;
    const year = new Date(t + 8 * hour).getUTCFullYear();
    const row = {utc: when.toISOString(), angle_deg};
    hourly_points++;
    if (angle_deg <= 6) hours_within_six_degrees++;
    if (!buffered_minimum || angle_deg < buffered_minimum.angle_deg) buffered_minimum = row;
    if (year >= 2027 && year <= 2029) {
        const previous = annual_minima_hong_kong[year];
        if (!previous || angle_deg < previous.angle_deg) annual_minima_hong_kong[year] = row;
    }
}

console.log(JSON.stringify({hourly_points, hours_within_six_degrees, buffered_minimum,
                            annual_minima_hong_kong}, null, 2));
