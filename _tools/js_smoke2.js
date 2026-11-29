const fs = require('fs');
const vm = require('vm');
const ctx = { console: console, Math: Math, Date: Date, parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN };
ctx.window = ctx; ctx.self = ctx; ctx.global = ctx;
vm.createContext(ctx);
['JW.js', 'eph0.js', 'eph.js', 'lunar.js'].forEach(function (f) {
  vm.runInContext(fs.readFileSync('_tools/sxwnl-main/src/' + f, 'utf8'), ctx, { filename: f });
});
try {
  var Lunar = ctx.Lunar;
  var d = Lunar.getDayBySolar(2024, 2, 10);
  console.log('solar2024-02-10 lunar y/m/d =', d.Lyear, d.Lmc, d.Ldd, 'leap=', d.Lleap);
  var d2 = Lunar.getDayBySolar(25, 8, 5);
  console.log('AD25-08-05 lunar =', d2.Lyear, d2.Lmc, d2.Ldd);
  console.log('keys sample:', Object.keys(d).slice(0, 12).join(','));
} catch (e) {
  console.log('run-fail', String(e).slice(0, 300));
}
try {
  console.log('typeof Lunar.fromDate:', typeof ctx.Lunar.fromDate);
  console.log('typeof JD:', typeof ctx.JD, '| typeof Lunar.getDayByLunar:', typeof ctx.Lunar.getDayByLunar);
} catch (e) {
  console.log('probe-fail', String(e).slice(0, 200));
}
