"use strict";
const $ = (s) => document.querySelector(s),
  $$ = (s) => [...document.querySelectorAll(s)];
const pct = (v, d = 1) => (v * 100).toFixed(d) + "%",
  num = (n) => n.toLocaleString("en-US");
const signed = (x, d = 0) =>
  (x < 0 ? "−" : x > 0 ? "+" : "") + Math.abs(x).toFixed(d);
const ink = "#102421",
  green = "#106750",
  rust = "#ad3f15",
  mint = "#a3efd1",
  orange = "#ff8553";
const svg = (w, h, label, content) =>
  `<svg role="img" aria-label="${label}" width="100%" viewBox="0 0 ${w} ${h}">${content}</svg>`;
const line = (x, y, X, Y, c, t = 1, extra = "") =>
  `<line x1="${x}" y1="${y}" x2="${X}" y2="${Y}" stroke="${c}" stroke-width="${t}" ${extra}/>`;
const txt = (x, y, s, anchor = "start", c = ink, cls = "") =>
  `<text x="${x}" y="${y}" text-anchor="${anchor}" class="${cls}" style="fill:${c}">${s}</text>`;
const dot = (x, y, r, c) =>
  `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`;
const measure = (s) =>
  Math.max(258, Math.round($(s).getBoundingClientRect().width));
const pad = (n) => String(n).padStart(2, "0");
const clock = (t) => Math.floor((600 - t) / 60) + ":" + pad((600 - t) % 60);
const games = STUDY.games,
  scrub = $("#scrub");
let frame = 0,
  lens = "5";
const readings = {
  5: $("#read").innerHTML,
  1: 'At 6:00, <strong class="mint">Virginia Tech</strong> led 60–54. <strong class="orange">Maryland</strong> was tied 57–57. Then North Carolina hit a three, and Maryland hit one too.',
  end: '<strong class="mint">Virginia Tech</strong> won by four. <strong class="orange">Maryland</strong> won by six. The same score at 5:00 hid two very different ways of getting there.',
};
function setLens(key) {
  pause();
  lens = key;
  select($('[data-lens="' + lens + '"]'), "[data-lens]");
  scrub.min = lens === "1" ? 240 : 0;
  scrub.max = lens === "end" ? 600 : 300;
  scrub.value = scrub.max;
  $("#read").innerHTML = readings[key];
  pathChart();
}
$$("[data-lens]").forEach((b) => (b.onclick = () => setLens(b.dataset.lens)));

function pathChart() {
  const w = measure("#paths"),
    h = Math.round(Math.max(215, Math.min(315, w * 0.48)));
  const start = +scrub.min,
    end = +scrub.max,
    t = +scrub.value,
    X = (s) => 38 + ((w - 94) * (s - start)) / (end - start),
    Y = (m) => 26 + ((9 - m) * (h - 86)) / 12;
  let a = "";
  for (let m = -3; m <= 9; m += 3) {
    a += line(
      38,
      Y(m),
      X(end),
      Y(m),
      m === 0 ? "#acbfb7" : "#3c5750",
      1,
      m === 0 ? 'stroke-dasharray="4 3"' : "",
    );
    a += txt(26, Y(m) + 5, m === 0 ? "Tie" : signed(m), "end", "#cad9d2");
  }
  for (let k = start; k <= end; k += start ? 15 : end === 300 ? 60 : 120) {
    if (
      w < 345 &&
      !start &&
      k > 0 &&
      k < end &&
      k % (end === 300 ? 120 : 240) !== 0
    )
      continue;
    a += txt(X(k), h - 14, clock(k), "middle", "#cad9d2");
  }
  if (lens === "end")
    a +=
      line(X(300), 10, X(300), h - 59, "#bbc9c4", 1, 'stroke-dasharray="3 4"') +
      txt(X(300), 12, "5:00", "middle", "#e2eee8");
  const live = games.map((g) => g.steps.filter((row) => row[0] <= t).at(-1));
  games.forEach((g, j) => {
    const color = j === 0 ? mint : orange;
    function stair(limit) {
      const first = g.steps.filter((r) => r[0] <= start).at(-1);
      const d =
        [
          [start, first[1], first[2]],
          ...g.steps.filter((r) => r[0] > start && r[0] <= limit),
        ]
          .map(([s, h, a], i) =>
            i === 0 ? "M" + X(s) + " " + Y(h - a) : "H" + X(s) + "V" + Y(h - a),
          )
          .join("") +
        "H" +
        X(limit);
      return `<path fill="none" d="${d}" stroke="${color}" stroke-width="${w < 400 ? 3 : 4}" stroke-linejoin="round" ${j ? 'stroke-dasharray="8 4"' : ""}/>`;
    }
    if (t < end) a += '<g opacity=".20">' + stair(end) + "</g>";
    a += stair(t);
    const first = g.steps.filter((r) => r[0] <= start).at(-1);
    const m = first[1] - first[2];
    if (lens !== "end")
      a += txt(
        41,
        Y(m) + (j === 0 && !start ? 19 : -10),
        g.name,
        "start",
        color,
        "marker",
      );
  });
  a += line(X(t), 23, X(t), h - 59, "#edf4f0", 1, 'stroke-dasharray="3 3"');
  const diffs = live.map((r) => r[1] - r[2]);
  diffs.forEach((m, j) => {
    if (j && diffs[0] === m) return;
    const c = diffs[0] === diffs[1] ? "#fff" : j ? orange : mint;
    a += dot(X(t), Y(m), 7, ink) + dot(X(t), Y(m), 5, c);
    if (t === end)
      a += txt(X(t) + 12, Y(m) + 5, signed(m), "start", c, "marker");
  });
  $("#clock").textContent = clock(t);
  scrub.setAttribute("aria-valuetext", clock(t) + " left");
  $("#paths").innerHTML = svg(
    w,
    h,
    (start
      ? "At 6:00 Virginia Tech led by six and Maryland was tied. "
      : "Fourth-quarter margin. Virginia Tech began down three and Maryland up nine. ") +
      "At 5:00 both led by three." +
      (lens === "end" ? " Both won." : ""),
    a,
  );
  $("#scores").innerHTML = games
    .map(
      (g, j) =>
        `<div><b class="${j ? "orange" : "mint"}">${g.name}</b><span class="score">${live[j][1]}–${live[j][2]}</span><small class="delta">${lens === "end" ? "Margin " + signed(diffs[j]) : "Net " + signed(diffs[j] - (start ? [6, 0] : [-3, 9])[j]) + " since " + clock(start)}</small><small>vs. ${g.opponent} · ${g.day}</small></div>`,
    )
    .join("");
}
function pause() {
  cancelAnimationFrame(frame);
  frame = 0;
  $("#replay").textContent = "Replay";
}
function play() {
  if (frame) {
    pause();
    return;
  }
  let start = performance.now();
  scrub.value = scrub.min;
  $("#replay").textContent = "Pause";
  const tick = (now) => {
    scrub.value = Math.min(
      +scrub.max,
      +scrub.min + Math.floor((now - start) / (+scrub.min ? 60 : 18)),
    );
    pathChart();
    if (+scrub.value === +scrub.max) pause();
    else frame = requestAnimationFrame(tick);
  };
  frame = requestAnimationFrame(tick);
}
$("#replay").onclick = play;
scrub.oninput = () => {
  pause();
  pathChart();
};
function jump(e) {
  const rect = $("#paths").getBoundingClientRect();
  pause();
  scrub.value = Math.round(
    +scrub.min +
      ((e.clientX - rect.left - 38) / (rect.width - 94)) *
        (scrub.max - scrub.min),
  );
  pathChart();
}
function select(btn, list) {
  $$(list).forEach((b) =>
    b.setAttribute("aria-pressed", b === btn ? "true" : "false"),
  );
}
$$("[data-pick]").forEach(
  (b) =>
    (b.onclick = () => {
      select(b, "[data-pick]");
      $('[data-lens="end"]').hidden = false;
      setLens("end");
      const response = [
        "Virginia Tech gained six over five minutes, but lost three in the last minute.",
        "Maryland lost six over five minutes, but gained three in the last minute.",
        "You called it close. Both were at home against opponents with similar pregame ratings.",
      ];
      $("#answer").innerHTML =
        "<strong>Both held on, 73–69 and 72–66.</strong> " +
        response[+b.dataset.pick] +
        ' <a href="#story">Follow 1,575 leads</a>.';
    }),
);
let minutes = 1,
  route = "";
const words = ["Gained", "Even", "Lost"];
function drawFlow() {
  arrangePaths();
  const held = $("#hold").checked,
    data = STUDY.windows[held ? "test" : "all"];
  const cells = data.switch[minutes],
    stats = data.flip[minutes],
    n = stats.reduce((sum, r) => sum + r[0], 0),
    flipN = stats[0][0];
  const w = measure("#flow"),
    h = Math.min(356, Math.max(282, w * 0.52)),
    pad = w < 390 ? 59 : 78;
  const gap = 22,
    d = (h - 62 - gap * 2) / n,
    x0 = pad,
    x1 = w - pad;
  const groups = [data.net5, data["net" + minutes]],
    pos = [[], []];
  let blocks = "",
    ribbons = [];
  for (let side = 0; side < 2; side++) {
    const x = side ? x1 : x0,
      anchor = side ? "end" : "start";
    let top = 42;
    blocks += txt(
      side ? w : 0,
      19,
      (side ? minutes + 5 + ":00" : "10:00") + " – 5:00",
      anchor,
      ink,
      "marker",
    );
    groups[side].forEach(([count], i) => {
      const y = top + (d * count) / 2;
      pos[side].push(top);
      blocks +=
        line(x, top, x, top + count * d, ink, 5) +
        txt(side ? w : 0, y - 1, words[i], anchor, ink, "marker") +
        txt(side ? w : 0, y + 16, num(count), anchor, "#475f57");
      top += count * d + gap;
    });
  }
  cells.forEach((row, i) =>
    row.forEach(([count, wins], j) => {
      const id = "" + i + j,
        Y = pos[0][i],
        Z = pos[1][j],
        a = x0 + (x1 - x0) * 0.46,
        b = x1 - (x1 - x0) * 0.46,
        k = count * d;
      pos[0][i] += k;
      pos[1][j] += k;
      const path =
        "M" +
        x0 +
        "," +
        Y +
        " C" +
        a +
        "," +
        Y +
        " " +
        b +
        "," +
        Z +
        " " +
        x1 +
        "," +
        Z +
        " v" +
        k +
        " C" +
        b +
        "," +
        (Z + k) +
        " " +
        a +
        "," +
        (Y + k) +
        " " +
        x0 +
        "," +
        (Y + k) +
        " Z";
      const flip = Math.abs(i - j) === 2,
        on = route === id;
      const hue =
        id === "02"
          ? green
          : id === "20"
            ? rust
            : on
              ? ink
              : i === j
                ? "#afc3ba"
                : "#cbd8d0";
      const opacity = route && !on ? (flip ? 0.32 : 0.44) : flip ? 0.91 : 1;
      ribbons.push([
        on ? 2 : flip ? 1 : 0,
        `<path data-cell="${id}" d="${path}" fill="${hue}" opacity="${opacity}" stroke="#fbfaf5" stroke-width="0.8"><title>${words[i]} to ${words[j]} · ${wins} wins in ${count} games</title></path>`,
      ]);
    }),
  );
  $("#flow").innerHTML = svg(
    w,
    h,
    `Net change over five minutes compared with ${minutes} minute(s). ${flipN} of ${n} games reversed. All counts follow in the table.`,
    ribbons
      .sort((a, b) => a[0] - b[0])
      .map((r) => r[1])
      .join("") + blocks,
  );
  $("#scope").textContent =
    (held ? "2024–25 to 2025–26" : "2019–20 to 2025–26") +
    " · " +
    num(n) +
    " games";
  $("#flip").innerHTML =
    "<strong>" +
    pct(flipN / n) +
    "</strong><br>" +
    num(flipN) +
    " games switched from a gain to a loss or vice versa.";
  $("#balance").textContent =
    "Over the last " +
    minutes +
    " minute" +
    (minutes === 1 ? "" : "s") +
    ", " +
    num(stats[2][0]) +
    " moved the same way as over five. In " +
    num(stats[1][0]) +
    ", at least one window was even.";
  $$("[data-route]").forEach((btn) => {
    const [i, j] = btn.dataset.route;
    btn.innerHTML =
      "<i></i>" +
      words[i] +
      " then " +
      words[j].toLowerCase() +
      " <b>" +
      cells[i][j][0] +
      "</b>";
    btn.setAttribute("aria-pressed", String(route === btn.dataset.route));
  });
  const selected = route ? cells[route[0]][route[1]] : stats[0];
  const [count, k, l, hig] = selected;
  const label = route
    ? words[route[0]] +
      " over five, " +
      words[route[1]].toLowerCase() +
      " over " +
      minutes +
      " min"
    : "All reversals";
  $("#detail").innerHTML =
    "<b>" +
    label +
    "</b><br>" +
    k +
    " wins in " +
    count +
    " games" +
    (count >= 5
      ? " · <strong>" +
        pct(k / count) +
        "</strong><br><small>95% Wilson interval " +
        pct(l) +
        "–" +
        pct(hig) +
        "</small>"
      : " · Small sample");
  const grid = $("#grid");
  if (!grid)
    $("#counts").innerHTML =
      '<table id="grid"><caption></caption><thead><tr><th>Five min</th>' +
      words.map((x) => '<th scope="col">' + x + "</th>").join("") +
      "</tr></thead><tbody>" +
      cells
        .map(
          (r, i) =>
            '<tr><th scope="row">' +
            words[i] +
            "</th>" +
            r
              .map(
                (_, j) =>
                  '<td><button data-path="' + i + j + '"></button></td>',
              )
              .join("") +
            "</tr>",
        )
        .join("") +
      '</tbody></table><p class="note">Tap a count for the win rate. Tap again to reset.</p>';
  $("#grid caption").textContent =
    "Rows show 5 min. Columns show " + minutes + " min.";
  $$("[data-path]").forEach((btn) => {
    const [i, j] = btn.dataset.path;
    btn.textContent = cells[i][j][0];
    btn.setAttribute(
      "aria-label",
      words[i] + " to " + words[j] + ", " + btn.textContent + " games",
    );
    btn.setAttribute("aria-pressed", String(route === btn.dataset.path));
    btn.onclick = () => focusRoute(btn.dataset.path);
  });
}
function focusRoute(id) {
  route = route === id ? "" : id;
  drawFlow();
}
$$("[data-route]").forEach(
  (b) => (b.onclick = () => focusRoute(b.dataset.route)),
);
$("#flow").onclick = (e) => {
  if (e.target.dataset.cell) focusRoute(e.target.dataset.cell);
};
$$("[data-min]").forEach(
  (b) =>
    (b.onclick = () => {
      minutes = +b.dataset.min;
      select(b, "[data-min]");
      drawFlow();
    }),
);
let sorting = "net5",
  manual = false;
function split(type) {
  sorting = type;
  select($('[data-sort="' + type + '"]'), "[data-sort]");
  const labels =
    type === "rating"
      ? ["Rated 50+ higher", "Under 50 apart", "Rated 50+ lower"]
      : ["Gained ground", "No change", "Lost ground"];
  const held = $("#holdRates").checked;
  $("#timeScope").textContent = held
    ? "490 games in the final two seasons."
    : "1,575 games across all seven seasons.";
  const rows = STUDY.windows[held ? "test" : "all"][type];
  $("#splitChart").innerHTML =
    rows
      .map(
        ([n, k, l, h], i) =>
          `<div class="group"><div class="rowtop"><span>${labels[i]}</span><small>${k} of ${n}</small><b>${pct(k / n)}</b></div>${band(k / n, l, h, green)}<div class="tinydata">95% interval · ${pct(l)} to ${pct(h)}</div></div>`,
      )
      .join("") + axis;
}
$$("[data-sort]").forEach(
  (b) =>
    (b.onclick = () => {
      manual = true;
      split(b.dataset.sort);
    }),
);
$("#hold").onchange = () => {
  drawFlow();
};
$("#holdRates").onchange = () => split(sorting);
function scrollScene() {
  const doc = document.documentElement;
  $("#progress").style.width =
    (100 * scrollY) / Math.max(1, doc.scrollHeight - innerHeight) + "%";
  if (manual || innerWidth <= 840) return;
  const next =
    $("#prior").getBoundingClientRect().top < innerHeight * 0.51
      ? "rating"
      : "net5";
  if (next !== sorting) split(next);
}
window.addEventListener("scroll", scrollScene, { passive: true });
const band = (x, lo, hi, color) =>
  `<div class="band" aria-hidden="true" style="color:${color}"><u style="left:50%"></u><i style="left:${lo * 100}%;width:${100 * (hi - lo)}%"></i><b style="left:${100 * x}%"></b></div>`;
const axis =
  '<div class="rateaxis" aria-hidden="true"><span>0%</span><span>50%</span><span>100%</span></div>';
const pred = (b, m, v, e, d) =>
  1 / (1 + Math.exp(-b[0] * m - b[1] * v - (b[2] * e) / 100 - b[3] * d));
function quantile(a, p) {
  const j = (a.length - 1) * p,
    i = Math.floor(j);
  return a[i] + (j - i) * (a[i + 1] - a[i]);
}
function interval(a) {
  const z = a.slice().sort((u, v) => u - v);
  return [quantile(z, 0.025), quantile(z, 0.975)];
}
function simulate() {
  const m = +$("#lead").value,
    d = +$("#run").value,
    g = +$("#rating").value,
    v = +$("#venue").value;
  $("#leadText").textContent = signed(m);
  $("#runText").textContent = "A " + signed(d) + " / B " + signed(-d);
  $("#ratingText").textContent = "A " + signed(g) + " / B " + signed(-g);
  let html = "",
    out = [],
    draws = [];
  [1, -1].forEach((s, i) => {
    const col = i ? orange : mint;
    const f = (b) => pred(b, m, v, s * g, s * d);
    const x = f(STUDY.models.coefficients.path);
    out.push(x);
    const a = STUDY.draws.map(f);
    draws.push(a);
    const [lo, hi] = interval(a);
    html += `<div class="simhead" style="color:${col}"><b>Team ${i ? "B" : "A"}</b><strong>${pct(x)}</strong></div><div class="simdesc">Started ${m - s * d === 0 ? "tied" : (m - s * d > 0 ? "up " : "down ") + Math.abs(m - s * d)} · Elo ${signed(s * g)} · <span>95% range ${pct(lo)}–${pct(hi)}</span></div>${band(x, lo, hi, col)}`;
  });
  const dif = out[0] - out[1],
    [lo, hi] = interval(draws[0].map((v, i) => v - draws[1][i]));
  html +=
    axis +
    `<div class="gap"><b>Gap in win chance (A − B) &nbsp; ${signed(dif * 100, 2)} percentage points</b><span>95% interval &nbsp; ${signed(lo * 100, 2)} to ${signed(hi * 100, 2)} percentage points</span><span>${lo === hi ? "These scenarios are identical." : lo <= 0 && hi >= 0 ? "The range includes zero. Either team could have the edge." : (lo > 0 ? "A" : "B") + " has the higher estimate across this interval."}</span></div>`;
  $("#sim").innerHTML = html;
  const perHundred = out.map((p) => Math.round(p * 100));
  $("#bench").innerHTML =
    '<span>Expected wins per 100 games</span><div><b class="mint">A &nbsp;' +
    perHundred[0] +
    '</b><b class="orange">B &nbsp;' +
    perHundred[1] +
    "</b></div><small>" +
    (lo === hi
      ? "Same assumptions, same forecast."
      : lo <= 0 && hi >= 0
        ? "Too close to call. The range covers zero."
        : (lo > 0 ? "Team A" : "Team B") + " has the clearer edge.") +
    "</small>";
  const points = (b) => ((2 * g * b[2]) / 100 + 2 * d * b[3]) / b[0];
  const value = points(STUDY.models.coefficients.path);
  const [low, high] = interval(STUDY.draws.map(points));
  $("#effective").innerHTML =
    "<strong>" +
    signed(value, 2) +
    "</strong> points for A vs. B <span>95% interval " +
    signed(low, 2) +
    " to " +
    signed(high, 2) +
    "</span>";
  const width = measure("#ruler"),
    extent = Math.max(2, Math.ceil(Math.max(Math.abs(low), Math.abs(high))));
  const X = (x) => width / 2 + (x * (width / 2 - 16)) / extent;
  let content = line(X(-extent), 19, X(extent), 19, "#6e8d80");
  for (let j = -extent; j <= extent; j++) {
    content += line(
      X(j),
      j ? 14 : 3,
      X(j),
      j ? 24 : 33,
      j ? "#b2cac0" : "white",
      j ? 1 : 1.5,
    );
    if (width > 370 || extent < 4 || j === 0 || j % 2 === 0)
      content += txt(X(j), 49, signed(j), "middle", "#d2e5dc");
  }
  content +=
    line(X(low), 19, X(high), 19, mint, 5) +
    dot(X(value), 19, 7, ink) +
    dot(X(value), 19, 5, mint);
  $("#ruler").innerHTML = svg(
    width,
    54,
    "Model advantage for Team A, in equivalent points of lead. " +
      signed(value, 2) +
      " points.",
    content,
  );

  const neighbors = [1, -1].map(
    (sign) => STUDY.support[v][m - 1][(150 + sign * g) / 25][8 + sign * d],
  );
  $("#near").innerHTML =
    "<b>Nearby training games</b> &nbsp; A · " +
    neighbors[0] +
    " &nbsp; B · " +
    neighbors[1] +
    (Math.min(...neighbors) < 10
      ? "<br>Fewer than ten for at least one team. The estimate relies heavily on model assumptions."
      : "");
}
$$(".sliders input,.sliders select").forEach(
  (el) =>
    (el.oninput = () => {
      select(null, "[data-set]");
      simulate();
    }),
);
$$("[data-set]").forEach(
  (b) =>
    (b.onclick = () => {
      const [m, d, g] = {
        path: [3, 6, 0],
        elo: [3, 0, 100],
        both: [3, 6, -100],
      }[b.dataset.set];
      $("#lead").value = m;
      $("#run").value = d;
      $("#rating").value = g;
      $("#venue").value = 0;
      select(b, "[data-set]");
      simulate();
    }),
);
const test = STUDY.models.test;
const rel = (v) => signed(v * 100, Math.abs(v) < 0.00005 ? 3 : 2) + "%";
let sample = "test";
function gainChart() {
  const results = STUDY.extension[sample];
  const w = measure("#gain"),
    h = 344,
    x = (v) => 16 + ((v + 0.02) / 0.065) * (w - 42);
  let a = "";
  for (let k of [-2, -1, 0, 1, 2, 3, 4]) {
    if (w < 370 && k % 2) continue;
    for (let i = 0; i < 4; i++)
      a += line(
        x(k / 100),
        i * 79 + 29,
        x(k / 100),
        i * 79 + 50,
        k === 0 ? ink : "#c7d2ce",
        k === 0 ? 1.6 : 1,
      );
    a += txt(x(k / 100), 334, signed(k) + "%", "middle");
  }
  const labels = [
    "Pregame Elo",
    "Five-minute swing",
    "Unanswered points",
    "Likely possession",
  ];
  const accessible = [];
  ["rating", "net", "streak", "control"].forEach((key, i) => {
    const y = 39 + i * 79,
      [m, l, r] = results[key],
      color = l > 0 ? green : rust;
    accessible.push(
      labels[i] + " " + rel(m) + ", 95% interval " + rel(l) + " to " + rel(r),
    );
    a +=
      txt(0, y - 22, labels[i], "start", ink, "marker") +
      txt(w, y - 22, rel(m), "end", color, "marker");
    a +=
      line(x(l), y, x(r), y, color, 4) +
      line(x(l), y - 5, x(l), y + 5, color, 2) +
      line(x(r), y - 5, x(r), y + 5, color, 2) +
      dot(x(m), y, 4.6, color);
    a += txt(
      0,
      y + 28,
      "95% interval   " + rel(l) + " to " + rel(r),
      "start",
      "#455b53",
    );
  });
  $("#gain").innerHTML = svg(w, h, accessible.join(". "), a);
  $("#verdict").innerHTML =
    sample === "test"
      ? "<b>Knowing team strength cut forecast error by 2.80%.</b> In 4,510 close games, adding the scoring swing then cut error by less than 0.01%. That tiny change could be noise."
      : "<b>No clear winner among the four clues.</b> In just 490 games up three, every range crosses zero. The clearer result for team strength comes from the wider sample.";
  const table = (title, heads, rows) =>
    "<table><caption>" +
    title +
    "</caption><thead><tr>" +
    heads.map((t) => '<th scope="col">' + t + "</th>").join("") +
    "</tr></thead><tbody>" +
    rows
      .map(
        (r) => "<tr>" + r.map((t) => "<td>" + t + "</td>").join("") + "</tr>",
      )
      .join("") +
    "</tbody></table>";
  $("#sensitivity").innerHTML =
    table(
      "Error reduction · 4,510 test games",
      ["Window", "Net change", "95% interval"],
      [1, 2, 3, 4, 5].map((k) => {
        const [m, l, r] = STUDY.extension.test[k === 5 ? "net" : "net" + k];
        return [k + " min", rel(m), rel(l) + " to " + rel(r)];
      }),
    ) +
    table(
      "One season ahead · error reduction",
      ["Ending", "Elo", "Five minutes"],
      [2023, 2024, 2025, 2026].map((y) => {
        const o = STUDY.extension["forward" + y];
        return [y, rel(o.rating[0]), rel(o.net[0])];
      }),
    );
}
$$("[data-sample]").forEach(
  (b) =>
    (b.onclick = () => {
      sample = b.dataset.sample;
      select(b, "[data-sample]");
      gainChart();
    }),
);
let bonus = 1;
function trade() {
  const formatLead = (x) => Number(x.toFixed(2)).toString();
  $("#bonusRead").textContent =
    bonus === 0
      ? "Both leads stay at 3. The model gives no extra credit for the scoring trend."
      : "Both teams lead by 3. With this bonus, the model treats the rising team as " +
        formatLead(3 + bonus / 2) +
        " ahead and the falling team as " +
        formatLead(3 - bonus / 2) +
        " ahead.";
  const w = measure("#tradeChart"),
    h = 176,
    x = (v) => 18 + ((v + 0.025) / 0.05) * (w - 36);
  let a = "",
    accessible = [];
  for (let i = -2; i <= 2; i++) {
    a += line(
      x(i / 100),
      28,
      x(i / 100),
      138,
      i === 0 ? ink : "#bdc8c1",
      i === 0 ? 1.6 : 1,
    );
    a += txt(x(i / 100), 164, signed(i) + "%", "middle");
  }
  ["test", "three"].forEach((group, i) => {
    const { n, relative } = STUDY.benchmark[group].find(
      (r) => r.weight === bonus,
    );
    const [mid, lo, hi] = relative,
      y = 39 + i * 76,
      c = lo > 0 ? green : hi < 0 ? rust : ink;
    const label = (i ? "Up three" : "Within ten") + " · " + num(n);
    const summary = bonus === 0 ? "Baseline" : rel(mid);
    const ci =
      bonus === 0
        ? "No bonus applied"
        : "95% interval " + rel(lo) + " to " + rel(hi);
    accessible.push(label + " " + summary + " " + ci);
    a +=
      txt(0, y - 22, label, "start", ink, "marker") +
      txt(w, y - 22, summary, "end", c, "marker");
    a +=
      line(x(lo), y, x(hi), y, c, 4) +
      line(x(lo), y - 6, x(lo), y + 6, c, 2) +
      line(x(hi), y - 6, x(hi), y + 6, c, 2) +
      dot(x(mid), y, 5, c);
    a += txt(0, y + 26, ci, "start", "#455b53");
  });
  $("#tradeChart").innerHTML = svg(w, h, accessible.join(". "), a);
}
$$("[data-bonus]").forEach(
  (b) =>
    (b.onclick = () => {
      select(b, "[data-bonus]");
      bonus = +b.dataset.bonus;
      trade();
    }),
);
function calibration() {
  const w = measure("#cal"),
    h = Math.min(390, w * 0.93),
    x = (v) => 43 + (w - 63) * v,
    y = (v) => h - 50 - (h - 90) * v;
  let a = txt(0, 14, "Observed home win rate", "start", ink, "marker");
  for (let k = 0; k <= 4; k++) {
    const p = k / 4;
    a +=
      line(x(0), y(p), x(1), y(p), "#cbd3cd") +
      txt(36, y(p) + 4, pct(p, 0), "end") +
      txt(x(p), y(0) + 21, pct(p, 0), "middle");
  }
  a += line(x(0), y(0), x(1), y(1), "#637c71", 1.5, 'stroke-dasharray="4 5"');
  a += txt(
    (x(0) + x(1)) / 2,
    h - 2,
    "Predicted home win probability",
    "middle",
  );
  for (const r of STUDY.calibration) {
    const X = x(r.forecast),
      Y = y(r.actual);
    a +=
      "<g><title>" +
      pct(r.forecast) +
      " predicted, " +
      pct(r.actual) +
      " actual, n = " +
      r.games +
      "</title>" +
      line(X, y(r.lo), X, y(r.hi), green, 2) +
      dot(X, Y, 4.4, green) +
      "</g>";
  }
  $("#cal").innerHTML = svg(
    w,
    h,
    "Actual outcomes broadly track forecasts, with overprediction in the 50 to 60 percent band.",
    a,
  );
  $("#metricTable").innerHTML =
    "<table><thead><tr><th>Inputs added</th><th>Brier</th><th>Log loss</th></tr></thead><tbody>" +
    ["score", "strength", "path"]
      .map(
        (k, i) =>
          "<tr><td>" +
          ["Margin, venue", "+ Elo", "+ Net change"][i] +
          "</td><td>" +
          test.metrics[k].brier.toFixed(6) +
          "</td><td>" +
          test.metrics[k].log_loss.toFixed(6) +
          "</td></tr>",
      )
      .join("") +
    "</tbody></table>";
}
$("#audit").ontoggle = () => {
  if ($("#audit").open) calibration();
};
const options = (x) => x.map((s) => "<option>" + s + "</option>").join("");
$("#school").innerHTML = options(Object.keys(STUDY.schools));
$("#school").value = "Illinois";
$("#season").innerHTML = options([
  "All seasons",
  2026,
  2025,
  2024,
  2023,
  2022,
  2021,
  2020,
]);
function teams() {
  const key = $("#school").value,
    year = $("#season").value,
    rows = STUDY.schools[key][year];
  const [n, k] = rows[0];
  $("#teamSummary").textContent =
    n === 0
      ? "No qualifying leads in this selection."
      : num(k) +
        (k === 1 ? " win in " : " wins in ") +
        num(n) +
        " game" +
        (n === 1 ? "" : "s") +
        " with a lead of 1–10 points." +
        " The one-minute and five-minute swings pointed in opposite directions in " +
        num(rows[0][4]) +
        (rows[0][4] === 1 ? " game." : " games.") +
        (n < 15 ? " Small sample." : "");
  $("#teamChart").innerHTML =
    rows
      .slice(1)
      .map(([n, k, l, h], i) => {
        const rate = n >= 5 ? pct(k / n) : "";
        return (
          '<div class="group"><div class="rowtop"><span>' +
          ["1–3", "4–6", "7–10"][i] +
          " points</span><small>" +
          num(k) +
          " of " +
          num(n) +
          "</small><b>" +
          rate +
          "</b></div>" +
          (n >= 5
            ? band(k / n, l, h, green) +
              '<div class="tinydata">95% interval · ' +
              pct(l) +
              " to " +
              pct(h) +
              "</div>"
            : '<div class="tinydata">' +
              (n ? "Small sample" : "No qualifying games") +
              "</div>") +
          "</div>"
        );
      })
      .join("") + (rows.slice(1).some((r) => r[0] >= 5) ? axis : "");
}
$("#season").onchange = teams;
$("#school").onchange = teams;
// Keep a single set of controls, records and focus targets across viewport changes.
const narrow = matchMedia("(max-width: 840px)");
let pathView = "grid";
function arrangePaths() {
  const small = narrow.matches;
  const isGrid = small && pathView === "grid";
  const place = (child, parent) => {
    if ($(child).parentNode !== $(parent)) $(parent).append($(child));
  };
  place("#counts", small ? "#mobileTable" : "#matrix");
  place("#detail", small ? "#mobileDetail" : "#desktopDetail");
  $("#matrix").hidden = small;
  $("#mobileTable").hidden = !isGrid;
  $("#viewSwitch").hidden = !small;
  $("#flow").hidden = isGrid;
  $("#ribbons").hidden = isGrid;
  $("#flowCaption").hidden = isGrid;
  select($('[data-view="' + pathView + '"]'), "[data-view]");
}
$$("[data-view]").forEach(
  (b) =>
    (b.onclick = () => {
      pathView = b.dataset.view;
      drawFlow();
    }),
);
function menu(on) {
  $("#navOpen").setAttribute("aria-expanded", String(on));
  $("#sections").classList.toggle("show", on);
}
$("#navOpen").onclick = () => menu(!$("#sections").classList.contains("show"));
document.addEventListener("click", (e) => {
  if (!e.target.closest("#navOpen")) menu(false);
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && $("#sections").classList.contains("show")) {
    menu(false);
    $("#navOpen").focus();
  }
});
narrow.addEventListener("change", () => {
  menu(false);
  drawFlow();
});

// Ignore vertical page scrolls on the score plot. A tap or horizontal drag still scrubs.
let origin = null;
$("#paths").onpointerdown = (e) => {
  if (!e.isPrimary) return;
  origin = { x: e.clientX, y: e.clientY, moved: false };
  $("#paths").setPointerCapture(e.pointerId);
};
$("#paths").onpointermove = (e) => {
  if (!origin || !e.isPrimary) return;
  const dx = Math.abs(e.clientX - origin.x),
    dy = Math.abs(e.clientY - origin.y);
  if (!origin.moved && dy > 7 && dy > dx) {
    origin = null;
    return;
  }
  if (dx > 6 || origin.moved) {
    origin.moved = true;
    jump(e);
  }
};
$("#paths").onpointerup = (e) => {
  if (origin && e.isPrimary) jump(e);
  origin = null;
};
$("#paths").onpointercancel = () => {
  origin = null;
};
for (const input of $$(".sliders input[type=range]")) {
  const row = document.createElement("div");
  row.className = "nudge";
  input.before(row);
  const name = { run: "swing", rating: "Elo gap", lead: "lead" }[input.id];
  function changeBy(dir) {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = dir === 1 ? "+" : "−";
    b.setAttribute(
      "aria-label",
      (dir === 1 ? "Increase " : "Decrease ") + name,
    );
    b.setAttribute("aria-controls", input.id);
    b.onclick = () => {
      if (dir === 1) input.stepUp();
      else input.stepDown();
      input.dispatchEvent(new Event("input", { bubbles: true }));
    };
    return b;
  }
  row.append(changeBy(-1), input, changeBy(1));
}

// Short reading path. Every score and chart mark comes from the same study payload.
const tour = $("#tour"),
  wData = STUDY.windows.all;
let page = 0;
function tourLines(t) {
  const x = (s) => 34 + ((s - t) * 300) / (300 - t);
  const y = (m) => 12 + (9 - m) * 9;
  let a = "";
  for (const m of [9, 6, 3, 0, -3]) {
    a += line(x(t), y(m), x(300), y(m), m === 0 ? "#91a9a1" : "#38564f", 1);
    a += txt(26, y(m) + 4, m ? signed(m) : "Tie", "end", "#c3d6ce");
  }
  for (const sec of [t, (t + 300) / 2, 300])
    a += txt(x(sec), 144, clock(sec), "middle", "#d2e0da");
  games.forEach((g, j) => {
    const [_, h, v] = g.steps.filter((r) => r[0] <= t).at(-1);
    const d =
      "M" +
      x(t) +
      "," +
      y(h - v) +
      g.steps
        .filter((r) => r[0] > t && r[0] <= 300)
        .map(([s, home, away]) => "H" + x(s) + "V" + y(home - away))
        .join("") +
      "H" +
      x(300);
    a +=
      '<path d="' +
      d +
      '" stroke-width="3.4" fill="none" stroke="' +
      (j ? orange : mint) +
      '" ' +
      (j ? 'stroke-dasharray="7 3"' : "") +
      "/>";
  });
  a +=
    dot(x(300), y(3), 5, "white") +
    txt(x(300) + 8, y(3) + 5, "+3", "start", "#ffffff", "marker");
  return (
    '<div class="tourLines" aria-hidden="true">' +
    svg(368, 150, "Margin", a) +
    "</div>"
  );
}
function compareAt(t) {
  const score = ([_, h, a]) => h + "–" + a;
  return (
    tourLines(t) +
    '<div class="atClock"><div><span>Home team</span><span>' +
    clock(t) +
    "</span><span>5:00</span><span>Net</span></div>" +
    games
      .map((g, i) => {
        const at = (sec) => g.steps.filter((r) => r[0] <= sec).at(-1);
        const start = at(t),
          end = at(300),
          delta = end[1] - end[2] - start[1] + start[2];
        return (
          '<div><b class="' +
          (i ? "orange" : "mint") +
          '">' +
          g.name +
          "</b><span>" +
          score(start) +
          "</span><span>" +
          score(end) +
          "</span><strong>" +
          signed(delta) +
          "</strong></div>"
        );
      })
      .join("") +
    "</div>"
  );
}
function showDots() {
  const groups = wData.flip[1],
    total = groups.reduce((n, r) => n + r[0], 0);
  const rev = groups[0][0];
  const points = Array.from({ length: total }, (_, i) =>
    dot(
      3 + 6 * (i % 63),
      3 + 6 * Math.floor(i / 63),
      2.18,
      i < rev ? orange : "#77918a",
    ),
  ).join("");
  return (
    '<div class="swarm">' +
    svg(
      378,
      150,
      num(rev) +
        " out of " +
        num(total) +
        " games switched direction. Each dot is a game.",
      points,
    ) +
    '</div><p class="legend"><span>' +
    num(rev) +
    " reversed</span><span>" +
    num(total - rev) +
    " others</span></p>"
  );
}
function winBars() {
  return (
    '<div class="fastBars">' +
    [0, 2]
      .map((idx, i) => {
        const [n, w] = wData.net5[idx],
          p = w / n;
        return (
          "<div><span>" +
          (i ? "Lost ground" : "Gained ground") +
          "</span><b>" +
          pct(p) +
          '</b></div><div class="trackRate" aria-hidden="true"><i style="width:' +
          pct(p, 4) +
          '"></i></div>'
        );
      })
      .join("") +
    "</div>"
  );
}
const chapters = [
  [
    "Which lead feels safer?",
    "Five minutes left. Both lead 60–57.",
    "Virginia Tech rallied. Maryland’s lead shrank.",
    "Start at 6:00",
  ],
  [
    "Both trends flip.",
    "Zoom in on 6:00–5:00.",
    "Virginia Tech lost ground. Maryland gained it. Both won.",
    "See 1,575 games",
  ],
  [
    "One game in five.",
    "One dot per game. All up three at 5:00.",
    "Compare five minutes with one. In 316 games, gains became losses or vice versa.",
    "Who won?",
  ],
  [
    "Almost a tie.",
    "Win rates by five-minute trend",
    "Both won about seven in ten. A rally? Ask “Since when?”",
    "Explore evidence",
  ],
];
function turn(k) {
  page = k;
  const [title, cue, take, next] = chapters[k];
  $("#tourTitle").textContent = title;
  $("#cue").textContent = cue;
  $("#tourViz").innerHTML =
    k < 2 ? compareAt(k ? 240 : 0) : k === 2 ? showDots() : winBars();
  $("#take").textContent = take;
  $("#next").textContent = next;
  $("#count").textContent = k + 1 + " / 4";
  $("#prev").disabled = !k;
  $("#checkRead").hidden = k !== 3;
  $("#feedback").textContent = "";
  select(null, "[data-recall]");
  $$(".track i").forEach((el, i) => el.classList.toggle("past", i <= k));
  $("#pageTurn").scrollTop = 0;
  $("#scene").focus({ preventScroll: true });
}
function openTour() {
  pause();
  menu(false);
  tour.showModal();
  document.documentElement.classList.add("tourMode");
  turn(0);
}
$("#tourStart").onclick = openTour;
$("#prev").onclick = () => {
  if (page > 0) turn(page - 1);
};
$("#next").onclick = () => {
  if (page < 3) {
    turn(page + 1);
    return;
  }
  tour.close();
  $("#story").setAttribute("tabindex", "-1");
  $("#story").focus({ preventScroll: true });
  $("#story").scrollIntoView();
};
$("#closeTour").onclick = () => tour.close();
tour.onclose = () => document.documentElement.classList.remove("tourMode");
tour.addEventListener("keydown", (e) => {
  if (e.key === "ArrowLeft" && page > 0) turn(page - 1);
  if (e.key === "ArrowRight" && page < 3) turn(page + 1);
});
$$("[data-recall]").forEach(
  (btn) =>
    (btn.onclick = () => {
      select(btn, "[data-recall]");
      $("#feedback").textContent =
        btn.dataset.recall === "trend"
          ? "Exactly. Same leader, different trend."
          : "The leader stayed the same. Only the scoring trend flipped.";
      $("#feedback").scrollIntoView({ block: "nearest" });
    }),
);

function draw() {
  simulate();
  trade();
  pathChart();
  drawFlow();
  split(sorting);
  gainChart();
  if ($("#audit").open) calibration();
  scrollScene();
}
teams();
draw();
document.fonts.ready.then(draw);
let timer;
window.addEventListener("resize", () => {
  clearTimeout(timer);
  timer = setTimeout(draw, 90);
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) pause();
});
