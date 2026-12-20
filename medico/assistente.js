// "Chiedi al diario": risponde a domande in italiano leggendo il diario.
// Non è un'intelligenza artificiale e non usa internet: riconosce le domande
// più comuni e cerca nei dati salvati sul telefono.
"use strict";
(() => {
const norm = (t) => String(t || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[’']/g, ' ');
const data = (iso) => new Date(iso.length > 10 ? iso : iso + 'T12:00').toLocaleDateString('it-IT', { day: 'numeric', month: 'short', year: 'numeric' });
const num = (x) => String(Math.round(x * 10) / 10).replace('.', ',');
const VUOTE = new Set(('il lo la i gli le un uno una di a da in con su per tra fra del dello della dei degli delle al allo alla ai agli alle dal dallo dalla dai dagli dalle nel nello nella nei negli nelle sul sullo sulla sui sugli sulle ' +
  'e ed o che chi cosa come quando quale quali quanto quanta quanti quante dove perche mi ti si ci vi me te se ne ho hai ha abbiamo hanno era erano ero stato stata sono e fatto fatta fatti fatte ' +
  'mio mia miei mie tuo tua suo sua ultimo ultima ultimi ultime ultim volta volte valore valori livello dimmi sai puoi vorrei voglio dammi mostrami fammi vedere diario dati registrato ' +
  'preso presa presi prese prendo prendere quale qual stato c avuto avevo nell nella dell della all alla sull quel quella questo questa').split(' '));
const GENERICHE = new Set(['esame', 'esami', 'sangue', 'analisi', 'referto', 'referti', 'risultato', 'risultati']);
const SINONIMI = { emocromo: ['sangue'], sangue: ['emocromo', 'analisi'], radiografia: ['rx', 'lastra'], lastra: ['radiografia', 'rx'], ecografia: ['eco'], risonanza: ['rmn', 'rm'], tac: ['tc'],
  farmaci: ['medicina'], farmaco: ['medicina'], pastiglia: ['compressa'], dottore: ['medico'], dottoressa: ['medico'] };
const MIS = [
  ['pressione', /pression/], ['febbre', /febbr|temperatur/], ['peso', /\bpeso|\bpesavo|\bchili|\bkg\b|\bpesato/], ['glicemia', /glicemi|zucchero/],
  ['battito', /battit|pulsazion|frequenza cardiaca|cuore batte/], ['saturazione', /saturazion|ossigeno/],
];
const radice = (w) => w.length > 4 ? w.slice(0, w.length - (w.length > 6 ? 2 : 1)) : w;

function parole(n) {
  const out = [];
  for (const w of n.split(/[^a-z0-9,.]+/)) {
    const p = w.replace(/[.,]+$/, '');
    if (p.length < 2 || VUOTE.has(p)) continue;
    out.push(p);
  }
  return out;
}
function testoVoce(v) { return norm([Diario.titoloVoce(v), v.zona, v.dose, v.medico, v.esito, v.note, v.valori].join(' ')); }
function combacia(testo, w) {
  const r = radice(w), varianti = [r, ...(SINONIMI[w] || []).map(radice)];
  return testo.split(/[^a-z0-9]+/).some((t) => varianti.some((x) => t.startsWith(x) || (t.length > 3 && x.startsWith(t))));
}
function periodo(n) {
  const g = (k) => new Date(Date.now() - k * 864e5).toISOString().slice(0, 10);
  const oggi = Diario.oggiISO();
  let m;
  if (/\boggi\b/.test(n)) return { da: oggi, nome: 'oggi' };
  if (/\bieri\b/.test(n)) return { da: g(1), a: g(1), nome: 'ieri' };
  if ((m = n.match(/ultim[ie] (\d+) (giorn|settiman|mes)/))) { const k = +m[1] * (m[2] === 'giorn' ? 1 : m[2] === 'mes' ? 30 : 7); return { da: g(k), nome: `negli ultimi ${m[1]} ${m[2] === 'giorn' ? 'giorni' : m[2] === 'mes' ? 'mesi' : 'settimane'}` }; }
  if (/settimana/.test(n)) return { da: g(7), nome: 'nell’ultima settimana' };
  if (/questo mese|ultimo mese|nel mese|un mese/.test(n)) return { da: g(30), nome: 'nell’ultimo mese' };
  if (/quest anno|ultimo anno|nell anno|un anno/.test(n)) return { da: g(365), nome: 'nell’ultimo anno' };
  return null;
}

function rispondi(domanda) {
  const D = Diario.dati(), n = norm(domanda);
  // Persona: se la domanda nomina qualcuno di casa, si parla di lui/lei
  let p = Diario.persona();
  for (const x of D.persone) { const nome = norm(x.nome.split(' ')[0]); if (nome.length > 2 && new RegExp(`\\b${nome}\\b`).test(n)) p = x; }
  const chi = p.id === Diario.persona().id ? '' : ` di ${p.nome}`;
  const per = periodo(n);
  let voci = D.voci.filter((v) => v.pid === p.id).sort((a, b) => b.data.localeCompare(a.data));
  if (per) voci = voci.filter((v) => v.data.slice(0, 10) >= per.da && (!per.a || v.data.slice(0, 10) <= per.a));
  const quando = per ? ' ' + per.nome : '';
  const kw = parole(n).filter((w) => !norm(p.nome).split(' ').includes(w) && !/^(oggi|ieri|settiman|mese|anno|giorni)/.test(w));

  // Profilo
  if (/allergi|allergic/.test(n)) return { t: p.allergie ? `Allergie${chi}: <b>${esc(p.allergie)}</b>.` : `Nel profilo${chi} non ci sono allergie segnate. Puoi aggiungerle con “Modifica”.` };
  if (/gruppo sangu/.test(n)) return { t: p.sangue ? `Gruppo sanguigno${chi}: <b>${esc(p.sangue)}</b>.` : `Il gruppo sanguigno${chi} non è segnato nel profilo.` };
  if (/medico di (famiglia|base)|mio medico/.test(n)) return { t: p.medico ? `Medico di famiglia${chi}: <b>${esc(p.medico)}</b>.` : 'Il medico di famiglia non è segnato nel profilo.' };
  if (/malatti|condizion|patologi/.test(n)) return { t: p.condizioni ? `Malattie e condizioni${chi}: <b>${esc(p.condizioni)}</b>.` : 'Nel profilo non ci sono malattie segnate.' };

  // Cure di oggi
  if (/devo prendere|cure|terapi|cura in corso|da prendere/.test(n)) {
    const ter = Diario.terapieOggi(p.id);
    if (!ter.length) return { t: `Non ci sono cure in corso${chi}.` };
    const oggi = Diario.oggiISO();
    const righe = ter.flatMap((t) => (t.orari.length ? t.orari : ['']).map((o) => `${D.prese[`${t.id}|${oggi}|${o}`] ? '✓' : '○'} <b>${esc(t.nome)}</b>${o ? ' alle ' + o : ''}${t.dose ? ' — ' + esc(t.dose) : ''}`));
    const mancano = righe.filter((r) => r.startsWith('○')).length;
    return { t: `Cure di oggi${chi}:<br>${righe.join('<br>')}<br>${mancano ? `Ne mancano <b>${mancano}</b>.` : 'Tutte prese. 👍'}` };
  }

  // Misure: pressione, febbre, peso…
  const mis = MIS.find(([, re]) => re.test(n));
  if (mis && !/esame|analisi|referto/.test(n)) {
    const [k] = mis, M = Diario.MISURE[k];
    const serie = voci.filter((v) => v.tipo === 'misura' && v.misura === k);
    if (!serie.length) return { t: `Non ho trovato misure di ${M.nome.toLowerCase()}${chi}${quando}.` };
    const u = serie[0];
    let t = `Ultima misura di ${M.nome.toLowerCase()}${chi}: <b>${esc(Diario.valoreMisura(u))}</b> il ${data(u.data)}.`;
    if (serie.length > 1) {
      const med = (f) => serie.reduce((s, v) => s + +f(v), 0) / serie.length;
      const val = serie.map((v) => +v.valore);
      t += M.doppia ? `<br>Media di ${serie.length} misure${quando}: <b>${Math.round(med((v) => v.valore))}/${Math.round(med((v) => v.valore2))}</b> ${M.unita}.`
        : `<br>Su ${serie.length} misure${quando}: media <b>${num(med((v) => v.valore))}</b>, minimo ${num(Math.min(...val))}, massimo ${num(Math.max(...val))} ${M.unita}.`;
      const meta = Math.floor(serie.length / 2);
      if (serie.length >= 4) {
        const nuovi = serie.slice(0, meta).reduce((s, v) => s + +v.valore, 0) / meta, vecchi = serie.slice(-meta).reduce((s, v) => s + +v.valore, 0) / meta;
        const d = (nuovi - vecchi) / (vecchi || 1);
        t += `<br>Andamento: ${Math.abs(d) < 0.03 ? 'stabile' : d > 0 ? 'in salita ↗' : 'in discesa ↘'}.`;
      }
    }
    return { t, voci: serie.slice(0, 3) };
  }

  // Valore di un esame ("quanto era il colesterolo?", "globuli rossi nell'ultimo esame")
  const specifiche = kw.filter((w) => !GENERICHE.has(w));
  if (specifiche.length && /valor|quanto|livell|risultat|globul|colesterol|emoglobin|ferro|vitamin|creatinin|trigliceri|tsh|psa|piastrin|bianch|rossi/.test(n)) {
    for (const v of voci.filter((x) => x.tipo === 'referto' || x.tipo === 'visita')) {
      const righe = [v.valori, v.note].join('\n').split(/\n|;/).map((r) => r.trim()).filter(Boolean);
      let migliore = null, punti = 0;
      for (const r of righe) { const nr = norm(r), s = specifiche.filter((w) => combacia(nr, w)).length; if (s > punti) { punti = s; migliore = r; } }
      if (migliore && punti >= Math.min(2, specifiche.length)) {
        return { t: `${data(v.data)}, <b>${esc(v.titolo)}</b>${v.medico ? ' (' + esc(v.medico) + ')' : ''}: ${esc(migliore)}.`, voci: [v] };
      }
    }
  }

  // Medicine prese
  if (/farmac|medicin|pastigl|compress|gocce|antibiotic/.test(n) && specifiche.filter((w) => !/^(farmac|medicin|pastigl|compress|gocce)/.test(w)).length === 0) {
    const l = voci.filter((v) => v.tipo === 'medicina');
    if (!l.length) return { t: `Non ci sono medicine segnate${chi}${quando}.` };
    const nomi = [...new Set(l.map((v) => v.titolo))];
    return { t: `Ultime medicine${chi}${quando}: ${nomi.slice(0, 5).map((x) => `<b>${esc(x)}</b>`).join(', ')}.${l.length > 1 ? `<br>In tutto ${l.length} volte${quando}.` : ''}`, voci: l.slice(0, 4) };
  }

  // Quale medico per una visita
  if (/medico|dottor|chi mi ha (seguit|visitat)|da chi/.test(n)) {
    const conMedico = voci.filter((v) => v.medico && (v.tipo === 'visita' || v.tipo === 'referto'));
    const cerca = specifiche.filter((w) => !/^(medic|dottor|seguit|visit)/.test(w));
    const l = cerca.length ? conMedico.filter((v) => cerca.some((w) => combacia(testoVoce(v), w))) : conMedico;
    if (l.length) { const v = l[0]; return { t: `${data(v.data)}: <b>${esc(v.titolo)}</b> con <b>${esc(v.medico)}</b>${v.esito ? '. Esito: ' + esc(v.esito) : ''}.`, voci: l.slice(0, 3) }; }
    if (!cerca.length) return { t: `Non ci sono visite con il nome del medico${chi}${quando}.` };
  }

  // Cerca le voci con le parole della domanda
  const cercate = kw.length ? kw : [];
  let trovate = cercate.length ? voci.filter((v) => { const t = testoVoce(v); return cercate.filter((w) => combacia(t, w)).length >= Math.min(cercate.length, cercate.length > 2 ? 2 : cercate.length); }) : [];
  if (!trovate.length && specifiche.length) trovate = voci.filter((v) => specifiche.some((w) => combacia(testoVoce(v), w)));
  if (/visit/.test(n) && !trovate.length) trovate = voci.filter((v) => v.tipo === 'visita');
  if (/esam|analisi|referto/.test(n) && !trovate.length) trovate = voci.filter((v) => v.tipo === 'referto');

  if (trovate.length) {
    const sint = trovate.filter((v) => v.tipo === 'sintomo');
    if (sint.length && (sint.length === trovate.length || /quante|spesso|andament|come va|frequen/.test(n))) {
      const ints = sint.map((v) => v.intensita).filter(Boolean);
      let t = `<b>${esc(sint[0].titolo)}</b>${chi}: ${sint.length === 1 ? 'una volta' : sint.length + ' volte'}${quando}, l’ultima il ${data(sint[0].data)}.`;
      if (ints.length) t += `<br>Intensità media <b>${num(ints.reduce((a, b) => a + b, 0) / ints.length)}/10</b> (massimo ${Math.max(...ints)}).`;
      if (!per && sint.length > 1) {
        const mese = sint.filter((v) => v.data >= new Date(Date.now() - 30 * 864e5).toISOString()).length;
        t += `<br>Nell’ultimo mese: ${mese} volt${mese === 1 ? 'a' : 'e'}.`;
      }
      return { t, voci: sint.slice(0, 3) };
    }
    const v = trovate[0];
    const tipo = Diario.TIPI[v.tipo].nome.toLowerCase();
    const extra = Diario.riassunto(v);
    if (trovate.length === 1 || /quando|ultim/.test(n)) {
      return { t: `${chi ? esc(p.nome) + ' — ' : ''}${/ultim/.test(n) ? 'L’ultima volta: ' : ''}<b>${data(v.data)}</b> — ${esc(Diario.titoloVoce(v))} (${tipo})${extra ? ', ' + esc(extra) : ''}.${trovate.length > 1 ? `<br>Ho trovato ${trovate.length} voci in tutto.` : ''}`, voci: trovate.slice(0, 3) };
    }
    return { t: `Ho trovato ${trovate.length} voci${chi}${quando}. Le più recenti:`, voci: trovate.slice(0, 5) };
  }

  if (!voci.length) return { t: `Il diario${chi} è ancora vuoto${quando}. Aggiungi sintomi, visite, referti o misure e poi chiedimi quello che vuoi.` };
  return { t: `Non ho trovato niente${kw.length ? ` su “${esc(kw.join(' '))}”` : ''}${chi}${quando}. Prova con altre parole, per esempio il nome dell’esame o della medicina.`, aiuto: true };
}

// ───────── Finestra della chat
const dlg = $('#d-chat'), lista = $('#d-chat-lista'), form = $('#d-chat-form'), campo = $('#d-chat-campo');
const ESEMPI = ['Quando ho fatto l’ultimo esame del sangue?', 'Quali sono le ultime medicine che ho preso?', 'Com’è la pressione nell’ultimo mese?', 'Quante volte ho avuto mal di testa?', 'Quale medico mi ha seguito nell’ultima visita?', 'Cosa devo prendere oggi?'];

function bolla(html, mia, voci = []) {
  const el = document.createElement('div');
  el.className = 'd-bolla' + (mia ? ' mia' : '');
  el.innerHTML = html;
  lista.append(el);
  if (voci.length) {
    const box = document.createElement('div'); box.className = 'd-chat-voci';
    box.innerHTML = voci.map((v) => { const t = Diario.TIPI[v.tipo], s = Diario.riassunto(v); return `<button type="button" class="d-voce" data-chat-voce="${v.id}" style="--c:${t.colore}">
      <span class="d-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${t.icona}</svg></span>
      <span class="d-voce-info"><b>${esc(Diario.titoloVoce(v))}</b><small>${data(v.data)}${s ? ' · ' + esc(s) : ''}</small></span><span class="d-ora">›</span></button>`; }).join('');
    lista.append(box);
  }
  lista.scrollTo({ top: lista.scrollHeight, behavior: 'smooth' });
}
function esempi() {
  const el = document.createElement('div'); el.className = 'd-esempi';
  el.innerHTML = ESEMPI.map((e) => `<button type="button" class="chip" data-esempio="${esc(e)}">${esc(e)}</button>`).join('');
  lista.append(el);
}
window.apriChiedi = () => {
  if (!Diario.persona()) return;
  lista.innerHTML = '';
  bolla(`Ciao! Posso rispondere a domande sul diario di <b>${esc(Diario.persona().nome)}</b>: quando hai fatto un esame, le ultime medicine prese, che medico ti ha seguito, come va la pressione…<br><small>Funziona senza internet: i dati non escono dal telefono.</small>`);
  esempi();
  dlg.showModal();
};
function chiedi(q) {
  q = q.trim(); if (!q) return;
  lista.querySelector('.d-esempi')?.remove();
  bolla(esc(q), true);
  let r;
  try { r = rispondi(q); } catch (e) { r = { t: 'Scusa, non sono riuscito a capire. Prova a chiedere in un altro modo.' }; console.error(e); }
  setTimeout(() => { bolla(r.t, false, r.voci || []); if (r.aiuto) esempi(); }, 250);
}
form.addEventListener('submit', (e) => { e.preventDefault(); chiedi(campo.value); campo.value = ''; });
dlg.addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.esempio) chiedi(b.dataset.esempio);
  else if (b.dataset.chatVoce) { dlg.close(); Diario.apriVoce(b.dataset.chatVoce); }
  else if (b.dataset.chiudiChat !== undefined) dlg.close();
});

// Domanda a voce, se il telefono lo permette
const Riconosci = window.SpeechRecognition || window.webkitSpeechRecognition;
const mic = $('#d-chat-mic');
if (Riconosci) {
  mic.hidden = false;
  mic.addEventListener('click', () => {
    const r = new Riconosci(); r.lang = 'it-IT'; r.interimResults = false;
    mic.classList.add('ascolto');
    r.onresult = (e) => chiedi(e.results[0][0].transcript);
    r.onend = () => mic.classList.remove('ascolto');
    r.start();
  });
}
window.rispondiDiario = rispondi; // usato dai test
})();
