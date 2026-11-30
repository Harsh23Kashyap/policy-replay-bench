import {readFileSync,createReadStream} from 'node:fs';
import {createInterface} from 'node:readline';
import assert from 'node:assert/strict';
import {review,repair,parseOrder,EVENTS} from './review-model.mjs';
const root=new URL('../experiments/commit-review-v2/',import.meta.url);
const load=p=>JSON.parse(readFileSync(new URL(p,root),'utf8'));
const conditions=new Map(load('cohort.json').conditions.map(c=>[c.id,c]));
let schedules=0,transitions=0;
for await(const line of createInterface({input:createReadStream(new URL('runs/01/records.jsonl',root)),crlfDelay:Infinity})) {
  const row=JSON.parse(line),actual=review(conditions.get(row.condition),row.order);
  assert.deepEqual(actual,row.arms,`Saved primary replay differs: ${row.id}`);
  schedules++;transitions+=24;
}
assert.equal(schedules,12960);
const fixtures=[...load('repair-fixtures.json').fixtures,...load('repair/supplementary-fixtures.json').fixtures];
const saved=load('repair/runs/01/plans.json');
for(let i=0;i<fixtures.length;i++) {
  const f=fixtures[i];assert.equal(saved[i].fixture,f.id);
  assert.deepEqual(repair(conditions.get(f.condition),f.order,f.prefix_length,f.target_request,f.history_arm),saved[i].result,f.id);
}
for(const bad of ['',EVENTS.slice(1).join(','),'prepare-0,prepare-0,prepare-1,commit-1,mutate,tick','commit-0,prepare-0,prepare-1,commit-1,mutate,tick']) assert.throws(()=>parseOrder(bad));
assert.deepEqual(parseOrder(EVENTS.join(', ')),EVENTS);
console.log(JSON.stringify({saved_schedules_matched:schedules,saved_event_transitions_matched:transitions,saved_repair_fixtures_matched:fixtures.length,invalid_order_checks:4}));
