import { test } from 'node:test';
import assert from 'node:assert/strict';
import { SCREENS } from '../../../../src/designs/picture-first/screens/screens.ts';
import { defineTemplate, checkContent } from '../../../../src/designs/picture-first/templates/template-contract.ts';
import type { TemplateDeclaration, TemplateSlot, SlotType } from '../../../../src/designs/picture-first/templates/template-contract.ts';

function sample(): TemplateDeclaration {
  const slot: TemplateSlot = { type: 'string', required: true };
  return { name: 'Home', view: null, slots: { title: slot },
    layouts: Object.fromEntries(SCREENS.map(s => [s.name, 'sample'])) as TemplateDeclaration['layouts'],
    driver: 'clock', allowsGrid: false };
}

test('DES-TPL-1 / DES-TPL-1 identities, both drivers and grid permissions', () => {
  const identities = [{ name: 'Home', view: null }, { name: 'Media', view: 'index' },
    { name: 'Media', view: 'category' }, { name: 'Media', view: 'piece' }, { name: 'Content', view: 'story' }, { name: 'Content', view: 'contact' }];
  for (const identity of identities) for (const driver of ['clock', 'scroll']) for (const allowsGrid of [false, true]) {
    const input = { ...sample(), ...identity, driver, allowsGrid };
    if (allowsGrid && !(identity.name === 'Media' && identity.view === 'index')) assert.throws(() => defineTemplate(input), /grid.*(Home|Media|Content)/);
    else assert.equal(defineTemplate(input), input);
  }
});

test('DES-TPL-1 runtime refusal and exact SCREENS coverage', () => {
  for (const bad of [null, undefined, [], 1, '', {}]) assert.throws(() => defineTemplate(bad), /<unnamed>/);
  for (const field of ['name', 'view', 'slots', 'layouts', 'driver', 'allowsGrid']) {
    const input = { ...sample() } as Record<string, unknown>;
    delete input[field]; assert.throws(() => defineTemplate(input), new RegExp(field));
    Object.setPrototypeOf(input, { [field]: sample()[field as keyof TemplateDeclaration] });
    assert.throws(() => defineTemplate(input), new RegExp(field));
  }
  for (const patch of [{ name: 'Other' }, { view: 'index' }, { slots: [] }, { layouts: null }, { driver: 'timer' }, { allowsGrid: 1 }]) assert.throws(() => defineTemplate({ ...sample(), ...patch }));
  for (const descriptor of [null, [], {}, { type: 'bad', required: true }, { type: 'string' }, { type: 'string', required: 1 }, Object.create({ type: 'string', required: true })]) assert.throws(() => defineTemplate({ ...sample(), slots: { broken: descriptor } }), /broken/);
  assert.throws(() => defineTemplate({ ...sample(), slots: { ' ': { type: 'string', required: true } } }), /slot/);
  defineTemplate({ ...sample(), slots: {} });
  for (const screen of SCREENS) {
    const input = sample(); delete (input.layouts as Record<string, string>)[screen.name];
    assert.throws(() => defineTemplate(input), new RegExp(screen.name));
    for (const value of ['', ' ', 1, null]) assert.throws(() => defineTemplate({ ...sample(), layouts: { ...sample().layouts, [screen.name]: value } }), new RegExp(screen.name));
  }
  assert.throws(() => defineTemplate({ ...sample(), layouts: { ...sample().layouts, desktop: 'x' } }), /desktop/);
  assert.throws(() => defineTemplate({ ...sample(), layouts: Object.create(sample().layouts) }), /phone/);
});

test('DES-TPL-1 shallow types and optional slots', () => {
  const cases: [SlotType, unknown[], unknown[]][] = [
    ['string', ['', 'text'], [null, 0, false, {}, [], new String('x')]],
    ['number', [0, -1, 1.5], [null, '1', NaN, Infinity, -Infinity, new Number(1)]],
    ['boolean', [false, true], [null, 0, 'false', {}]],
    ['array', [[], [null, {}]], [null, {}, 'x', 1]],
    ['object', [{}, { nested: [] }], [null, [], 'x', false]],
  ];
  for (const [type, good, bad] of cases) for (const required of [true, false]) {
    const template = defineTemplate({ ...sample(), slots: { value: { type, required } } });
    for (const value of good) assert.deepEqual(checkContent(template, { value }), []);
    for (const value of bad) {
      const issues = checkContent(template, { value });
      assert.equal(issues.length, 1); assert.equal(issues[0].kind, 'type');
      for (const hint of ['Home', 'value', type]) assert.ok(issues[0].message.includes(hint));
    }
    for (const content of [{}, { value: undefined }, Object.create({ value: good[0] })]) assert.equal(checkContent(template, content).length, required ? 1 : 0);
  }
});

test('DES-TPL-1 aggregates in slot order, ignores extras, no mutation, container boundaries', () => {
  const template = defineTemplate({ ...sample(), slots: {
    title: { type: 'string', required: true }, count: { type: 'number', required: true },
    optional: { type: 'boolean', required: false }, toString: { type: 'string', required: true },
  } });
  const content = { count: '0', optional: null, extra: 3 };
  const before = structuredClone({ template, content });
  assert.deepEqual(checkContent(template, content).map(d => [d.template, d.slot, d.kind]), [
    ['Home', 'title', 'missing'], ['Home', 'count', 'type'], ['Home', 'optional', 'type'], ['Home', 'toString', 'missing'],
  ]);
  assert.deepEqual({ template, content }, before);
  assert.deepEqual(checkContent(template, { title: '', count: 0, toString: '', extra: null }), []);
  for (const bad of [null, undefined, [], 1, 'x']) assert.throws(() => checkContent(template, bad), /Home.*content/);
  assert.throws(() => checkContent({ ...template, driver: 'bad' } as unknown as TemplateDeclaration, {}), /driver/);
});
