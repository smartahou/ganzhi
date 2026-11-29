// 将廖育栋 ChineseCalendar 的「月朔日表 + 节气表」导出为 JSONL
// 用法: node _tools/cc_emit.js > _tools/cc_months.jsonl (months)
//       node _tools/cc_emit.js jq > _tools/cc_jieqi.jsonl (solar terms)
const fs = require('fs');
const vm = require('vm');
const base = '_tools/ChineseCalendar-master/src/';
const files = ['utilities.js', 'calendarData.js', 'decompressSunMoonData.js', 'Julian.js'];
const ctx = { window: {}, document: {}, console: console, alert: m => { throw new Error(m); }, Math };
vm.createContext(ctx);
for (const f of files) {
  vm.runInContext(fs.readFileSync(base + f, 'utf8'), ctx, { filename: f });
}

// 在所有上下文函数准备好后，再注入工具函数
vm.runInContext(`
function histDateFromOffset(y, off) {
  const jd = getJD(y-1, 12, 31) + off;   // 与官网 mday 口径一致：以 y-1 年 12 月 31 日为第 0 天
  const dat = CalDat(jd);
  return [dat.yy, dat.mm, dat.dd];
}
`, ctx);

const mode = process.argv[2] || 'months';

if (mode === 'months') {
  const tbl = ctx.ChineseToGregorian();
  // 表结构: [year, 月1起日, ..., 月12/13起日, 闰月号, ndays]（闰月号 0=无闰）
  for (const row of tbl) {
    const y = row[0];
    const leapFlag = row[row.length - 2];
    const nMonths = row.length - 3;  // 去掉 year、闰月号、ndays
    const starts = [];
    for (let i = 1; i <= nMonths; i++) starts.push(ctx.histDateFromOffset(y, row[i]));
    process.stdout.write(JSON.stringify({ y, leap: leapFlag, starts }) + String.fromCharCode(10));
  }
} else {
  // 节气: 复刻 calDataYear 中的拼装逻辑，仅给抽样年份
  const sample = [];
  for (let y = -721; y <= 2200; y += 97) sample.push(y);
  for (const y of [-104, -103, 8, 25, 184, 265, 383, 548, 618, 960, 1127, 1279, 1368, 1582, 1644, 1689, 1840, 1912, 1949, 2024, 2026, 2200]) if (!sample.includes(y)) sample.push(y);
  sample.sort((a, b) => a - b);
  const solarAll = ctx.solarTerms();
  const stStart = ctx.solarTermMoonPhase_ystart();
  const offsets = ctx.offsets_sunMoon();
  for (const y of sample) {
    const inds = y - stStart;
    let row = solarAll[inds].slice();
    const lastOne = row.pop();
    let a = ctx.decompress_solarTerms(y, 1, offsets.solar, row);
    let b = ctx.decompress_solarTerms(y + 1, 0, offsets.solar, [lastOne]);
    const ndays = ctx.NdaysGregJul(y);
    const md = a.concat(b.map(v => v + ndays * 1441));
    const dates = md.map(v => ctx.histDateFromOffset(y, Math.floor(v / 1441)));
    process.stdout.write(JSON.stringify({ y, dates }) + String.fromCharCode(10));
  }
}
