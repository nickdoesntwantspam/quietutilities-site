// Local checks for lb-events event-name allowlisting. No network, no deploy.
import { strict as assert } from 'node:assert';
import worker from './lb-events.js';

function mockEnv() {
  const inserts = [];
  const env = {
    DB: {
      prepare(sql) {
        return {
          bind(...args) {
            const stmt = {
              sql,
              args,
              async run() {
                inserts.push({ sql, args });
                return { meta: { changes: 1 } };
              },
              async first() {
                return { n: 0 };
              },
            };
            return stmt;
          },
        };
      },
      async batch(stmts) {
        return Promise.all(stmts.map((s) => s.run()));
      },
    },
  };
  return { env, inserts };
}

async function post(env, route, body, origin = 'https://quietutilities.com') {
  const req = new Request('https://lb-events.nick-apps.workers.dev' + route, {
    method: 'POST',
    headers: { Origin: origin, 'Content-Type': 'text/plain' },
    body: JSON.stringify(body),
  });
  return worker.fetch(req, env);
}

async function statusOf(env, event, path, extra = {}) {
  const res = await post(env, '/e', { event, path, utm_source: 'qa', ...extra });
  return res.status;
}

const { env, inserts } = mockEnv();
let passed = 0;
function check(name, cond, detail) {
  if (!cond) {
    throw new Error(`FAIL ${name}${detail ? ': ' + detail : ''}`);
  }
  passed += 1;
  console.log('ok', name);
}

// LM-RENTAL (preview and live paths)
check('rental preview tool_use 2xx', (await statusOf(env, 'tool_use', '/preview-lm1206/rental-property-cash-flow-calculator/')) === 200);
check('rental preview cta_click 2xx', (await statusOf(env, 'cta_click', '/preview-lm1206/rental-property-cash-flow-calculator/', { tier: 'top' })) === 200);
check('rental preview page_view 2xx', (await statusOf(env, 'page_view', '/preview-lm1206/rental-property-cash-flow-calculator/', { first_visit: 1 })) === 200);
check('rental live tool_use 2xx', (await statusOf(env, 'tool_use', '/rental-property-cash-flow-calculator/')) === 200);
check('rental live cta_click results 2xx', (await statusOf(env, 'cta_click', '/rental-property-cash-flow-calculator/', { tier: 'results' })) === 200);

// LM-COSTBASIS
check('costbasis preview cta_click 2xx', (await statusOf(env, 'cta_click', '/preview-lm1206/drip-espp-cost-basis/', { tier: 'bottom' })) === 200);
check('costbasis preview page_view 2xx', (await statusOf(env, 'page_view', '/preview-lm1206/drip-espp-cost-basis/')) === 200);
check('costbasis live cta_click example 2xx', (await statusOf(env, 'cta_click', '/drip-espp-cost-basis/', { tier: 'example' })) === 200);
check('costbasis live tool_use 2xx', (await statusOf(env, 'tool_use', '/drip-espp-cost-basis/')) === 200);

// Placement is stored in tier
const last = inserts[inserts.length - 2]; // previous was example, last is tool_use
const exampleInsert = inserts.find((row) => row.args[0] === 'cta_click' && row.args[1] === '/drip-espp-cost-basis/' && row.args[11] === 'example');
check('tier column stores placement', !!exampleInsert, 'missing example insert');

// Unknown generic slug: tool_use / cta_click still 400; page_view still 200
check('unknown slug tool_use 400', (await statusOf(env, 'tool_use', '/some-unknown-slug/')) === 400);
check('unknown slug cta_click 400', (await statusOf(env, 'cta_click', '/some-unknown-slug/', { tier: 'top' })) === 400);
check('unknown slug page_view 2xx', (await statusOf(env, 'page_view', '/some-unknown-slug/')) === 200);

// Existing generic slug (drip-espp-lots) must not gain unprefixed tool_use
check('drip-espp-lots tool_use still 400', (await statusOf(env, 'tool_use', '/drip-espp-lots/')) === 400);
check('drip-espp-lots page_view 2xx', (await statusOf(env, 'page_view', '/drip-espp-lots/')) === 200);
check('drip-espp-lots intent_click 2xx', (await statusOf(env, 'intent_click', '/drip-espp-lots/')) === 200);

// Prefixed channel-experiment slugs unchanged
check('le1 unprefixed tool_use 400', (await statusOf(env, 'tool_use', '/rental-property-spreadsheet/')) === 400);
check('le1_tool_use 2xx', (await statusOf(env, 'le1_tool_use', '/rental-property-spreadsheet/')) === 200);
check('le8_cta_click 2xx', (await statusOf(env, 'le8_cta_click', '/rental-property-depreciation-calculator/', { tier: 'bottom' })) === 200);

// Landlord events unchanged
check('lb_page_view 2xx', (await statusOf(env, 'lb_page_view', '/landlord-books/')) === 200);
check('unprefixed tool_use on landlord 400', (await statusOf(env, 'tool_use', '/landlord-books/')) === 400);

// Unknown event on lead-magnet slug still 400
check('rental bogus event 400', (await statusOf(env, 'not_an_event', '/rental-property-cash-flow-calculator/')) === 400);

// Calculator fake doors (options-tracker, estate-sale-settlement-calculator): unprefixed events, preview and live paths
for (const slug of ['options-tracker', 'estate-sale-settlement-calculator']) {
  for (const base of ['/preview-fd1214/' + slug + '/', '/' + slug + '/']) {
    check(slug + ' tool_use 2xx ' + base, (await statusOf(env, 'tool_use', base, { tier: 'calc' })) === 200);
    check(slug + ' page_view 2xx ' + base, (await statusOf(env, 'page_view', base, { first_visit: 1 })) === 200);
  }
  check(slug + ' prefixed le1_tool_use 400', (await statusOf(env, 'le1_tool_use', '/' + slug + '/')) === 400);
  check(slug + ' bogus event 400', (await statusOf(env, 'not_an_event', '/' + slug + '/')) === 400);
  const before = inserts.length;
  const res = await post(env, '/s', { path: '/' + slug + '/', email: 'qa@example.com', tier: 'launch', utm_source: 'qa' });
  check(slug + ' /s 200', res.status === 200);
  const evRow = inserts.slice(before).find((row) => row.sql.startsWith('INSERT INTO events'));
  check(slug + ' /s stores email_submit with tier launch and test_id', !!evRow && evRow.args[0] === 'email_submit' && evRow.args[11] === 'launch' && evRow.args[15] === slug, JSON.stringify(evRow && evRow.args));
  const tu = inserts.length;
  await statusOf(env, 'tool_use', '/' + slug + '/', { tier: 'calc' });
  const tuRow = inserts[tu];
  check(slug + ' tool_use stores tier calc and test_id', tuRow.args[0] === 'tool_use' && tuRow.args[11] === 'calc' && tuRow.args[15] === slug, JSON.stringify(tuRow.args));
}
// print_save: the estate page's print/save button. Accepted on that slug only, stored with tier and test_id.
{
  const slug = 'estate-sale-settlement-calculator';
  for (const base of ['/preview-fd1214/' + slug + '/', '/' + slug + '/']) {
    check('print_save 2xx ' + base, (await statusOf(env, 'print_save', base, { tier: 'button' })) === 200);
  }
  const at = inserts.length;
  await statusOf(env, 'print_save', '/' + slug + '/', { tier: 'button', via: 'po', utm_source: 'sitea', utm_medium: 'directory', utm_campaign: 'dec', utm_content: 'c', utm_term: 't', pv: 'abc123' });
  const row = inserts[at];
  check('print_save stores event, tier, test_id, via, utm_* and pv_id as separate columns',
    row.args[0] === 'print_save' && row.args[1] === '/' + slug + '/' && row.args[2] === 'sitea' && row.args[3] === 'directory' && row.args[4] === 'dec' &&
    row.args[5] === 'c' && row.args[6] === 't' && row.args[7] === 'po' && row.args[11] === 'button' && row.args[12] === 'abc123' && row.args[15] === slug, JSON.stringify(row.args));
  check('print_save rejected on options-tracker', (await statusOf(env, 'print_save', '/options-tracker/', { tier: 'button' })) === 400);
  check('print_save rejected on a prefixed slug', (await statusOf(env, 'le1_print_save', '/rental-property-spreadsheet/')) === 400);
  check('print_save rejected on cost-basis page', (await statusOf(env, 'print_save', '/drip-espp-cost-basis/')) === 400);
  check('print_save rejected on unknown slug', (await statusOf(env, 'print_save', '/some-unknown-slug/')) === 400);
  check('print_save rejected on slug named constructor', (await statusOf(env, 'print_save', '/constructor/')) === 400);
  check('hub and about page_view still 2xx (page_view is in the generic list)', (await statusOf(env, 'page_view', '/calculators/')) === 200 && (await statusOf(env, 'page_view', '/about/')) === 200);
}
// Slugs that are still not in PREFIXES keep rejecting tool_use
check('other fake-door slug tool_use still 400', (await statusOf(env, 'tool_use', '/payout-1099k/')) === 400);

console.log(`\n${passed} checks passed`);
