// Reference for the split rules in specs/rules/05-split.md. It is evidence for the
// specs, not app code.
//   node split-simulation.js            test the rules on random houses
//   node split-simulation.js --vectors  print specs/scenarios/split-vectors.yaml

const roundedShare = (a, b) => Math.floor((2 * a + b) / (2 * b)); // a / b, halves go up

function points(ratings) { // SPLIT-2
  return ratings.map(person => {
    const filled = person.map(r => r ?? 3), sum = filled.reduce((a, b) => a + b, 0);
    return filled.map(r => roundedShare(r * 10000, sum));
  });
}

// types[c]: "turn" or "split". cannot[c]: people who may not get chore c this week.
// totals[p]: running total. Returns the owner of each chore as a joining number from 0.
function split(types, ratings, cannot, totals) {
  const pts = points(ratings), people = ratings.length;
  let best = null;
  const who = [], load = Array(people).fill(0);
  const smaller = (a, b) => { for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return a[i] < b[i]; return false; };
  (function next(c) { // visits lists of owners in number order, so the first best one wins (SPLIT-6)
    if (c === types.length) {
      const score = load.map((v, p) => v + totals[p]).sort((a, b) => b - a);
      score.push(load.reduce((a, b) => a + b, 0));
      if (!best || smaller(score, best.score)) best = { who: [...who], score };
      return;
    }
    for (let p = 0; p < people; p++) {
      if (cannot[c].includes(p)) continue;
      load[p] += pts[p][c];
      if (!best || load[p] + totals[p] <= best.score[0]) { who.push(p); next(c + 1); who.pop(); }
      load[p] -= pts[p][c];
    }
  })(0);
  return best.who;
}

// Plays weeks in which everything is done, and returns each week's input and result.
function play(types, ratings, weeks) {
  const people = ratings.length, pts = points(ratings), history = [], log = [];
  const rounds = types.map(() => []);
  for (let w = 0; w < weeks; w++) {
    const cannot = types.map((t, c) => {
      if (t === 'turn') return [...rounds[c]].sort((a, b) => a - b);
      const a = history.at(-1)?.who[c], b = history.at(-2)?.who[c];
      return a !== undefined && a === b ? [a] : [];
    });
    const totals = ratings.map((_, p) => history.slice(-3).reduce((s, h) => s + h.load[p], 0));
    const who = split(types, ratings, cannot, totals);
    const load = ratings.map((_, p) => who.reduce((s, q, c) => s + (q === p ? pts[p][c] : 0), 0));
    types.forEach((t, c) => { if (t === 'turn') { rounds[c].push(who[c]); if (rounds[c].length === people) rounds[c] = []; } });
    history.push({ who, load });
    log.push({ cannot, totals, who });
  }
  return { history, log };
}

let seed = 1; // the same random houses on every run
function random() {
  seed = (seed + 0x6D2B79F5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
const randomRatings = (people, chores) => Array.from({ length: people }, () => Array.from({ length: chores }, () => 1 + Math.floor(random() * 5)));

function test(people, houses, types, weeks = 12) {
  let broken = 0;
  const worst = [];
  for (let h = 0; h < houses; h++) {
    const ratings = randomRatings(people, types.length), { history } = play(types, ratings, weeks);
    types.forEach((type, c) => {
      const who = history.map(week => week.who[c]);
      if (type === 'turn') { for (let i = 0; i + people <= weeks; i += people) if (new Set(who.slice(i, i + people)).size < people) broken++; }
      else for (let i = 2; i < weeks; i++) if (who[i] === who[i - 1] && who[i] === who[i - 2]) broken++;
    });
    worst.push(Math.max(...ratings.map((_, p) => history.reduce((s, week) => s + week.load[p], 0))) / weeks * people / 10000);
  }
  worst.sort((a, b) => a - b);
  console.log(`${people} people, ${houses} houses, ${types.filter(t => t === 'turn').length} turn + ${types.filter(t => t === 'split').length} split | rules broken: ${broken} | ` +
    `most burdened person against an equal share: middle ${worst[houses >> 1].toFixed(2)}, highest ${worst[houses - 1].toFixed(2)} | above 1.00: ${(worst.filter(v => v > 1.001).length / houses * 100).toFixed(1)}%`);
}

const DEMO = { types: ['turn', 'split', 'split', 'split', 'split', 'split'], ratings: [[5, 2, 3, 4, 4, 1], [4, 4, 1, 3, 2, 3], [4, 3, 2, 5, 3, 5]] };

function vectors() {
  const out = [], add = (title, covers, types, ratings, cannot, totals) =>
    out.push({ title, covers, types, ratings, cannot, totals, owners: split(types, ratings, cannot, totals).map(p => p + 1) });
  const none = n => Array.from({ length: n }, () => []);
  add('Sample house, first week', ['SPLIT-1', 'SPLIT-6'], DEMO.types, DEMO.ratings, none(6), [0, 0, 0]);
  play(DEMO.types, DEMO.ratings, 6).log.slice(1).forEach((l, i) => add(`Sample house, week ${i + 2}`, ['SPLIT-3', 'SPLIT-4', 'SPLIT-5'], DEMO.types, DEMO.ratings, l.cannot, l.totals));
  add('Rating everything 5 equals rating everything 1', ['SPLIT-2'], Array(4).fill('split'), [[5, 5, 5, 5], [1, 1, 1, 1]], none(4), [0, 0]);
  add('A missing rating counts as 3', ['SPLIT-2'], Array(3).fill('split'), [[null, 5, 1], [3, 1, 5]], none(3), [0, 0]);
  add('Points are rounded, halves up', ['SPLIT-2'], Array(3).fill('split'), [[1, 1, 1], [1, 2, 4], [5, 3, 1]], none(3), [0, 0, 0]);
  add('One chore goes to the person with the lowest total', ['SPLIT-5'], ['split'], [[3], [3], [3]], none(1), [9000, 4000, 7000]);
  add('Full tie: the first joining numbers win', ['SPLIT-6'], ['split', 'split'], [[3, 3], [3, 3], [3, 3]], none(2), [0, 0, 0]);
  add('Equal highest totals: the second highest decides', ['SPLIT-6'], ['split', 'split'], [[3, 3], [3, 3], [3, 3]], none(2), [9000, 1000, 0]);
  add('Only one person left in the round', ['SPLIT-3'], ['turn', 'split'], [[5, 1], [1, 5], [3, 3]], [[1, 2], []], [30000, 0, 0]);
  add('Two weeks in a row blocks the person who minds it least', ['SPLIT-4'], ['split', 'split'], [[1, 5], [5, 1]], [[0], []], [0, 0]);
  seed = 7;
  for (const [people, chores] of [[2, 5], [2, 8], [3, 7], [4, 6], [5, 6], [5, 8]]) {
    const types = Array.from({ length: chores }, (_, i) => i < 2 ? 'turn' : 'split'), ratings = randomRatings(people, chores), last = play(types, ratings, 5).log.at(-1);
    add(`Random house, ${people} people and ${chores} chores`, ['SPLIT-3', 'SPLIT-4', 'SPLIT-5', 'SPLIT-6'], types, ratings, last.cannot, last.totals);
  }
  const big = [...Array(2).fill('turn'), ...Array(8).fill('split')], bigRatings = randomRatings(5, 10), end = play(big, bigRatings, 5).log.at(-1);
  add('The largest house: 5 people and 10 chores', ['SPLIT-6', 'SPLIT-11'], big, bigRatings, end.cannot, end.totals);
  const s = v => JSON.stringify(v).replaceAll('"', '').replaceAll(',', ', ');
  console.log('# Made by: node docs/research/split-simulation.js --vectors. Do not edit by hand.\n# People are joining numbers from 1. "cannot" lists who may not get each chore.\narea: split-vectors\nvectors:');
  out.forEach((v, i) => console.log(`  - id: VEC-${String(i + 1).padStart(2, '0')}\n    title: "${v.title}"\n    covers: ${s(v.covers)}\n    types: ${s(v.types)}\n    ratings: ${s(v.ratings)}\n    cannot: ${s(v.cannot.map(c => c.map(p => p + 1)))}\n    totals: ${s(v.totals)}\n    owners: ${s(v.owners)}`));
}

module.exports = { split, points, play, DEMO };
if (require.main === module) {
  if (process.argv[2] === '--vectors') vectors();
  else {
    const one = ['turn', ...Array(5).fill('split')], two = ['turn', 'turn', ...Array(4).fill('split')];
    test(2, 1000, one); test(3, 1000, one); test(4, 300, one); test(5, 60, one);
    test(2, 1000, two); test(3, 1000, two); test(4, 300, two);
  }
}
