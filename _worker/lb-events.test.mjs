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

console.log(`\n${passed} checks passed`);
