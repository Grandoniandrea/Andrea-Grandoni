// Diario salute: persone, sintomi, medicine, visite, referti, misure, terapie.
// Tutto resta sul telefono: testi in localStorage, foto e PDF in IndexedDB.
"use strict";
(() => {
const KEY = 'corpo-farmaci-diario-v1';
const TIPI = {
  sintomo: { nome: 'Sintomo', plur: 'Sintomi', colore: '#c2410c', icona: '<path d="M12 21s-7-4.5-7-11a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 6.5-7 11-7 11z"/>' },
  medicina: { nome: 'Medicina', plur: 'Medicine', colore: '#0e5e5a', icona: '<rect x="3" y="9" width="18" height="7" rx="3.5" transform="rotate(-35 12 12.5)"/><path d="M9.5 8.5l5 7"/>' },
  visita: { nome: 'Visita', plur: 'Visite', colore: '#1d4ed8', icona: '<path d="M6 3v6a4 4 0 0 0 8 0V3M10 13v3a5 5 0 0 0 10 0v-2"/><circle cx="20" cy="12" r="2"/>' },
  referto: { nome: 'Referto', plur: 'Referti', colore: '#7c3aed', icona: '<path d="M6 2h9l5 5v15H6z"/><path d="M14 2v6h6M9 13h8M9 17h6"/>' },
  misura: { nome: 'Misura', plur: 'Misure', colore: '#b45309', icona: '<path d="M3 12h4l3-8 4 16 3-8h4"/>' },
};
const MISURE = {
  pressione: { nome: 'Pressione', unita: 'mmHg', doppia: true },
  febbre: { nome: 'Temperatura', unita: '°C' },
  peso: { nome: 'Peso', unita: 'kg' },
  glicemia: { nome: 'Glicemia', unita: 'mg/dL' },
  battito: { nome: 'Battito', unita: 'bpm' },
  saturazione: { nome: 'Saturazione', unita: '%' },
};
const COLORI = ['#0e5e5a', '#1d4ed8', '#c2410c', '#7c3aed', '#be185d', '#4d7c0f'];
const svg = (p) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${p}</svg>`;
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
const pad = (n) => String(n).padStart(2, '0');
const oggiISO = () => { const d = new Date(); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`; };
const oraISO = () => { const d = new Date(); return `${oggiISO()}T${pad(d.getHours())}:${pad(d.getMinutes())}`; };
const iniziali = (n) => n.trim().split(/\s+/).slice(0, 2).map((p) => p[0]).join('').toUpperCase() || '?';

// ───────── Dati
function carica() {
  try { const d = JSON.parse(localStorage.getItem(KEY)); if (d && d.persone) return d; } catch {}
  return { persone: [], voci: [], terapie: [], prese: {}, attiva: null };
}
let D = carica();
const salva = () => localStorage.setItem(KEY, JSON.stringify(D));
const persona = () => D.persone.find((p) => p.id === D.attiva) || D.persone[0];

// ───────── Allegati (IndexedDB)
let dbp;
function db() {
  return dbp ||= new Promise((ok, ko) => {
    const r = indexedDB.open('corpo-farmaci-allegati', 1);
    r.onupgradeneeded = () => r.result.createObjectStore('file');
    r.onsuccess = () => ok(r.result); r.onerror = () => ko(r.error);
  });
}
async function idb(modo, fn) {
  const d = await db();
  return new Promise((ok, ko) => {
    const t = d.transaction('file', modo); const req = fn(t.objectStore('file'));
    t.oncomplete = () => ok(req?.result); t.onerror = () => ko(t.error);
  });
}
const fileSalva = (id, v) => idb('readwrite', (s) => s.put(v, id));
const fileLeggi = (id) => idb('readonly', (s) => s.get(id));
const fileTogli = (id) => idb('readwrite', (s) => s.delete(id));

// Le foto vengono rimpicciolite (max 1600 px) per non riempire il telefono
async function preparaFile(f) {
  if (!f.type.startsWith('image/')) return { blob: f, nome: f.name, tipo: f.type || 'application/octet-stream' };
  try {
    const img = await createImageBitmap(f);
    const k = Math.min(1, 1600 / Math.max(img.width, img.height));
    const c = document.createElement('canvas');
    c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
    c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
    const blob = await new Promise((r) => c.toBlob(r, 'image/jpeg', 0.85));
    return { blob, nome: f.name.replace(/\.\w+$/, '') + '.jpg', tipo: 'image/jpeg' };
  } catch { return { blob: f, nome: f.name, tipo: f.type }; }
}

// ───────── Disegno della pagina
const root = $('#diario');
let filtro = 'tutto', cerca = '';

function disegna() {
  const p = persona();
  if (!p) { root.innerHTML = benvenuto(); return; }
  D.attiva = p.id;
  const voci = D.voci.filter((v) => v.pid === p.id);
  root.innerHTML = `
    ${barraPersone(p)}
    <button class="d-chiedi" data-az="chiedi"><span class="d-stella" aria-hidden="true">✦</span><span><b>Chiedi al diario</b><small>es. Quando ho fatto l'ultimo esame del sangue?</small></span></button>
    ${schedaOggi(p)}
    <div class="d-rapidi">${Object.entries(TIPI).map(([t, x]) => `
      <button class="d-rapido" data-nuovo="${t}" style="--c:${x.colore}">${svg(x.icona)}<span>${x.nome}</span></button>`).join('')}
    </div>
    ${schedaProfilo(p)}
    ${schedaMisure(voci)}
    <div class="card">
      <div class="d-testa"><h2>Diario di ${esc(p.nome)}</h2><span class="d-conta">${voci.length}</span></div>
      <input type="search" id="d-cerca" placeholder="Cerca nel diario…" value="${esc(cerca)}" aria-label="Cerca nel diario">
      <div class="d-filtri" role="group" aria-label="Filtra per tipo">
        ${[['tutto', 'Tutto', voci.length], ...Object.entries(TIPI).map(([t, x]) => [t, x.plur, voci.filter((v) => v.tipo === t).length])]
          .map(([t, n, c]) => `<button class="chip" data-filtro="${t}" aria-pressed="${filtro === t}">${n} <small>${c}</small></button>`).join('')}
      </div>
      <div id="d-lista">${lista(voci)}</div>
    </div>
    <div class="card">
      <h2>Per il medico e per sicurezza</h2>
      <div class="azioni">
        <button class="btn pieno" data-az="riepilogo">Riepilogo per il medico</button>
        <button class="btn" data-az="esporta">Salva copia (backup)</button>
        <button class="btn" data-az="importa">Ripristina copia</button>
      </div>
      <p style="font-size:14px;color:var(--tenue)">Il diario resta solo su questo telefono. Ogni tanto salva una copia: se cancelli i dati di Safari o cambi telefono, la ripristini da qui. La copia contiene anche foto e PDF.</p>
    </div>`;
}

function benvenuto() {
  return `<div class="card d-benvenuto">
    <div class="d-cuore">${svg(TIPI.sintomo.icona)}</div>
    <h2>Il diario della salute di famiglia</h2>
    <p>Segna sintomi, medicine prese, visite, referti e misure (pressione, febbre, peso…) per ogni persona di casa. Quando vai dal medico hai tutto pronto in un riepilogo.</p>
    <p style="font-size:14px;color:var(--tenue)">Niente account e niente internet: i dati restano solo su questo telefono.</p>
    <div class="azioni"><button class="btn pieno" data-az="persona">Inizia: aggiungi una persona</button></div>
  </div>`;
}

function barraPersone(p) {
  return `<div class="d-persone" role="group" aria-label="Persona">
    ${D.persone.map((x) => `<button class="d-persona" data-persona="${x.id}" aria-pressed="${x.id === p.id}">
      <span class="d-avatar" style="background:${x.colore}">${esc(iniziali(x.nome))}</span>${esc(x.nome.split(' ')[0])}</button>`).join('')}
    <button class="d-persona" data-az="persona" aria-label="Aggiungi persona"><span class="d-avatar d-piu">+</span>Aggiungi</button>
  </div>`;
}

// Terapie di oggi con le spunte
function terapieOggi(pid) {
  const oggi = oggiISO();
  return D.terapie.filter((t) => t.pid === pid && (!t.dal || t.dal <= oggi) && (!t.al || t.al >= oggi));
}
function schedaOggi(p) {
  const ter = terapieOggi(p.id), oggi = oggiISO();
  const dosi = ter.flatMap((t) => (t.orari.length ? t.orari : ['']).map((o) => ({ t, o, k: `${t.id}|${oggi}|${o}` })))
    .sort((a, b) => a.o.localeCompare(b.o));
  const fatte = dosi.filter((d) => D.prese[d.k]).length;
  const data = new Date().toLocaleDateString('it-IT', { weekday: 'long', day: 'numeric', month: 'long' });
  return `<div class="card d-oggi">
    <div class="d-testa"><div><small class="d-data">${data}</small><h2>Medicine di oggi</h2></div>
      ${dosi.length ? `<span class="d-anello" style="--p:${fatte / dosi.length}"><b>${fatte}/${dosi.length}</b></span>` : ''}</div>
    ${dosi.length ? dosi.map((d) => `<button class="d-dose" data-presa="${esc(d.k)}" aria-pressed="${!!D.prese[d.k]}">
        <span class="d-spunta" aria-hidden="true"></span>
        <span class="d-dose-info"><b>${esc(d.t.nome)}</b><small>${esc([d.o, d.t.dose].filter(Boolean).join(' · ') || 'Una volta al giorno')}</small></span></button>`).join('')
      : '<p class="vuoto" style="padding:4px 0">Nessuna cura in corso.</p>'}
    <div class="azioni" style="margin-bottom:0">
      <button class="btn piccolo" data-az="terapia">+ Cura da seguire</button>
      ${D.terapie.some((t) => t.pid === p.id) ? '<button class="btn piccolo" data-az="terapie">Gestisci cure</button>' : ''}
    </div>
  </div>`;
}

function schedaProfilo(p) {
  const anni = p.nascita ? Math.floor((Date.now() - new Date(p.nascita)) / 31557600000) : null;
  const righe = [
    ['Allergie', p.allergie, true], ['Malattie e condizioni', p.condizioni], ['Gruppo sanguigno', p.sangue], ['Medico di famiglia', p.medico], ['Note', p.note],
  ].filter((r) => r[1]);
  return `<div class="card">
    <div class="d-testa"><h2>${esc(p.nome)}${anni !== null ? ` <small class="d-anni">${anni} anni</small>` : ''}</h2>
      <button class="btn piccolo" data-az="modifica-persona">Modifica</button></div>
    ${righe.length ? righe.map(([n, v, allerta]) => `<div class="d-campo${allerta ? ' d-allerta' : ''}"><small>${n}</small><span>${esc(v)}</span></div>`).join('')
      : '<p style="color:var(--tenue);margin:0">Aggiungi allergie, malattie e medico di famiglia con “Modifica”: finiscono nel riepilogo per il medico.</p>'}
  </div>`;
}

function valoreMisura(v) {
  const m = MISURE[v.misura]; if (!m) return '';
  return (m.doppia ? `${v.valore}/${v.valore2}` : String(v.valore).replace('.', ',')) + ' ' + m.unita;
}
function schedaMisure(voci) {
  const ultime = Object.keys(MISURE).map((k) => {
    const serie = voci.filter((v) => v.tipo === 'misura' && v.misura === k).sort((a, b) => a.data.localeCompare(b.data));
    return serie.length ? { k, serie } : null;
  }).filter(Boolean);
  if (!ultime.length) return '';
  return `<div class="card"><h2>Ultime misure</h2><div class="d-misure">
    ${ultime.map(({ k, serie }) => { const u = serie.at(-1); return `<div class="d-misura">
      <small>${MISURE[k].nome}</small><b>${esc(valoreMisura(u))}</b>${grafico(serie.slice(-12).map((v) => +v.valore))}
      <small>${new Date(u.data).toLocaleDateString('it-IT', { day: 'numeric', month: 'short' })}</small></div>`; }).join('')}
  </div></div>`;
}
function grafico(val) {
  if (val.length < 2) return '<span class="d-spark"></span>';
  const min = Math.min(...val), max = Math.max(...val), r = max - min || 1;
  const pt = val.map((v, i) => `${(i / (val.length - 1)) * 100},${28 - ((v - min) / r) * 24}`).join(' ');
  return `<svg class="d-spark" viewBox="0 0 100 32" preserveAspectRatio="none" aria-hidden="true"><polyline points="${pt}" fill="none" stroke="currentColor" stroke-width="2" vector-effect="non-scaling-stroke"/></svg>`;
}

function riassunto(v) {
  if (v.tipo === 'sintomo') return [v.zona, v.intensita ? `intensità ${v.intensita}/10` : ''].filter(Boolean).join(' · ');
  if (v.tipo === 'medicina') return v.dose || '';
  if (v.tipo === 'visita') return [v.medico, v.esito].filter(Boolean).join(' · ');
  if (v.tipo === 'misura') return valoreMisura(v);
  return v.medico || '';
}
function titoloVoce(v) { return v.tipo === 'misura' ? MISURE[v.misura]?.nome || 'Misura' : v.titolo; }

function lista(voci) {
  const q = cerca.toLowerCase();
  const l = voci.filter((v) => (filtro === 'tutto' || v.tipo === filtro)
    && (!q || [titoloVoce(v), v.note, v.valori, riassunto(v)].join(' ').toLowerCase().includes(q)))
    .sort((a, b) => b.data.localeCompare(a.data));
  if (!l.length) return `<div class="vuoto">${voci.length ? 'Niente da mostrare con questo filtro.' : 'Il diario è vuoto: usa i pulsanti colorati qui sopra.'}</div>`;
  let giorno = '', html = '';
  const oggi = oggiISO(), ieri = new Date(Date.now() - 864e5).toISOString().slice(0, 10);
  for (const v of l) {
    const g = v.data.slice(0, 10);
    if (g !== giorno) {
      giorno = g;
      const nome = g === oggi ? 'Oggi' : g === ieri ? 'Ieri' : new Date(g + 'T12:00').toLocaleDateString('it-IT', { weekday: 'long', day: 'numeric', month: 'long', year: g.slice(0, 4) === oggi.slice(0, 4) ? undefined : 'numeric' });
      html += `<h3 class="d-giorno">${nome}</h3>`;
    }
    const t = TIPI[v.tipo], sub = riassunto(v);
    html += `<button class="d-voce" data-apri="${v.id}" style="--c:${t.colore}">
      <span class="d-ico">${svg(t.icona)}</span>
      <span class="d-voce-info"><b>${esc(titoloVoce(v))}</b>${sub ? `<small>${esc(sub)}</small>` : ''}</span>
      <span class="d-ora">${v.data.slice(11, 16)}${v.allegati?.length ? `<br><small>📎 ${v.allegati.length}</small>` : ''}</span></button>`;
  }
  return html;
}

// ───────── Finestre (dialog)
const dlg = $('#d-dlg'), dlgTit = $('#d-dlg-titolo'), dlgCorpo = $('#d-dlg-corpo');
let alSalva = null;
function apriDlg(titolo, html, onSalva, extra = '') {
  dlgTit.textContent = titolo;
  dlgCorpo.innerHTML = html + `<div class="azioni d-piede">${onSalva ? '<button class="btn pieno" value="salva">Salva</button>' : ''}${extra}</div>`;
  alSalva = onSalva;
  dlg.showModal();
  dlgCorpo.scrollTop = 0;
}
dlg.addEventListener('close', () => { dlg.returnValue = ''; });
$('#d-dlg-form').addEventListener('submit', async (e) => {
  const v = e.submitter?.value;
  if (v === 'salva' && alSalva) { e.preventDefault(); if (await alSalva(new FormData(e.target)) !== false) dlg.close(); }
});
// Tocco fuori dalla finestra = chiudi (dove il browser non lo fa da solo)
if (!('closedBy' in HTMLDialogElement.prototype)) {
  dlg.addEventListener('click', (e) => {
    if (e.target !== dlg) return;
    const r = dlg.getBoundingClientRect();
    if (e.clientY < r.top || e.clientY > r.bottom || e.clientX < r.left || e.clientX > r.right) dlg.close();
  });
}

const campo = (nome, etichetta, html) => `<label for="d-${nome}">${etichetta}</label>${html}`;
const testo = (nome, etichetta, val = '', extra = '') => campo(nome, etichetta, `<input type="text" id="d-${nome}" name="${nome}" value="${esc(val ?? '')}" ${extra}>`);
const area = (nome, etichetta, val = '', ph = '') => campo(nome, etichetta, `<textarea id="d-${nome}" name="${nome}" placeholder="${esc(ph)}">${esc(val ?? '')}</textarea>`);

function formPersona(p) {
  apriDlg(p ? 'Modifica persona' : 'Nuova persona', `
    ${testo('nome', 'Nome', p?.nome, 'required autocomplete="off" placeholder="es. Andrea, Mamma, Giulia"' + (p ? '' : ' autofocus'))}
    <div class="riga"><div>${campo('nascita', 'Data di nascita', `<input type="date" id="d-nascita" name="nascita" value="${esc(p?.nascita || '')}">`)}</div>
      <div>${campo('sangue', 'Gruppo sanguigno', `<select id="d-sangue" name="sangue">${['', '0+', '0−', 'A+', 'A−', 'B+', 'B−', 'AB+', 'AB−'].map((g) => `<option${p?.sangue === g ? ' selected' : ''}>${g}</option>`).join('')}</select>`)}</div></div>
    ${area('allergie', 'Allergie', p?.allergie, 'es. penicillina, nichel, arachidi')}
    ${area('condizioni', 'Malattie e condizioni', p?.condizioni, 'es. pressione alta, asma')}
    ${testo('medico', 'Medico di famiglia', p?.medico, 'placeholder="Nome e telefono"')}
    ${area('note', 'Altre note', p?.note)}
  `, (f) => {
    const dati = Object.fromEntries(['nome', 'nascita', 'sangue', 'allergie', 'condizioni', 'medico', 'note'].map((k) => [k, (f.get(k) || '').trim()]));
    if (!dati.nome) return false;
    if (p) Object.assign(p, dati);
    else { const n = { id: uid(), colore: COLORI[D.persone.length % COLORI.length], ...dati }; D.persone.push(n); D.attiva = n.id; }
    salva(); disegna();
  }, p ? '<button class="btn" type="button" data-az="togli-persona" style="color:var(--rosso)">Elimina persona</button>' : '');
}

function nomiArmadietto() {
  try { return JSON.parse(localStorage.getItem('corpo-farmaci-armadietto-v1') || '[]').map((x) => x.nome); } catch { return []; }
}
function listaNomi() {
  const n = new Set([...nomiArmadietto(), ...D.terapie.map((t) => t.nome), ...D.voci.filter((v) => v.tipo === 'medicina').map((v) => v.titolo)]);
  return `<datalist id="d-nomi">${[...n].map((x) => `<option value="${esc(x)}">`).join('')}</datalist>`;
}

let allegatiTemp = [];
function formVoce(tipo, v, pref = {}) {
  const x = v || { tipo, data: oraISO(), ...pref };
  allegatiTemp = [...(x.allegati || [])];
  let campi = '';
  if (tipo === 'sintomo') campi = `
    ${testo('titolo', 'Che cosa senti', x.titolo, 'required list="d-sintomi" placeholder="es. mal di testa, tosse, nausea"' + (v ? '' : ' autofocus'))}
    <datalist id="d-sintomi">${['Mal di testa', 'Febbre', 'Tosse', 'Mal di gola', 'Raffreddore', 'Nausea', 'Mal di pancia', 'Mal di schiena', 'Dolore al petto', 'Vertigini', 'Stanchezza', 'Insonnia', 'Prurito', 'Dolore articolare'].map((s) => `<option value="${s}">`).join('')}</datalist>
    ${testo('zona', 'Dove (facoltativo)', x.zona, 'placeholder="es. tempia destra, ginocchio"')}
    <label for="d-int">Quanto forte: <output id="d-int-val">${x.intensita || 5}</output>/10</label>
    <input type="range" id="d-int" name="intensita" min="1" max="10" value="${x.intensita || 5}" class="d-range">
    <div class="d-scala"><span>leggero</span><span>forte</span></div>`;
  if (tipo === 'medicina') campi = `
    ${testo('titolo', 'Medicina', x.titolo, 'required list="d-nomi" autocomplete="off" placeholder="es. Tachipirina 1000"' + (v ? '' : ' autofocus'))}${listaNomi()}
    ${testo('dose', 'Quanto', x.dose, 'placeholder="es. 1 compressa, 20 gocce"')}`;
  if (tipo === 'visita') campi = `
    ${testo('titolo', 'Tipo di visita', x.titolo, 'required placeholder="es. Cardiologo, Medico di famiglia"' + (v ? '' : ' autofocus'))}
    ${testo('medico', 'Medico / dove', x.medico, 'placeholder="es. Dott. Rossi, ospedale…"')}
    ${testo('esito', 'Cosa ha detto in breve', x.esito, 'placeholder="es. tutto ok, rivedere fra 6 mesi"')}`;
  if (tipo === 'referto') campi = `
    ${testo('titolo', 'Che documento è', x.titolo, 'required placeholder="es. Esami del sangue, Radiografia"' + (v ? '' : ' autofocus'))}
    ${testo('medico', 'Medico / laboratorio (facoltativo)', x.medico)}
    ${area('valori', 'Valori importanti (facoltativo, uno per riga)', x.valori, 'es.\nGlobuli rossi 4,85 milioni/µL\nColesterolo 190 mg/dL')}
    <p style="font-size:13px;color:var(--tenue);margin:4px 0 0">Scritti qui, “Chiedi al diario” sa rispondere a domande come “quanto era il colesterolo?”.</p>`;
  if (tipo === 'misura') {
    const m = x.misura || 'pressione';
    campi = `
    ${campo('misura', 'Che cosa misuri', `<select id="d-misura" name="misura">${Object.entries(MISURE).map(([k, y]) => `<option value="${k}"${k === m ? ' selected' : ''}>${y.nome} (${y.unita})</option>`).join('')}</select>`)}
    <div class="riga">
      <div>${campo('valore', `<span id="d-val-nome">${m === 'pressione' ? 'Massima' : 'Valore'}</span>`, `<input type="number" step="any" inputmode="decimal" id="d-valore" name="valore" required value="${esc(x.valore ?? '')}">`)}</div>
      <div id="d-val2" class="${m === 'pressione' ? '' : 'nascosto'}">${campo('valore2', 'Minima', `<input type="number" step="any" inputmode="decimal" id="d-valore2" name="valore2" value="${esc(x.valore2 ?? '')}">`)}</div>
    </div>`;
  }
  apriDlg((v ? '' : 'Nuovo: ') + TIPI[tipo].nome.toLowerCase().replace(/^./, (c) => c.toUpperCase()), `
    ${campi}
    ${campo('data', 'Quando', `<input type="datetime-local" id="d-data" name="data" required value="${esc(x.data)}">`)}
    ${area('note', 'Note', x.note, tipo === 'referto' ? 'es. valori fuori norma, cosa ha detto il medico' : '')}
    <label>Foto o PDF ${tipo === 'referto' || tipo === 'visita' ? '' : '(facoltativo)'}</label>
    <div class="d-allegati" id="d-allegati"></div>
    <div class="azioni" style="margin-top:6px">
      <label class="btn piccolo">📷 Fotografa<input type="file" accept="image/*" capture="environment" data-file hidden></label>
      <label class="btn piccolo">📎 Scegli file<input type="file" accept="image/*,application/pdf" multiple data-file hidden></label>
    </div>
  `, async (f) => {
    const n = v || { id: uid(), pid: persona().id, tipo };
    n.data = f.get('data') || oraISO();
    n.note = (f.get('note') || '').trim();
    for (const k of ['titolo', 'zona', 'dose', 'medico', 'esito', 'valori']) if (f.has(k)) n[k] = f.get(k).trim();
    if (tipo === 'sintomo') n.intensita = +f.get('intensita');
    if (tipo === 'misura') { n.misura = f.get('misura'); n.valore = f.get('valore'); n.valore2 = n.misura === 'pressione' ? f.get('valore2') : ''; }
    for (const id of (n.allegati || []).filter((a) => !allegatiTemp.includes(a))) await fileTogli(id).catch(() => {});
    n.allegati = allegatiTemp;
    if (!v) D.voci.push(n);
    salva(); disegna();
  }, v ? `<button class="btn" type="button" data-togli-voce="${v.id}" style="color:var(--rosso)">Elimina</button>` : '');
  disegnaAllegati();
}

async function disegnaAllegati() {
  const box = $('#d-allegati'); if (!box) return;
  box.innerHTML = '';
  for (const id of allegatiTemp) {
    const f = await fileLeggi(id).catch(() => null); if (!f) continue;
    const el = document.createElement('div'); el.className = 'd-allegato';
    if (f.tipo.startsWith('image/')) { const img = new Image(); img.src = URL.createObjectURL(f.blob); img.alt = f.nome; el.append(img); }
    else el.innerHTML = `<span class="d-pdf">PDF</span>`;
    el.insertAdjacentHTML('beforeend', `<button type="button" data-vedi="${id}" class="d-vedi" aria-label="Apri ${esc(f.nome)}"></button><button type="button" class="d-x" data-togli-file="${id}" aria-label="Togli ${esc(f.nome)}">×</button>`);
    box.append(el);
  }
}

async function vediFile(id) {
  const f = await fileLeggi(id); if (!f) return;
  const url = URL.createObjectURL(f.blob);
  if (f.tipo.startsWith('image/')) {
    const v = $('#d-vista'); $('#d-vista-img').src = url; v.dataset.id = id; v.showModal();
  } else window.open(url, '_blank');
}
$('#d-vista').addEventListener('click', async (e) => {
  const v = $('#d-vista');
  if (e.target.closest('[data-condividi]')) {
    const f = await fileLeggi(v.dataset.id);
    const file = new File([f.blob], f.nome, { type: f.tipo });
    if (navigator.canShare?.({ files: [file] })) navigator.share({ files: [file] }).catch(() => {});
    else { const a = document.createElement('a'); a.href = URL.createObjectURL(f.blob); a.download = f.nome; a.click(); }
  } else if (!e.target.closest('button')) v.close();
});

function formTerapia(t) {
  apriDlg(t ? 'Modifica cura' : 'Nuova cura da seguire', `
    ${testo('nome', 'Medicina', t?.nome, 'required list="d-nomi" autocomplete="off" placeholder="es. Cardioaspirina"' + (t ? '' : ' autofocus'))}${listaNomi()}
    ${testo('dose', 'Quanto', t?.dose, 'placeholder="es. 1 compressa"')}
    ${testo('orari', 'A che ora (separa con la virgola)', (t?.orari || ['08:00']).join(', '), 'placeholder="es. 8:00, 20:00" inputmode="numeric"')}
    <div class="riga"><div>${campo('dal', 'Dal', `<input type="date" id="d-dal" name="dal" value="${esc(t?.dal || oggiISO())}">`)}</div>
      <div>${campo('al', 'Al (vuoto = sempre)', `<input type="date" id="d-al" name="al" value="${esc(t?.al || '')}">`)}</div></div>
    <p style="font-size:14px;color:var(--tenue)">Ogni giorno la trovi in “Medicine di oggi” da spuntare. Quando la spunti viene segnata anche nel diario.</p>
  `, (f) => {
    const orari = (f.get('orari') || '').split(/[,;\s]+/).map((o) => { const m = o.match(/^(\d{1,2})(?:[:.](\d{2}))?$/); return m && +m[1] < 24 ? `${pad(+m[1])}:${m[2] || '00'}` : null; }).filter(Boolean).sort();
    const dati = { nome: f.get('nome').trim(), dose: f.get('dose').trim(), orari, dal: f.get('dal'), al: f.get('al') };
    if (!dati.nome) return false;
    if (t) Object.assign(t, dati); else D.terapie.push({ id: uid(), pid: persona().id, ...dati });
    salva(); disegna();
  }, t ? `<button class="btn" type="button" data-togli-terapia="${t.id}" style="color:var(--rosso)">Elimina cura</button>` : '');
}
function elencoTerapie() {
  const l = D.terapie.filter((t) => t.pid === persona().id);
  const oggi = oggiISO();
  apriDlg('Cure di ' + persona().nome, l.map((t) => `<button type="button" class="d-voce" data-mod-terapia="${t.id}" style="--c:${TIPI.medicina.colore}">
      <span class="d-ico">${svg(TIPI.medicina.icona)}</span>
      <span class="d-voce-info"><b>${esc(t.nome)}</b><small>${esc([t.dose, t.orari.join(', '), t.al ? (t.al < oggi ? 'finita il ' : 'fino al ') + new Date(t.al).toLocaleDateString('it-IT') : 'sempre'].filter(Boolean).join(' · '))}</small></span></button>`).join(''),
  null, '<button class="btn pieno" type="button" data-az="terapia">+ Nuova cura</button><button class="btn" value="chiudi" formnovalidate>Chiudi</button>');
}

// ───────── Riepilogo per il medico (si stampa o si salva in PDF)
function riepilogo(giorni = 90) {
  const p = persona(), da = new Date(Date.now() - giorni * 864e5).toISOString().slice(0, 10);
  const voci = D.voci.filter((v) => v.pid === p.id && v.data.slice(0, 10) >= da).sort((a, b) => b.data.localeCompare(a.data));
  const ter = terapieOggi(p.id);
  const sez = (tipo) => {
    const l = voci.filter((v) => v.tipo === tipo); if (!l.length) return '';
    return `<h3>${TIPI[tipo].plur}</h3><table><tbody>${l.map((v) => `<tr><td class="r-data">${new Date(v.data).toLocaleDateString('it-IT')}</td>
      <td><b>${esc(titoloVoce(v))}</b>${riassunto(v) ? ' — ' + esc(riassunto(v)) : ''}${v.valori ? `<br>${esc(v.valori).replace(/\n/g, '<br>')}` : ''}${v.note ? `<br><span class="r-nota">${esc(v.note)}</span>` : ''}${v.allegati?.length ? ` <span class="r-nota">(${v.allegati.length} allegat${v.allegati.length === 1 ? 'o' : 'i'})</span>` : ''}</td></tr>`).join('')}</tbody></table>`;
  };
  const html = `<div class="r-foglio">
    <h1>Riepilogo salute — ${esc(p.nome)}</h1>
    <p class="r-nota">Ultimi ${giorni} giorni · preparato il ${new Date().toLocaleDateString('it-IT')} con Corpo &amp; Farmaci</p>
    <table class="r-dati"><tbody>
      ${p.nascita ? `<tr><td>Data di nascita</td><td>${new Date(p.nascita).toLocaleDateString('it-IT')}</td></tr>` : ''}
      ${p.sangue ? `<tr><td>Gruppo sanguigno</td><td>${esc(p.sangue)}</td></tr>` : ''}
      <tr><td>Allergie</td><td><b>${esc(p.allergie || 'nessuna indicata')}</b></td></tr>
      ${p.condizioni ? `<tr><td>Malattie e condizioni</td><td>${esc(p.condizioni)}</td></tr>` : ''}
      ${p.medico ? `<tr><td>Medico di famiglia</td><td>${esc(p.medico)}</td></tr>` : ''}
    </tbody></table>
    ${ter.length ? `<h3>Cure in corso</h3><ul>${ter.map((t) => `<li><b>${esc(t.nome)}</b>${t.dose ? ' — ' + esc(t.dose) : ''}${t.orari.length ? ' alle ' + t.orari.join(', ') : ''}</li>`).join('')}</ul>` : ''}
    ${['sintomo', 'misura', 'medicina', 'visita', 'referto'].map(sez).join('')}
    ${voci.length ? '' : '<p>Nessuna voce nel diario in questo periodo.</p>'}
  </div>`;
  $('#stampa').innerHTML = html;
  apriDlg('Riepilogo per il medico', `
    <div class="d-filtri" role="group" aria-label="Periodo">${[30, 90, 365].map((g) => `<button type="button" class="chip" data-periodo="${g}" aria-pressed="${g === giorni}">${g === 365 ? '1 anno' : g + ' giorni'}</button>`).join('')}</div>
    <div class="d-anteprima">${html}</div>`, null,
  '<button class="btn pieno" type="button" data-az="stampa">Stampa o salva PDF</button><button class="btn" type="button" data-az="copia">Copia testo</button><button class="btn" value="chiudi" formnovalidate>Chiudi</button>');
}

// ───────── Backup
async function esporta() {
  const file = {};
  for (const v of D.voci) for (const id of v.allegati || []) {
    const f = await fileLeggi(id).catch(() => null); if (!f) continue;
    const b64 = await new Promise((r) => { const fr = new FileReader(); fr.onload = () => r(fr.result); fr.readAsDataURL(f.blob); });
    file[id] = { nome: f.nome, tipo: f.tipo, dati: b64 };
  }
  const blob = new Blob([JSON.stringify({ app: 'corpo-farmaci-diario', versione: 1, dati: D, file })], { type: 'application/json' });
  const nome = `diario-salute-${oggiISO()}.json`;
  const f = new File([blob], nome, { type: 'application/json' });
  if (navigator.canShare?.({ files: [f] })) { try { await navigator.share({ files: [f], title: 'Copia del diario salute' }); return; } catch (e) { if (e.name === 'AbortError') return; } }
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = nome; a.click();
}
function importa() {
  const inp = document.createElement('input'); inp.type = 'file'; inp.accept = '.json,application/json';
  inp.onchange = async () => {
    try {
      const j = JSON.parse(await inp.files[0].text());
      if (j.app !== 'corpo-farmaci-diario' || !j.dati?.persone) throw 0;
      if (!confirm(`Ripristinare la copia? Contiene ${j.dati.persone.length} persone e ${j.dati.voci.length} voci. Il diario attuale sarà sostituito.`)) return;
      for (const [id, f] of Object.entries(j.file || {})) await fileSalva(id, { nome: f.nome, tipo: f.tipo, blob: await (await fetch(f.dati)).blob() });
      D = j.dati; salva(); disegna();
      alert('Copia ripristinata.');
    } catch { alert('Questo file non è una copia del diario.'); }
  };
  inp.click();
}

// ───────── Tocchi
function gestisci(e) {
  const b = e.target.closest('button, [data-file]'); if (!b) return;
  const d = b.dataset;
  if (d.persona) { D.attiva = d.persona; filtro = 'tutto'; cerca = ''; salva(); disegna(); }
  else if (d.nuovo) formVoce(d.nuovo);
  else if (d.apri) { const v = D.voci.find((x) => x.id === d.apri); if (v) formVoce(v.tipo, v); }
  else if (d.filtro) { filtro = d.filtro; root.querySelectorAll('[data-filtro]').forEach((c) => c.setAttribute('aria-pressed', c.dataset.filtro === filtro)); $('#d-lista').innerHTML = lista(D.voci.filter((v) => v.pid === persona().id)); }
  else if (d.presa) {
    const preso = !D.prese[d.presa];
    const [tid, giorno, ora] = d.presa.split('|'); const t = D.terapie.find((x) => x.id === tid);
    if (preso) {
      D.prese[d.presa] = uid();
      D.voci.push({ id: D.prese[d.presa], pid: t.pid, tipo: 'medicina', titolo: t.nome, dose: t.dose, data: oraISO(), note: ora ? `Dose delle ${ora}` : '', daCura: true });
    } else {
      D.voci = D.voci.filter((v) => v.id !== D.prese[d.presa]); delete D.prese[d.presa];
    }
    salva(); disegna();
  }
  else if (d.periodo) riepilogo(+d.periodo);
  else if (d.vedi) vediFile(d.vedi);
  else if (d.togliFile) { allegatiTemp = allegatiTemp.filter((x) => x !== d.togliFile); disegnaAllegati(); }
  else if (d.togliVoce) {
    const v = D.voci.find((x) => x.id === d.togliVoce);
    if (confirm(`Eliminare “${titoloVoce(v)}” dal diario?`)) {
      (v.allegati || []).forEach((id) => fileTogli(id).catch(() => {}));
      D.voci = D.voci.filter((x) => x !== v);
      for (const k in D.prese) if (D.prese[k] === v.id) delete D.prese[k];
      salva(); dlg.close(); disegna();
    }
  }
  else if (d.modTerapia) formTerapia(D.terapie.find((t) => t.id === d.modTerapia));
  else if (d.togliTerapia) {
    const t = D.terapie.find((x) => x.id === d.togliTerapia);
    if (confirm(`Eliminare la cura “${t.nome}”? Le dosi già segnate restano nel diario.`)) { D.terapie = D.terapie.filter((x) => x !== t); salva(); dlg.close(); disegna(); }
  }
  else if (d.az === 'persona') formPersona();
  else if (d.az === 'modifica-persona') formPersona(persona());
  else if (d.az === 'togli-persona') {
    const p = persona();
    if (confirm(`Eliminare ${p.nome} e tutto il suo diario? Non si può annullare.`)) {
      D.voci.filter((v) => v.pid === p.id).forEach((v) => (v.allegati || []).forEach((id) => fileTogli(id).catch(() => {})));
      D.voci = D.voci.filter((v) => v.pid !== p.id); D.terapie = D.terapie.filter((t) => t.pid !== p.id);
      D.persone = D.persone.filter((x) => x !== p); D.attiva = D.persone[0]?.id || null;
      salva(); dlg.close(); disegna();
    }
  }
  else if (d.az === 'terapia') formTerapia();
  else if (d.az === 'terapie') elencoTerapie();
  else if (d.az === 'riepilogo') riepilogo();
  else if (d.az === 'chiedi') window.apriChiedi?.();
  else if (d.az === 'stampa') window.print();
  else if (d.az === 'copia') navigator.clipboard.writeText($('#stampa').innerText).then(() => { b.textContent = 'Copiato ✓'; }).catch(() => {});
  else if (d.az === 'esporta') esporta();
  else if (d.az === 'importa') importa();
}
root.addEventListener('click', gestisci);
dlg.addEventListener('click', gestisci);
root.addEventListener('input', (e) => {
  if (e.target.id === 'd-cerca') { cerca = e.target.value; $('#d-lista').innerHTML = lista(D.voci.filter((v) => v.pid === persona().id)); }
});
dlg.addEventListener('input', (e) => {
  if (e.target.id === 'd-int') $('#d-int-val').textContent = e.target.value;
  if (e.target.id === 'd-misura') {
    const pr = e.target.value === 'pressione';
    $('#d-val2').classList.toggle('nascosto', !pr); $('#d-val-nome').textContent = pr ? 'Massima' : 'Valore';
  }
});
dlg.addEventListener('change', async (e) => {
  if (!e.target.matches('[data-file]')) return;
  for (const f of e.target.files) {
    const id = 'all_' + uid();
    await fileSalva(id, await preparaFile(f));
    allegatiTemp.push(id);
  }
  e.target.value = '';
  disegnaAllegati();
});

// Dal corpo 3D: "Segna un sintomo qui"
window.diarioSintomo = (zona) => {
  vai('diario');
  if (!persona()) { formPersona(); return; }
  formVoce('sintomo', null, { zona });
};
window.disegnaDiario = disegna;
// Per l'assistente "Chiedi al diario" (assistente.js)
window.Diario = { dati: () => D, persona, TIPI, MISURE, titoloVoce, riassunto, valoreMisura, terapieOggi, oggiISO,
  apriVoce: (id) => { const v = D.voci.find((x) => x.id === id); if (v) formVoce(v.tipo, v); } };
if (location.hash === '#diario') disegna();
})();
