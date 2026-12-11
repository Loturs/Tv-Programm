/* Romans TV-Planer: lokale, dauerhafte Interessen- und Erinnerungsregeln.
   Kein Push-Versand: dieser braucht einen authentifizierten Server. */
(()=>{
'use strict';
const KEY='roman-tv-reminder-rules-v1';
const groups={
 'Creator / Livestreams':['Steinwallen','Gronkh','HandOfBlood'],
 'Wintersport':['Alle Wintersport-Liveübertragungen','Biathlon','Skispringen','Ski alpin','Langlauf','Nordische Kombination','Rodeln','Bob','Skeleton','Snowboard'],
 'Rennsport':['Formel 1','DTM','WRC','WEC','NLS','24h Nürburgring'],
 'Gaming':['League of Legends','World of Warcraft','Crusader Kings III','Victoria 3','Europa Universalis','Minecraft']
};
const options=[['0','Zum Beginn'],['5','5 Minuten vorher'],['10','10 Minuten vorher'],['15','15 Minuten vorher'],['30','30 Minuten vorher'],['60','1 Stunde vorher'],['120','2 Stunden vorher'],['180','3 Stunden vorher'],['360','6 Stunden vorher'],['720','12 Stunden vorher'],['1440','1 Tag vorher'],['2880','2 Tage vorher'],['4320','3 Tage vorher'],['7200','5 Tage vorher'],['10080','7 Tage vorher']];
const root=document.createElement('section');root.id='roman-reminder-rules';root.setAttribute('aria-label','Dauerhafte Benachrichtigungsregeln');
root.innerHTML=`<style>#roman-reminder-rules{max-width:1120px;margin:18px auto;padding:16px;border:1px solid #a9bdd0;border-radius:14px;font-family:system-ui,sans-serif;color:inherit}#roman-reminder-rules h2{margin-top:0}#roman-reminder-rules .rr-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,235px),1fr));gap:12px}#roman-reminder-rules fieldset{border:1px solid #a9bdd0;border-radius:10px}#roman-reminder-rules label{display:block;margin:8px 0}#roman-reminder-rules select,#roman-reminder-rules input[type=number],#roman-reminder-rules button{font:inherit;padding:8px;border-radius:8px;border:1px solid #8299ad;max-width:100%}#roman-reminder-rules button{cursor:pointer}#roman-reminder-rules .rr-times{display:flex;flex-wrap:wrap;gap:8px}#roman-reminder-rules .rr-times label{border:1px solid #9ab0c2;border-radius:8px;padding:6px}#roman-reminder-rules .rr-note{font-size:13px;line-height:1.5;opacity:.85}#roman-reminder-rules :focus-visible{outline:3px solid orange;outline-offset:2px}</style><h2>🔔 Meine dauerhaften Erinnerungen</h2><p class="rr-note">Einmal Interessen auswählen und mehrere Vorlaufzeiten festlegen. Die Auswahl bleibt auf diesem Gerät gespeichert. <strong>Handy-Push bei geschlossener Webseite ist noch nicht aktiv</strong>: Dafür müssen wir einen kostenlosen Push-Server und die Geräteanmeldung anbinden.</p><div class="rr-grid" id="rr-groups"></div><h3>Wann möchtest du erinnert werden?</h3><div class="rr-times" id="rr-times"></div><div><label>Zusätzlicher eigener Vorlauf: <input id="rr-custom" type="number" min="1" max="365" step="1" placeholder="Zahl"></label><label>Einheit <select id="rr-unit"><option value="1">Minuten</option><option value="60">Stunden</option><option value="1440">Tage</option></select></label></div><p><button type="button" id="rr-save">Einstellungen speichern</button> <button type="button" id="rr-reset">Zurücksetzen</button></p><p class="rr-note" id="rr-status" role="status" aria-live="polite"></p>`;
const target=document.querySelector('main')||document.body;target.append(root);
const q=id=>root.querySelector('#'+id);let state={interests:['Steinwallen','Alle Wintersport-Liveübertragungen'],minutes:[15],custom:null};
try{const x=JSON.parse(localStorage.getItem(KEY));if(x&&Array.isArray(x.interests)&&Array.isArray(x.minutes))state={...state,...x}}catch{}
for(const [group,values] of Object.entries(groups)){
 const f=document.createElement('fieldset');const legend=document.createElement('legend');legend.textContent=group;f.append(legend);
 for(const v of values){const l=document.createElement('label'),c=document.createElement('input');c.type='checkbox';c.value=v;c.dataset.kind='interest';c.checked=state.interests.includes(v);l.append(c,document.createTextNode(' '+v));f.append(l)}q('rr-groups').append(f)
}
for(const [value,label] of options){const l=document.createElement('label'),c=document.createElement('input');c.type='checkbox';c.value=value;c.dataset.kind='minutes';c.checked=state.minutes.includes(Number(value));l.append(c,document.createTextNode(' '+label));q('rr-times').append(l)}
if(state.custom&&Number.isInteger(state.custom.value)){q('rr-custom').value=state.custom.value;q('rr-unit').value=String(state.custom.unit)}
q('rr-save').addEventListener('click',()=>{
 const interests=[...root.querySelectorAll('[data-kind="interest"]:checked')].map(x=>x.value);
 const minutes=[...root.querySelectorAll('[data-kind="minutes"]:checked')].map(x=>Number(x.value));
 const raw=q('rr-custom').value.trim();let custom=null;
 if(raw){const n=Number(raw),unit=Number(q('rr-unit').value);if(!Number.isInteger(n)||n<1||n>365){q('rr-status').textContent='Bitte für den eigenen Vorlauf eine ganze Zahl zwischen 1 und 365 eingeben.';return}custom={value:n,unit};minutes.push(n*unit)}
 const payload={interests,minutes:[...new Set(minutes)].sort((a,b)=>a-b),custom,onlyLive:true,updatedAt:new Date().toISOString()};
 try{localStorage.setItem(KEY,JSON.stringify(payload));q('rr-status').textContent='Gespeichert: '+interests.length+' Interessen und '+payload.minutes.length+' Erinnerungszeitpunkte. Noch keine Hintergrund-Push-Zustellung.'}
 catch{q('rr-status').textContent='Lokales Speichern ist in diesem Browser nicht verfügbar.'}
});
q('rr-reset').addEventListener('click',()=>{root.querySelectorAll('input[type=checkbox]').forEach(c=>c.checked=false);q('rr-custom').value='';try{localStorage.removeItem(KEY)}catch{}q('rr-status').textContent='Einstellungen zurückgesetzt.'});
window.RomanReminderRules={get:()=>{try{return JSON.parse(localStorage.getItem(KEY))}catch{return null}}};
})();
