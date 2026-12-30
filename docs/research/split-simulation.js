// Tests the splitting rules in product-spec.md, section 5, on random houses.
// This is evidence for the spec, not app code. Run: node split-simulation.js
// "turn" = Everyone's turn: nobody repeats until everyone has had it.
// "flex" = App splits it: never the same person more than two weeks in a row.

// Returns the best split for one week. ratings[person][chore] is 1 to 5.
// history is a list of earlier weeks: { who: [person per chore], load: [burden per person] }
function splitWeek(ratings, types, history) {
  const people = ratings.length, chores = types.length;

  // 1. Scale each person's ratings to a total of 100.
  const scaled = ratings.map(r => {
    const sum = r.reduce((a, b) => a + b);
    return r.map(v => v / sum * 100);
  });

  // 2. Find who may not get each chore this week.
  const banned = types.map((type, c) => {
    const past = history.map(week => week.who[c]), n = past.length;
    if (type === 'turn') return past.slice(n - n % people);
    return n > 1 && past[n - 1] === past[n - 2] ? [past[n - 1]] : [];
  });

  // 3. Try every split. Keep the one whose most burdened person carries least over
  //    the last three weeks plus this one. 4. On a tie, take the least total burden.
  const recent = ratings.map((_, p) => history.slice(-3).reduce((sum, week) => sum + week.load[p], 0));
  let best = null;
  for (let option = 0; option < people ** chores; option++) {
    const who = [], load = Array(people).fill(0);
    let rest = option, allowed = true;
    for (let c = 0; c < chores && allowed; c++) {
      const p = rest % people;
      rest = Math.floor(rest / people);
      allowed = !banned[c].includes(p);
      who.push(p);
      load[p] += scaled[p][c];
    }
    if (!allowed) continue;
    const score = load.map((v, p) => v + recent[p]).sort((a, b) => b - a);
    score.push(load.reduce((a, b) => a + b));
    const i = best ? score.findIndex((v, k) => Math.abs(v - best.score[k]) > 1e-9) : 0;
    if (!best || (i >= 0 && score[i] < best.score[i])) best = { who, load, score };
  }
  return best;
}

// Same random numbers on every run, so the result can be checked.
let seed = 1;
function random() {
  seed = (seed + 0x6D2B79F5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}

function simulate(people, houses, weeks) {
  const types = ['turn', 'flex', 'flex', 'flex', 'flex', 'flex']; // toilet, then five others
  let broken = 0;
  const worst = [];
  for (let h = 0; h < houses; h++) {
    const ratings = Array.from({ length: people }, () => types.map(() => 1 + Math.floor(random() * 5)));
    const history = [];
    for (let w = 0; w < weeks; w++) history.push(splitWeek(ratings, types, history));
    types.forEach((type, c) => {
      const who = history.map(week => week.who[c]);
      if (type === 'turn') {
        for (let i = 0; i + people <= weeks; i += people) if (new Set(who.slice(i, i + people)).size < people) broken++;
      } else {
        for (let i = 2; i < weeks; i++) if (who[i] === who[i - 1] && who[i] === who[i - 2]) broken++;
      }
    });
    const totals = ratings.map((_, p) => history.reduce((sum, week) => sum + week.load[p], 0) / weeks);
    worst.push(Math.max(...totals) * people / 100); // 1.00 is an equal share
  }
  worst.sort((a, b) => a - b);
  const over = worst.filter(v => v > 1.0001).length;
  console.log(`${people} people, ${houses} houses, ${weeks} weeks | rules broken: ${broken} | most burdened person, as a multiple of an equal share: ` +
    `middle ${worst[houses >> 1].toFixed(2)}, highest ${worst[houses - 1].toFixed(2)} | houses with someone above an equal share: ${(over / houses * 100).toFixed(1)}%`);
}

module.exports = { splitWeek };
if (require.main === module) {
  simulate(2, 1000, 12);
  simulate(3, 1000, 12);
  simulate(4, 300, 12);
  simulate(5, 60, 12);
}
