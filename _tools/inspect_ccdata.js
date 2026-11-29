// 探查 calendarData.js 数据结构
const fs = require('fs');
const vm = require('vm');
const src = fs.readFileSync('_tools/ChineseCalendar-master/src/calendarData.js', 'utf8');
const ctx = {window: {}, document: {}, console};
vm.createContext(ctx);
vm.runInContext(src + '\n;this.__x = {ys1: solarTermMoonPhase_ystart(), st: solarTerms(), ys2: calendricalSolarTerms_ystart(), nm: newMoons()};', ctx);
const x = ctx.__x;
function desc(name, arr) {
  console.log(name, 'len=', arr.length, 'type0=', Array.isArray(arr[0]) ? 'array' : typeof arr[0]);
  for (let i = 0; i < 3; i++) console.log('  [' + i + ']', JSON.stringify(arr[i]).slice(0, 220));
}
console.log('ys1=', x.ys1, 'ys2=', x.ys2);
desc('solarTerms', x.st);
desc('newMoons', x.nm);
