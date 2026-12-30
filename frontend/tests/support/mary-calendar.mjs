// Fix the calendar used by copyright text, not the clock used for deadlines.
const instant = Date.parse('2000-01-01T00:00:00.000Z');
globalThis.Date = new Proxy(Date, {
  construct(Date, args, target) { return Reflect.construct(Date, args.length ? args : [instant], target); },
  apply(Date) { return new Date(instant).toString(); },
});
