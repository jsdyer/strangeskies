import test from 'node:test';
import assert from 'node:assert/strict';
import {terms,matcher,reportYear} from '../web/search.mjs';
const row=['2026T0001','2026-01-01','Montréal','CYUL','Airport','Quebec','Canada','Incident','','',null,null,'','','','','',[],[['Bird strike','Collision avec un oiseau']],[],[]];
test('accent-insensitive and quoted phrases match bilingual records',()=>{assert.deepEqual(terms('"bird strike" Montréal'),['bird strike','montreal']);assert.equal(matcher({q:'montreal "bird strike"'})(row),true);});
test('region and event filters require exact source values',()=>{assert.equal(matcher({q:'',region:'BC'})(row),false);assert.equal(matcher({q:'',event:'Bird strike'})(row),true);assert.equal(matcher({q:'',event:'Unrelated'})(row),false);});

import { airportCode, annualMovements } from '../web/traffic.mjs';
test('only an exact aerodrome and same-year annual movements qualify', () => {
  const data = {schema_version: 1, measure: 'Annual passenger movements', airports: {YHZ: {years: {'2024': 0, '2025': 100}}}};
  assert.equal(airportCode('CYHZ'), 'YHZ');
  assert.equal(airportCode('Near Halifax'), undefined);
  assert.equal(annualMovements(data, 'YHZ', '2024'), 0);
  assert.equal(annualMovements(data, 'YHZ', '2020'), null);
  assert.equal(annualMovements(data, 'YVR', '2025'), null);
  assert.equal(annualMovements({...data, measure:'Monthly screened passengers'}, 'YHZ', '2025'), null);
});

test('complete CADORS numbers select the actual year and match only that report', () => {
  const manifest = {shards: [{year:'2025'}, {year:'2026'}], reportYears:{'2026T0001':'2025'}};
  assert.equal(reportYear('2026 t-0001', manifest), '2025');
  assert.equal(reportYear('2026T0002', manifest), '2026');
  assert.equal(reportYear('airport', manifest), null);
  assert.equal(reportYear('2026T0001', {shards:manifest.shards}), '');
  assert.ok(matcher({q:'2026 t-0001'})(row));
  assert.ok(!matcher({q:'2026T0001', region:'Ontario'})(row));
});
