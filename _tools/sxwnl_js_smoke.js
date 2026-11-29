const fs = require('fs');
const vm = require('vm');
const ctx = { console: console, Math: Math, Date: Date, parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN };
ctx.window = ctx; ctx.self = ctx; ctx.global = ctx;
vm.createContext(ctx);
var files = ['JW.js', 'eph0.js', 'eph.js', 'lunar.js'];
for (var i = 0; i < files.length; i++) {
  var f = files[i];
  try {
    vm.runInContext(fs.readFileSync('_tools/sxwnl-main/src/' + f, 'utf8'), ctx, { filename: f });
    console.log('loaded', f);
  } catch (e) {
    console.log('load-fail', f, String(e).slice(0, 120));
  }
}
try {
  var Lunar = ctx.Lunar;
  console.log('Lunar type:', typeof Lunar);
  if (Lunar && Lunar.getDayBySolar) {
    var d = Lunar.getDayBySolar(2024, 2, 10);
    console.log('JS solar 2024-02-10 lunar:', d.Lyear, d.Lmc, d.Ldd);
  }
} catch (e) {
  console.log('run-fail', String(e).slice(0, 200));
}
