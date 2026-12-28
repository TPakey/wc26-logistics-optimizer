/* Alle Zahlen kommen aus data.json (tools/export_site_data.py), die Karte aus karte.json. */
const $ = s => document.querySelector(s), html = document.documentElement;
const nf = new Intl.NumberFormat('en-US'), km = n => nf.format(Math.round(n)) + ' km';
const pct = n => new Intl.NumberFormat('en-US', {minimumFractionDigits: 1, maximumFractionDigits: 1}).format(n).replace('-', '−') + '%';
const REAL = 'FIFA (reale Camps)', PLAN = 'Tausch, ganzes Turnier';

/* dieselbe Kegelprojektion wie im Film (Einheit 1000 km) */
const proj = (() => { const r = d => d*Math.PI/180, R = 6.371, a = r(25), b = r(48), n = (Math.sin(a) + Math.sin(b))/2, C = Math.cos(a)**2 + 2*n*Math.sin(a), r0 = R*Math.sqrt(C - 2*n*Math.sin(r(39)))/n;
  return (lon, lat) => { const q = R*Math.sqrt(C - 2*n*Math.sin(r(lat)))/n, t = n*r(lon + 96); return [q*Math.sin(t), -(r0 - q*Math.cos(t))]; }; })();

/* ---------- Eroeffnung ---------- */
(() => {
  const hero = $('#hero'), v = $('#film'), k = $('#knopf'), format = matchMedia('(max-aspect-ratio: 1/1)');
  let dran = false, lief = false, aus = false, geduld = false, stockt = 0, sicht = true, selbst = false;
  const fertig = () => hero.classList.add('fertig');
  if (!html.classList.contains('anim')) { fertig(); k.hidden = true; return; }
  const name = () => `film/wm-${format.matches ? 'hoch' : 'breit'}`, passt = () => v.src.endsWith(name() + '.mp4');
  const lade = () => { if (!passt()) { v.poster = name() + '-start.jpg'; v.src = name() + '.mp4'; } };
  const text = () => { k.textContent = aus ? 'Play' : v.ended ? 'Replay' : v.paused && lief ? 'Resume' : 'Pause'; };
  const standbild = () => { aus = true; v.pause(); hero.classList.remove('film'); hero.classList.add('still'); fertig(); text(); };   /* kein Film moeglich oder zu langsam: Schlussbild und Titel */
  const start = () => { if (dran) return; dran = true; v.play().catch(standbild); setTimeout(() => { if (!lief) standbild(); }, 4000); };
  v.addEventListener('canplaythrough', start);
  v.addEventListener('suspend', () => { if (v.readyState < 4) start(); });   /* iPhones laden erst nach play() weiter */
  setTimeout(() => { if (!dran) { dran = true; standbild(); } }, 4500);
  v.addEventListener('playing', () => { if (aus) { v.pause(); return; } lief = true; hero.classList.add('film'); if (!sicht) { v.pause(); selbst = true; } text(); });
  v.addEventListener('waiting', () => { if (lief && !geduld && v.currentTime < 8.5 && ++stockt >= 2) standbild(); });
  v.addEventListener('timeupdate', () => { if (v.currentTime > 8.5) fertig(); });
  v.addEventListener('pause', text);
  v.addEventListener('ended', () => { fertig(); if (!passt()) hero.classList.add('still'); text(); });
  v.addEventListener('error', () => { standbild(); k.hidden = true; });
  format.addEventListener('change', () => { dran = true; standbild(); });   /* Geraet gedreht: das Bild im richtigen Format zeigen */
  k.onclick = () => {
    if (!dran) return start();
    if (!v.ended && !aus) return v.paused ? v.play() : v.pause();
    aus = false; geduld = true; lade(); hero.classList.remove('fertig', 'still'); v.currentTime = 0; v.play().catch(standbild);
  };
  new IntersectionObserver(([e]) => { sicht = e.isIntersecting; if (!lief || v.ended || aus) return; if (!sicht && !v.paused) { v.pause(); selbst = true; } else if (sicht && selbst) { v.play(); selbst = false; } }, {threshold: .15}).observe(hero);
  lade();
})();

/* ---------- Farbblock-Baender ---------- */
document.querySelectorAll('.top[data-c]').forEach(t => {
  const [a, b, c] = t.dataset.c.split(','), f = s => { const [o, u, w] = s.split(',').map(Number); return `M${o} 0C${o + w} 15 ${u + w} 29 ${u} 44L100 44V0Z`; };
  t.insertAdjacentHTML('afterbegin', `<svg viewBox="0 0 100 44" preserveAspectRatio="none" aria-hidden="true"><path fill="${a}" d="M0 0H100V44H0Z"/><path fill="${b}" d="${f(t.dataset.b1)}"/><path fill="${c}" d="${f(t.dataset.b2)}"/></svg>`);
});
if (html.classList.contains('anim')) { const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), {threshold: .08}); document.querySelectorAll('.rv').forEach(e => io.observe(e)); }

Promise.all(['data.json', 'karte.json'].map(f => fetch(f).then(r => { if (!r.ok) throw new Error(f); return r.json(); }))).then(([D, K]) => {
  const plan = D.plans[PLAN], echt = D.plans[REAL], T = D.teams;
  $('#h-km').textContent = km(Math.round(echt.actual_total_km) - Math.round(plan.actual_total_km));
  $('#h-echt').textContent = km(echt.actual_total_km); $('#h-plan').textContent = km(plan.actual_total_km); $('#h-pct').textContent = pct(plan.actual_total_pct);

  /* Reisen je Team */
  for (const t of Object.values(T)) { t.km = [0, 0]; t.spiele = []; }
  for (const g of D.games) g.teams.forEach((t, i) => { const k = [g.km[0][i], g.km[1][i]]; T[t].km[0] += k[0]; T[t].km[1] += k[1]; T[t].spiele.push({g, k, gegner: g.teams[1 - i]}); });
  for (const t of Object.values(T)) t.km = t.km.map(Math.round);   /* angezeigte Werte muessen aufgehen */
  const spart = id => T[id].km[0] - T[id].km[1], alle = Object.keys(T), rang = [...alle].sort((a, b) => spart(b) - spart(a));
  const ort = c => D.camps[c].name;

  /* Karte */
  const alleP = Object.values(K).flat(2), x0 = Math.min(...alleP.map(p => p[0])) - .1, x1 = Math.max(...alleP.map(p => p[0])) + .1, y0 = -Math.max(...alleP.map(p => p[1])) - .05, y1 = -Math.min(...alleP.map(p => p[1])) + .1, Z = 150;
  const S = $('#karte'), xy = p => { const q = proj(p.lon, p.lat); return [(q[0] - x0)*Z, (q[1] - y0)*Z]; };
  S.setAttribute('viewBox', `0 0 ${((x1 - x0)*Z).toFixed(0)} ${((y1 - y0)*Z).toFixed(0)}`);
  const pfad = r => 'M' + r.map(([x, y]) => `${((x - x0)*Z).toFixed(1)} ${((-y - y0)*Z).toFixed(1)}`).join('L') + 'Z';
  const LAND = Object.entries({ca: '#5a211f', us: '#1f3470', mx: '#164a31'}).map(([l, f]) => `<path fill="${f}" stroke="#0c0c10" stroke-width="1.5" d="${K[l].map(pfad).join('')}"/>`).join('');
  const bogen = (a, b, s) => { const dx = b[0] - a[0], dy = b[1] - a[1]; return `M${a.map(v => v.toFixed(1))}Q${((a[0] + b[0])/2 + dy*s).toFixed(1)} ${((a[1] + b[1])/2 - dx*s).toFixed(1)} ${b.map(v => v.toFixed(1))}`; };
  function schild(p, texte, belegt, muss) {             /* Beschriftung, die niemanden ueberdeckt; muss: notfalls die Stelle mit der kleinsten Ueberdeckung */
    const B = S.viewBox.baseVal; let best = null;
    for (const text of texte) for (const weit of [0, 16, 32, 50, 75, 105]) for (const [dx, dy, an] of [[11 + weit, 5, 0], [-11 - weit, 5, 1], [0, -13 - weit, .5], [0, 10 + 14*F + weit, .5], [11 + weit*.7, 8 + 13*F + weit*.7, 0], [-11 - weit*.7, 8 + 13*F + weit*.7, 1], [11 + weit*.7, -11 - weit*.7, 0], [-11 - weit*.7, -11 - weit*.7, 1]]) {
      const w = text.length*7.5*F + 6, l = p[0] + dx - w*an, r = {l, r: l + w, o: p[1] + dy - 13*F, u: p[1] + dy + 4};
      if (r.l < 2 || r.r > B.width - 2 || r.o < 2 || r.u > B.height - 2) continue;
      const zu = belegt.reduce((x, q) => x + Math.max(0, Math.min(r.r, q.r) - Math.max(r.l, q.l))*Math.max(0, Math.min(r.u, q.u) - Math.max(r.o, q.o)), 0);
      if (!best || zu < best.zu) best = {zu, r, text, weit, dx, dy, an}; if (!zu) break;
    }
    if (!best || (best.zu && !muss)) return '';
    const {r, text, weit, dx, dy, an} = best; belegt.push(r);
    return `${weit ? `<path d="M${p}L${p[0] + dx*.85} ${p[1] + dy*.85}" stroke="#fff" stroke-opacity=".6" stroke-width="1.5"/>` : ''}<text x="${(p[0] + dx).toFixed(1)}" y="${(p[1] + dy).toFixed(1)}" text-anchor="${['start', 'middle', 'end'][an*2]}">${text}</text>`;
  }
  let jetzt, F = 1;
  function waehle(id) {
    jetzt = id; const t = T[id], d = spart(id), camps = t.camp.map(c => D.camps[c]), P = camps.map(xy), gleich = t.camp[0] === t.camp[1];
    $('#team').value = id;
    $('#satz').innerHTML = gleich ? `<b>${t.name}</b> would stay in ${ort(t.camp[0])}: ${km(t.km[0])} over ${t.spiele.length} matches.`
      : `<b>${t.name}</b> would have stayed in ${ort(t.camp[1])} instead of ${ort(t.camp[0])}: ${km(t.km[1])} instead of ${km(t.km[0])}, ${d >= 0 ? `<b>${km(d)} less</b>` : `${km(-d)} more, a cost the plan accepts for the total`}.`;
    const orte = [...new Set(t.spiele.map(s => s.g.venue))], belegt = [...orte.map(v => xy(D.venues[v])), ...P].map(p => ({l: p[0] - 7, r: p[0] + 7, o: p[1] - 7, u: p[1] + 7}));
    F = 12.5*S.viewBox.baseVal.width/((S.clientWidth || 580)*13); S.style.setProperty('--f', F);
    $('#l-echt').hidden = gleich; $('#l-plan').textContent = gleich ? 'base camp (unchanged)' : 'better base camp';
    let s = LAND; const linie = (i, stil) => orte.map((v, j) => `<path class="weg" d="${bogen(P[i], xy(D.venues[v]), i ? .16 : -.16)}" fill="none" stroke-linecap="round" ${stil}/>`).join('');
    if (!gleich) s += linie(0, 'stroke="#FF5A2C" stroke-width="3" stroke-dasharray="7 7"');
    s += linie(1, 'stroke="#00B2A9" stroke-width="4"');
    for (const v of orte) { const p = xy(D.venues[v]); s += `<circle cx="${p[0]}" cy="${p[1]}" r="6" fill="#fff"/>`; }
    P.forEach((p, i) => { if (i || !gleich) s += `<rect x="${p[0] - 7}" y="${p[1] - 7}" width="14" height="14" rx="3" fill="${i ? '#8FE8D9' : '#FF5A2C'}" stroke="#0c0c10" stroke-width="2"/>`; });
    const nah = v => P.some(q => Math.hypot(q[0] - xy(D.venues[v])[0], q[1] - xy(D.venues[v])[1]) < 14);
    for (const v of orte) if (nah(v)) { const p = xy(D.venues[v]); s += `<circle cx="${p[0]}" cy="${p[1]}" r="4" fill="#fff" stroke="#0c0c10" stroke-width="1.5"/>`; }
    P.forEach((p, i) => { if (i || !gleich) s += schild(p, [camps[i].name, camps[i].name.replace(/, .*/, '').split('/').pop()], belegt, true); });
    for (const v of orte) { const p = xy(D.venues[v]); const n = D.venues[v].name.replace(/ Bay Area| Area/, ''); if (!nah(v) || !camps.some(c => c.name.startsWith(n))) s += schild(p, [n, n.split('/')[0]], belegt); }
    S.innerHTML = s;
    if (html.classList.contains('anim')) S.querySelectorAll('.weg').forEach((w, i) => { if (!w.hasAttribute('stroke-dasharray')) { const l = w.getTotalLength(); w.animate([{strokeDasharray: l, strokeDashoffset: l}, {strokeDasharray: l, strokeDashoffset: 0}], {duration: 700, delay: i*30, easing: 'cubic-bezier(.16,1,.3,1)', fill: 'backwards'}); } else w.animate([{opacity: 0}, {opacity: 1}], {duration: 400}); });
    const runde = {GROUP: '', R32: 'Round of 32 ', R16: 'Round of 16 ', QF: 'Quarter-final ', SF: 'Semi-final ', '3RD': 'Third place ', FINAL: 'Final '};
    $('#spiele').innerHTML = (gleich ? '' : '<li class="kopfz"><span>Date</span><span>Match</span><span>real, better</span></li>') + t.spiele.map(({g, k, gegner}) => `<li><span>${new Date(g.date + 'T12:00').toLocaleDateString('en-US', {day: 'numeric', month: 'short'})}</span><span>${runde[g.round]}vs ${T[gegner].name} in ${D.venues[g.venue].name}</span><span>${gleich ? km(k[0]) : `<s><span class="sr">real camp </span>${nf.format(Math.round(k[0]))}</s> <b><span class="sr">better camp </span>${km(k[1])}</b>`}</span></li>`).join('');
    document.querySelectorAll('[data-t]').forEach(e => { const an = e.dataset.t === id; e.classList.toggle('an', an); const b = e.matches('button') ? e : e.querySelector('button'); b.setAttribute('aria-pressed', an); b.tabIndex = an ? 0 : -1; });
    const box = $('.tblbox'), z = $('#tabelle tr.an'); if (z.offsetTop < box.scrollTop + 60 || z.offsetTop + z.offsetHeight > box.scrollTop + box.clientHeight) box.scrollTop = z.offsetTop - 110;
    lies(id);
  }
  const lies = id => { const d = spart(id); $('#balkentext').innerHTML = `${T[id].name}: <b class="${d < -.5 ? 'mehr' : ''}">${Math.abs(d) < .5 ? 'unchanged' : km(Math.abs(d)) + (d > 0 ? ' less' : ' more')}</b> <a href="#t-team">See ${T[id].name} on the map</a>`; };

  $('#team').innerHTML = [...alle].sort((a, b) => T[a].name.localeCompare(T[b].name, 'en')).map(t => `<option value="${t}">${T[t].name}</option>`).join('');
  $('#team').onchange = e => waehle(e.target.value);
  const delta = d => Math.abs(d) < .5 ? '0' : (d > 0 ? '−' : '+') + nf.format(Math.round(Math.abs(d)));
  $('#tabelle tbody').innerHTML = [...alle].sort((a, b) => T[a].group.localeCompare(T[b].group) || T[a].name.localeCompare(T[b].name, 'en')).map(t => `<tr data-t="${t}"><td><span class="grp">${T[t].group}</span></td><td><button type="button">${T[t].name}</button></td><td>${ort(T[t].camp[0])}</td><td>${T[t].camp[0] === T[t].camp[1] ? 'stays' : ort(T[t].camp[1])}</td><td class="r">${delta(spart(t))}</td></tr>`).join('');
  $('#tabelle tbody').onclick = e => { const r = e.target.closest('[data-t]'); if (r) waehle(r.dataset.t); };

  /* Balken */
  const mx = spart(rang[0]), mn = Math.min(0, spart(rang.at(-1))), H = 100/(mx - mn), nu = mx*H;
  $('#balken').innerHTML = rang.map((t, i) => { const d = spart(t), h = Math.max(Math.abs(d)*H, .4); return `<button type="button" data-t="${t}" aria-label="${T[t].name}, ${delta(d)} km"><i class="${d < -.5 ? 'minus' : ''}" style="${d < -.5 ? `top:${nu}%` : `bottom:${100 - nu}%`};height:${h}%"></i><small style="top:calc(${nu}% ${d < -.5 ? '- 14px' : '+ 5px'})">${t}</small></button>`; }).join('');
  $('#balken').onclick = e => { const b = e.target.closest('[data-t]'); if (b) waehle(b.dataset.t); };
  $('#balken').onpointerover = $('#balken').onfocusin = e => { const b = e.target.closest('[data-t]'); if (b) lies(b.dataset.t); };
  $('#balken').onpointerleave = $('#balken').onfocusout = () => lies(jetzt);
  const w = rang.filter(t => spart(t) > .5).length, m = rang.filter(t => spart(t) < -.5).length;
  $('#balkenlegende').textContent = `${w} teams travel less, ${m} travel more, ${48 - w - m} the same. Select a bar to pick that team.`;

  /* Plaene */
  const NAMEN = [[REAL, 'Real base camps'], ['Staedte cap=3, bisher', 'First version, host cities only'], ['Tausch, nur Gruppenphase', 'Swap, planned for the group stage only'], [PLAN, 'Swap, planned for the whole tournament']];
  $('#plaene tbody').innerHTML = NAMEN.map(([k, n]) => { const p = D.plans[k], z = k === REAL; return `<tr class="${k === PLAN ? 'an' : ''}"><td>${n}</td><td class="r">${z ? nf.format(Math.round(p.group_km)) + '<span class="einheit"> km</span>' : pct(p.group_pct)}</td><td class="r">${z ? nf.format(Math.round(p.actual_total_km)) + '<span class="einheit"> km</span>' : pct(p.actual_total_pct)}</td><td class="r">${p.groups_with_rivals_sharing}</td></tr>`; }).join('');

  /* Verteilung */
  const E = D.histogram_edges, h = plan.histogram, max = Math.max(...h), a = E.findIndex((_, i) => h[i] > 10), z = h.length - [...h].reverse().findIndex(v => v > 10), n = z - a, B = 520, Y = 210, bw = B/n, X = v => (v - E[a])/(E[1] - E[0])*bw, hier = X(plan.actual_total_pct);
  $('#sichertext').innerHTML = `Across ${nf.format(D.simulations)} simulated tournaments the plan always saves distance, and 90% of them land between ${pct(-plan.pct_range_90[1])} and ${pct(-plan.pct_range_90[0])}. The real tournament fell close to the middle.`;
  const V = $('#verteilung'); V.setAttribute('viewBox', `-14 -34 ${B + 28} ${Y + 66}`); V.setAttribute('aria-label', `Distribution of savings, real tournament at ${pct(plan.actual_total_pct)}`);
  let s = ''; for (let i = a; i < z; i++) { const y = h[i]/max*Y, drin = plan.actual_total_pct >= E[i] && plan.actual_total_pct < E[i + 1]; s += `<rect x="${(i - a)*bw + 1}" y="${Y - y}" width="${bw - 2}" height="${y}" rx="2" fill="${drin ? '#8FE8D9' : '#6d5fd0'}"/>`; }
  for (let v = Math.ceil(E[a]/3)*3; v <= E[z]; v += 3) s += `<text x="${X(v)}" y="${Y + 20}" text-anchor="middle">${String(v).replace('-', '−')}%</text>`;
  s += `<text class="hier" x="${hier + 14}" y="-16">${innerWidth <= 640 ? 'Real' : 'Real tournament'}: ${pct(plan.actual_total_pct)}</text><path d="M${hier} -28V${Y}" stroke="#fff" stroke-width="2"/>`; V.innerHTML = s;

  /* je Liste ein Tab-Halt, Pfeiltasten wandern */
  for (const [feld, vor, rueck] of [['#tabelle', 'ArrowDown', 'ArrowUp'], ['#balken', 'ArrowRight', 'ArrowLeft']]) $(feld).addEventListener('keydown', e => {
    const alle = [...$(feld).querySelectorAll('button')], i = alle.indexOf(document.activeElement); if (i < 0 || ![vor, rueck, 'Home', 'End'].includes(e.key)) return;
    e.preventDefault(); alle[e.key === 'Home' ? 0 : e.key === 'End' ? alle.length - 1 : Math.max(0, Math.min(alle.length - 1, i + (e.key === vor ? 1 : -1)))].focus(); alle.forEach(b => b.tabIndex = b === document.activeElement ? 0 : -1);
  });
  let b0 = innerWidth; addEventListener('resize', () => { if (innerWidth !== b0) { b0 = innerWidth; waehle(jetzt); } });
  waehle(rang[0]);
  window.pruefung = {T, spart, D};
}).catch(e => { console.error(e); $('#daten').insertAdjacentHTML('afterbegin', '<p>The data could not be loaded. Open this page through a web server and reload.</p>'); });
