// Unit tests for the calculator math. Run: node --test fake-door/tests/calc.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const FD = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
function load(page) {
  const ctx = vm.createContext({});
  for (const f of ['tpl/calc-common.js', 'calc/' + page + '.js']) {
    vm.runInContext(fs.readFileSync(path.join(FD, f), 'utf8') + '\nthis.QU = QU;', ctx, { filename: f });
  }
  return ctx.QU;
}
const QU = load('options-tracker');
const QE = load('estate-sale-settlement-calculator');

test('format: cents, separators, real minus, no -$0.00', () => {
  assert.equal(QU.fmt(102200), '$102,200.00');
  assert.equal(QU.fmt(-300), '\u2212$300.00');
  assert.equal(QU.fmt(2500, true), '+$2,500.00');
  assert.equal(QU.fmt(-0.001), '$0.00');
  assert.equal(QU.fmt(0, true), '$0.00');
  assert.equal(QU.fmt(0.025), '$0.03');
  assert.equal(QU.fmt(-0.025), '\u2212$0.03');
  assert.equal(QU.fmt(333.333333), '$333.33');
  assert.equal(QU.fmt(1.005), '$1.01');
});

test('parse: $ , spaces, unicode minus, percent only when asked', () => {
  assert.equal(QU.parse(' $1,234.50 ').v, 1234.5);
  assert.equal(QU.parse('\u22125,000').v, -5000);
  assert.ok(QU.parse('').blank);
  assert.ok(QU.parse('abc').err);
  assert.ok(QU.parse('1.2.3').err);
  assert.ok(QU.parse('1e5').err);
  assert.ok(QU.parse('40%').err);
  assert.equal(QU.parse('40%', { pct: true }).v, 40);
});

const leg = (o = {}) => ({ side: 'long', type: 'call', c: '1', k: '100', p: '25.00', g: 'PMCC', o: '', r: '', ...o });
const base = (o = {}) => ({ n: '100,000', m: '0', legs: [leg(), leg({ side: 'short', p: '3.00' })], ...o });

test('options: example', () => {
  const r = QU.optionsCalc(base());
  assert.equal(r.status, 'ok');
  assert.equal(r.legs[0].value, 2500);
  assert.equal(r.legs[1].value, -300);
  assert.equal(r.groups.length, 1);
  assert.equal(r.groups[0].subtotal, 2200);
  assert.equal(r.V, 2200);
  assert.equal(r.net, 102200);
});

test('options: mark 0 allowed, short->long, multiplier, negative N, margin subtracted once', () => {
  assert.equal(QU.optionsCalc(base({ legs: [leg({ p: '0' }), leg({ side: 'short', p: '3.00' })] })).net, 99700);
  assert.equal(QU.optionsCalc(base({ legs: [leg(), leg({ p: '3.00' })] })).net, 102800);
  assert.equal(QU.optionsCalc(base({ legs: [leg({ k: '10' }), leg({ side: 'short', p: '3.00' })] })).legs[0].value, 250);
  assert.equal(QU.optionsCalc(base({ n: '$-5,000' })).net, -2800);
  assert.equal(QU.optionsCalc(base({ m: '10,000' })).net, 92200);
});

test('options: groups are case- and space-insensitive', () => {
  const r = QU.optionsCalc(base({ legs: [leg({ g: 'pmcc ' }), leg({ side: 'short', p: '3.00', g: ' PMCC' })] }));
  assert.equal(r.groups.length, 1);
  assert.equal(r.groups[0].name, 'pmcc');
  assert.equal(r.groups[0].subtotal, 2200);
});

test('options: validation messages', () => {
  const msg = (o, key, i) => QU.optionsCalc(o).errors.legs[i || 0][key].msg;
  for (const c of ['0', '-1', '1.5']) assert.equal(msg(base({ legs: [leg({ c })] }), 'c'), 'Enter a whole number of contracts, 1 or more.');
  assert.equal(msg(base({ legs: [leg({ p: '-2' })] }), 'p'), 'Enter 0 or a positive mark.');
  assert.equal(msg(base({ legs: [leg({ p: '' })] }), 'p'), 'Enter this figure.');
  for (const k of ['0', '2.5']) assert.equal(msg(base({ legs: [leg({ k })] }), 'k'), 'Enter a whole number, 1 or more.');
  assert.equal(QU.optionsCalc(base({ m: '-1' })).errors.m.msg, 'Enter 0 or a positive amount.');
  assert.equal(QU.optionsCalc(base({ n: 'abc' })).errors.n.msg, 'Enter a number.');
  assert.equal(QU.optionsCalc(base({ n: 'abc' })).status, 'invalid');
  assert.equal(QU.optionsCalc(base({ n: '' })).status, 'empty');
  assert.equal(QU.optionsCalc(base({ legs: [leg({ c: '' })] })).status, 'empty');
  assert.equal(QU.optionsCalc(base({ legs: [leg({ o: '-1' })] })).errors.legs[0].o.msg, 'Enter 0 or a positive amount.');
});

test('options: huge input or result gives no figures', () => {
  assert.equal(QU.optionsCalc(base({ n: '1000000000' })).status, 'huge');
  assert.equal(QU.optionsCalc(base({ n: '999,999,999', legs: [leg({ p: '0' })] })).status, 'ok');
  assert.equal(QU.optionsCalc(base({ n: '999,999,999' })).status, 'huge'); // result passes the limit
  assert.equal(QU.optionsCalc(base({ legs: [leg({ c: '99999', k: '99999', p: '1' })] })).status, 'huge');
  const html = QU.optionsRender({ status: 'huge' });
  assert.match(html, /larger than this calculator can display clearly/);
  assert.doesNotMatch(html, /e\+/i);
});

test('options: adjusted basis on long legs only, r may be negative', () => {
  const r = QU.optionsCalc(base({ legs: [leg({ o: '18', r: '-2' }), leg({ side: 'short', p: '3.00', o: '5', r: '1' })] }));
  assert.equal(r.legs[0].basisPer, 16);
  assert.equal(r.legs[0].basisTotal, 1600);
  assert.equal(r.legs[0].unreal, 900);
  assert.equal(r.legs[1].o, undefined);
  assert.equal(QU.optionsCalc(base({ legs: [leg({ o: '', r: '-2' })] })).legs[0].o, undefined);
  assert.equal(QU.optionsCalc(base({ legs: [leg({ o: '18', r: '' })] })).legs[0].basisPer, 18);
});

test('options: empty and invalid states never render figures', () => {
  assert.equal(QU.optionsRender(QU.optionsCalc(base({ n: '' }))), '<p class="res-msg">Enter your figures to see options in your net worth.</p>');
  assert.equal(QU.optionsRender(QU.optionsCalc(base({ n: 'x' }))), '<p class="res-msg">Enter your figures to see options in your net worth.</p>');
  const ok = QU.optionsRender(QU.optionsCalc(base()));
  assert.match(ok, /\$102,200\.00/);
  assert.match(ok, /For education only, not investment advice\. This calculator does not recommend trades\./);
});

const est = (o = {}) => ({ g: '20,000', c: '40', t: '', c2: '', e: '500', f: '0', k: '1,200', tierOpen: false, ...o });

test('estate: example figures', () => {
  const r = QE.estateCalc(est());
  assert.equal(r.status, 'ok');
  assert.equal(r.commission, 8000);
  assert.equal(r.payout, 11500);
  assert.equal(r.revenue, 8500);
  assert.equal(r.net, 6800);
});

test('estate: tier, blank optionals, negative payout, rounding', () => {
  const t = QE.estateCalc(est({ tierOpen: true, t: '10,000', c2: '30' }));
  assert.equal(t.commission, 7000);
  assert.equal(t.payout, 12500);
  assert.equal(QE.estateCalc(est({ tierOpen: true, t: '0', c2: '30' })).commission, 6000);
  const blank = QE.estateCalc(est({ e: '', f: '', k: '' }));
  assert.equal(blank.payout, 12000);
  const neg = QE.estateCalc(est({ g: '0' }));
  assert.equal(neg.payout, -500);
  assert.match(QE.estateRender(neg), /Deductions are larger than gross sales in these figures, so the client payout is negative\./);
  assert.doesNotMatch(QE.estateRender(QE.estateCalc(est())), /Deductions are larger/);
  assert.equal(QE.fmt(QE.estateCalc(est({ g: '0.10', c: '25' })).commission), '$0.03');
  assert.equal(QE.fmt(QE.estateCalc(est({ g: '1,000.10', c: '33.33' })).commission), '$333.33');
  assert.equal(QE.estateCalc(est({ g: '$20,000', c: '40%' })).commission, 8000);
});

test('estate: validation messages and states', () => {
  assert.equal(QE.estateCalc(est({ g: '-1' })).errors.g.msg, 'Enter 0 or a positive amount.');
  assert.equal(QE.estateCalc(est({ c: '120' })).errors.c.msg, 'Enter a percentage from 0 to 100.');
  assert.equal(QE.estateCalc(est({ c: '-5' })).errors.c.msg, 'Enter a percentage from 0 to 100.');
  assert.equal(QE.estateCalc(est({ g: 'abc' })).errors.g.msg, 'Enter a number.');
  assert.equal(QE.estateCalc(est({ g: '' })).status, 'empty');
  assert.equal(QE.estateCalc(est({ c: '' })).status, 'empty');
  assert.equal(QE.estateCalc(est({ tierOpen: true })).status, 'empty');
  assert.equal(QE.estateCalc(est({ tierOpen: true, t: '', c2: '30' })).errors.t.msg, 'Enter this figure.');
  assert.equal(QE.estateCalc(est({ tierOpen: true, t: '10,000', c2: '101' })).errors.c2.msg, 'Enter a percentage from 0 to 100.');
  assert.equal(QE.estateCalc(est({ tierOpen: false, t: 'junk', c2: '999' })).status, 'ok');
  assert.equal(QE.estateCalc(est({ g: '1000000000' })).status, 'huge');
  assert.equal(QE.estateCalc(est({ g: '0', c: '0', e: '0', k: '0' })).payout, 0);
  assert.equal(QE.estateRender(QE.estateCalc(est({ g: '' }))), '<p class="res-msg">Enter the sale figures to see the settlement.</p>');
});

test('estate print summary: client-facing lines only, no company costs or net, no links or brand', () => {
  const st = est();
  const html = QE.estatePrint(QE.estateCalc(st), st);
  assert.match(html, /Estate sale settlement summary/);
  assert.match(html, /Gross sales<\/td><td class="num">\$20,000\.00/);
  assert.match(html, /Company commission \(40% of gross sales\)<\/td><td class="num">\$8,000\.00/);
  assert.match(html, /Reimbursed expenses<\/td><td class="num">\$500\.00/);
  assert.match(html, /Card fees passed to the client<\/td><td class="num">\$0\.00/);
  assert.match(html, /Client payout<\/td><td class="num">\$11,500\.00/);
  assert.match(html, /this page provides no contract terms or legal advice\./);
  assert.doesNotMatch(html, /Company costs|Company net|Company revenue|Quiet Utilities|<a |href|<img/);
});

test('estate print summary: tier wording, and the figures match the on-screen results', () => {
  const st = est({ tierOpen: true, t: '10,000', c2: '30', f: '120.50' });
  const res = QE.estateCalc(st);
  const html = QE.estatePrint(res, st);
  assert.match(html, /Company commission \(40% of gross sales up to \$10,000\.00, 30% above\)<\/td><td class="num">\$7,000\.00/);
  assert.match(html, /Card fees passed to the client<\/td><td class="num">\$120\.50/);
  assert.match(html, new RegExp('Client payout</td><td class="num">' + QE.fmt(res.payout).replace(/[$.]/g, '\\$&')));
  assert.equal(QE.fmt(res.payout), '$12,379.50');
});

test('estate print summary: negative payout shows the real minus sign', () => {
  const st = est({ g: '100', e: '500' });
  assert.match(QE.estatePrint(QE.estateCalc(st), st), /Client payout<\/td><td class="num">\u2212\$/);
});

test('estate render: print button only when there is a result', () => {
  assert.match(QE.estateRender(QE.estateCalc(est())), /id="print-btn"[^>]*>Print \/ save as PDF</);
  assert.doesNotMatch(QE.estateRender(QE.estateCalc(est({ g: '' }))), /print-btn/);
});

test('QU.track is a no-op before start (no document in unit tests)', () => {
  assert.doesNotThrow(() => QE.track('print_save', 'button'));
});
