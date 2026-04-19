/* ============================================================
   HarvestID Malang Raya v2 — Main JS
   Fitur: Prediksi harga, histori 6mgg, cuaca BMKG, Malang Raya
   ============================================================ */

const FMT = n => 'Rp ' + Number(n).toLocaleString('id-ID');
const FMT_SHORT = n => {
  if (n >= 1000000) return 'Rp ' + (n/1000000).toFixed(1)+'jt';
  if (n >= 1000)    return 'Rp ' + (n/1000).toFixed(0)+'rb';
  return 'Rp ' + n;
};

const ICONS = {
  beras_medium:'🌾',beras_mentari:'🌾',minyak_goreng_curah:'🫙',minyak_goreng_bimoli:'🫙',
  daging_sapi:'🥩',daging_ayam_potong:'🍗',daging_ayam_kampung:'🐔',
  telur_ayam_broiler:'🥚',telur_ayam_kampung:'🥚',
  gula_pasir:'🍬',garam_yodium:'🧂',kacang_tanah:'🥜',
  cabe_merah_besar:'🌶️',susu_bendera:'🥛',susu_dancow:'🥛',susu_indomilk:'🥛',
};
const KATEGORI = {
  beras_medium:'Serealia',beras_mentari:'Serealia',
  minyak_goreng_curah:'Minyak',minyak_goreng_bimoli:'Minyak',
  daging_sapi:'Daging',daging_ayam_potong:'Daging',daging_ayam_kampung:'Daging',
  telur_ayam_broiler:'Telur & Susu',telur_ayam_kampung:'Telur & Susu',
  gula_pasir:'Bumbu',garam_yodium:'Bumbu',kacang_tanah:'Kacang',
  cabe_merah_besar:'Hortikultura',
  susu_bendera:'Telur & Susu',susu_dancow:'Telur & Susu',susu_indomilk:'Telur & Susu',
};
const HET_MAP = {
  beras_medium:12500,minyak_goreng_curah:15700,minyak_goreng_bimoli:14000,
  gula_pasir:17500,telur_ayam_broiler:27000,daging_ayam_potong:36750,
};

// Clock
function updateClock() {
  const el = document.getElementById('live-clock');
  if(!el) return;
  el.textContent = new Date().toLocaleString('id-ID',{
    weekday:'short',day:'numeric',month:'short',year:'numeric',
    hour:'2-digit',minute:'2-digit',timeZone:'Asia/Jakarta'
  }) + ' WIB';
}
updateClock(); setInterval(updateClock, 30000);

// Reveal
const revealObs = new IntersectionObserver(entries => {
  entries.forEach(e => { if(e.isIntersecting) e.target.classList.add('visible'); });
},{threshold:0.06});
document.querySelectorAll('.reveal').forEach(el => revealObs.observe(el));

// State
let allData=[], selectedId=null, chartInstance=null, activeFilter='semua', wilayahData=null;

// ── LOAD ALL ──────────────────────────────────────────────────
async function loadDashboard() {
  try {
    const [hr, rr, wr, cr] = await Promise.all([
      fetch('/api/harga'), fetch('/api/ringkasan'),
      fetch('/api/wilayah'), fetch('/api/cuaca'),
    ]);
    const [hj, rj, wj, cj] = await Promise.all([hr.json(),rr.json(),wr.json(),cr.json()]);
    allData = hj.data; wilayahData = wj;
    renderKomoditasGrid(allData);
    renderRingkasan(rj);
    renderHeroPriceList(allData.slice(0,5));
    renderCuacaWidget(cj);
    renderWilayahTabs(wj);
    if(allData.length) setTimeout(()=>selectKomoditas(allData[0].id), 600);
  } catch(err){ console.error(err); }
}

function setEl(id,val){ const e=document.getElementById(id); if(e) e.textContent=val; }

// ── RINGKASAN ─────────────────────────────────────────────────
function renderRingkasan(d) {
  setEl('sum-total',d.total_komoditas);
  setEl('sum-naik',d.naik);
  setEl('sum-turun',d.turun);
  setEl('sum-stabil',d.stabil);
  setEl('sum-tanggal',d.tanggal_data);
  if(d.paling_berubah)
    setEl('sum-paling',`${d.paling_berubah.nama} (${d.paling_berubah.persen>0?'+':''}${d.paling_berubah.persen}%)`);
  if(d.cakupan_wilayah){
    const tot=(d.cakupan_wilayah.kab_malang_kecamatan||0)+(d.cakupan_wilayah.kota_malang_kecamatan||0)+(d.cakupan_wilayah.kota_batu_kecamatan||0);
    setEl('sum-kecamatan', tot);
  }
}

// ── CUACA BMKG ────────────────────────────────────────────────
function renderCuacaWidget(c) {
  const w = document.getElementById('cuaca-widget');
  if(!w||!c) return;
  const n=c.kondisi_saat_ini||{}, p=c.prakiraan_harian||[], pw=c.prakiraan_per_wilayah||{};
  w.innerHTML = `
    <div class="cuaca-header">
      <div class="cuaca-main">
        <div class="cuaca-ikon">${n.ikon||'🌤️'}</div>
        <div class="cuaca-info">
          <div class="cuaca-kondisi">${n.kondisi||'—'}</div>
          <div class="cuaca-suhu">${n.suhu||'—'}°C <span class="cuaca-range">(${n.suhu_min}–${n.suhu_max}°C)</span></div>
          <div class="cuaca-detail-row">
            <span>💧 ${n.kelembaban}%</span>
            <span>💨 ${n.kecepatan_angin} km/h ${n.arah_angin}</span>
            <span>🌧 ${n.curah_hujan_harian} mm/hari</span>
          </div>
          <a href="${c.url}" target="_blank" class="cuaca-bmkg-badge">📡 Data BMKG — ${c.stasiun}</a>
        </div>
      </div>
      ${c.peringatan?`<div class="cuaca-warning"><span>⚠️</span><div><strong>Peringatan BMKG:</strong> ${c.peringatan}</div></div>`:''}
    </div>
    <div class="cuaca-section-title" style="margin:1rem 0 0.6rem;">Prakiraan 7 Hari ke Depan</div>
    <div class="cuaca-7hari-grid">
      ${p.map((d,i)=>`
        <div class="cuaca-hari-card ${i===0?'today':''}">
          <div class="cuaca-hari-nama">${i===0?'Hari Ini':d.hari}</div>
          <div class="cuaca-hari-tanggal">${d.tanggal}</div>
          <div class="cuaca-hari-ikon">${d.ikon}</div>
          <div class="cuaca-hari-suhu">${d.suhu_min}–${d.suhu_max}°C</div>
          <div class="cuaca-hari-hujan">
            <div class="hujan-bar"><div class="hujan-fill" style="width:${d.hujan_prob}%;background:${d.hujan_prob>70?'#dc2626':d.hujan_prob>40?'#d97706':'#16a34a'};"></div></div>
            <span>${d.hujan_prob}%</span>
          </div>
        </div>`).join('')}
    </div>
    <div class="cuaca-section-title" style="margin:1rem 0 0.6rem;">Prakiraan Per Wilayah Malang Raya</div>
    <div class="wilayah-cuaca-grid">
      ${Object.entries(pw).map(([nm,d])=>`
        <div class="wilayah-cuaca-card">
          <div class="wc-ikon">${d.ikon}</div>
          <div class="wc-info">
            <div class="wc-nama">${nm}</div>
            <div class="wc-kondisi">${d.kondisi}</div>
            <div class="wc-suhu">${d.suhu}</div>
          </div>
        </div>`).join('')}
    </div>
    ${c.dampak_pangan?`<div class="cuaca-dampak"><span>🌾</span><div><strong>Dampak Pangan:</strong> ${c.dampak_pangan}</div></div>`:''}
  `;
}

// ── WILAYAH TABS ──────────────────────────────────────────────
function renderWilayahTabs(wdata) {
  const tabBar = document.getElementById('wilayah-tab-bar');
  if(!tabBar) return;
  const tabs=[
    {key:'kab_malang',label:'🏘️ Kab. Malang',sub:'21 kecamatan'},
    {key:'kota_malang',label:'🏙️ Kota Malang',sub:'5 kecamatan'},
    {key:'kota_batu',label:'🏔️ Kota Batu',sub:'3 kecamatan'},
  ];
  tabBar.innerHTML = tabs.map(t=>`
    <button class="wilayah-tab ${t.key==='kab_malang'?'active':''}" data-key="${t.key}" onclick="switchWilayahTab('${t.key}')">
      ${t.label}<span class="wt-sub">${t.sub}</span>
    </button>`).join('');
  renderWilayahPanel('kab_malang', wdata.kab_malang);
}

window.switchWilayahTab = function(key) {
  document.querySelectorAll('.wilayah-tab').forEach(b=>b.classList.toggle('active', b.dataset.key===key));
  const map={kab_malang:wilayahData.kab_malang,kota_malang:wilayahData.kota_malang,kota_batu:wilayahData.kota_batu};
  renderWilayahPanel(key, map[key]);
};

function renderWilayahPanel(key, wd) {
  const panel=document.getElementById('wilayah-panel');
  if(!panel||!wd) return;
  panel.innerHTML = `
    <div class="wilayah-summary-row">
      <div class="ws-item"><div class="ws-num">${wd.jumlah_kecamatan}</div><div class="ws-label">Kecamatan</div></div>
      <div class="ws-item" style="color:#dc2626;"><div class="ws-num">${wd.naik}</div><div class="ws-label">Naik</div></div>
      <div class="ws-item" style="color:#16a34a;"><div class="ws-num">${wd.turun}</div><div class="ws-label">Turun</div></div>
      <div class="ws-item" style="color:#d97706;"><div class="ws-num">${wd.stabil}</div><div class="ws-label">Stabil</div></div>
    </div>
    <div class="ws-source">Sumber: ${wd.sumber}</div>
    <div class="ws-harga-grid">
      ${(wd.harga||[]).map(k=>{
        const p=k.perubahan_persen,cl=p>0?'badge-red':p<0?'badge-green':'badge-yellow',sym=p>0?'↑':p<0?'↓':'→';
        return `<div class="ws-harga-item">
          <div class="ws-harga-icon">${ICONS[k.id]||'📦'}</div>
          <div class="ws-harga-info">
            <div class="ws-harga-nama">${k.nama}</div>
            <div class="ws-harga-harga">${FMT(k.harga)}<span class="ws-satuan"> /${k.satuan}</span></div>
          </div>
          <div class="badge ${cl}">${sym}${Math.abs(p)}%</div>
        </div>`;
      }).join('')}
    </div>`;
}

// ── KOMODITAS GRID ────────────────────────────────────────────
function renderKomoditasGrid(data) {
  const grid=document.getElementById('komoditas-grid');
  if(!grid) return;
  const filtered=activeFilter==='semua'?data:data.filter(k=>(KATEGORI[k.id]||'')===activeFilter);
  grid.innerHTML=filtered.map(k=>{
    const icon=ICONS[k.id]||'📦',het=HET_MAP[k.id];
    const hetPct=het?Math.min(140,(k.harga/het*100)).toFixed(0):null;
    const hetColor=het?(k.harga>het*1.05?'#dc2626':k.harga>het?'#ea580c':'#16a34a'):'#3b82f6';
    const bClass=k.perubahan_persen>0?'badge-red':k.perubahan_persen<0?'badge-green':'badge-yellow';
    const sym=k.perubahan_persen>0?'↑':k.perubahan_persen<0?'↓':'→';
    const pct=Math.abs(k.perubahan_persen);
    const pt=k.prediksi_trend||'stabil';
    const ptLabel=pt==='naik'?'📈 Prediksi Naik':pt==='turun'?'📉 Prediksi Turun':'➡️ Stabil';
    const ptClass=pt==='naik'?'pred-naik':pt==='turun'?'pred-turun':'pred-stabil';
    const ph=k.prediksi_harga_minggu_depan;
    return `
      <div class="card komoditas-card ${selectedId===k.id?'active':''}" onclick="selectKomoditas('${k.id}')" data-id="${k.id}">
        <div class="kcard-top"><div class="kcard-icon">${icon}</div><div class="kcard-name">${k.nama}</div></div>
        <div class="kcard-price">${FMT(k.harga)}</div>
        <div class="kcard-unit">/ ${k.satuan}</div>
        <div class="kcard-footer"><span class="badge ${bClass}">${sym} ${pct}%</span><span class="kcard-source">SI-HARKEPO</span></div>
        <div class="kcard-prediksi ${ptClass}"><span>${ptLabel}</span>${ph?`<span class="pred-harga">${FMT_SHORT(ph)}</span>`:''}</div>
        ${het?`<div class="het-bar-wrap" style="margin-top:8px;">
          <div class="het-bar-label"><span>vs HET</span><span style="color:${hetColor};font-weight:600;">${hetPct}%</span></div>
          <div class="het-bar"><div class="het-bar-fill" style="width:${Math.min(100,hetPct)}%;background:${hetColor};"></div></div>
        </div>`:''}
      </div>`;
  }).join('');
}

// ── SELECT KOMODITAS ──────────────────────────────────────────
async function selectKomoditas(id) {
  selectedId=id;
  document.querySelectorAll('.komoditas-card').forEach(c=>c.classList.toggle('active',c.dataset.id===id));
  const kdata=allData.find(k=>k.id===id);
  if(!kdata) return;
  setEl('chart-title',(ICONS[id]||'')+' '+kdata.nama);
  setEl('chart-subtitle',`Sumber: ${kdata.sumber} · ${kdata.catatan}`);
  const het=HET_MAP[id];
  document.getElementById('chart-summary').innerHTML=`
    <div class="cpill"><div class="cpill-val">${FMT(kdata.harga)}</div><div class="cpill-label">Harga Saat Ini</div></div>
    <div class="cpill"><div class="cpill-val">${FMT(kdata.harga_lama)}</div><div class="cpill-label">Periode Lalu</div></div>
    ${het?`<div class="cpill"><div class="cpill-val">${FMT(het)}</div><div class="cpill-label">HET Bapanas</div></div>`:''}
  `;
  try {
    const hRes=await fetch('/api/histori/'+id);
    const hData=await hRes.json();
    renderHistoriChart(id, kdata, hData);
    renderPrediksiInfo(hData);
  } catch(e){ await renderBarChart(id, kdata); }
  document.getElementById('chart-section').scrollIntoView({behavior:'smooth',block:'start'});
}

// ── HISTORI + PREDIKSI CHART ──────────────────────────────────
function renderHistoriChart(id, kdata, hd) {
  if(chartInstance){chartInstance.destroy();chartInstance=null;}
  const canvas=document.getElementById('main-chart');
  if(!canvas) return;
  const lH=hd.label_histori||[], lP=hd.label_prediksi||[];
  const hist=hd.histori||[], pred=hd.prediksi||[];
  const allLabels=[...lH,...lP];
  const histPts=[...hist,...Array(lP.length).fill(null)];
  const predPts=[...Array(lH.length-1).fill(null), hist[hist.length-1]||null, ...pred];
  const het=HET_MAP[id];
  chartInstance=new Chart(canvas.getContext('2d'),{
    type:'line',
    data:{
      labels:allLabels,
      datasets:[
        {label:'Histori Harga',data:histPts,borderColor:'#2563eb',backgroundColor:'rgba(37,99,235,0.07)',
         borderWidth:2.5,pointRadius:4,pointBackgroundColor:'#2563eb',tension:0.35,fill:true,spanGaps:false},
        {label:'Prediksi Harga',data:predPts,borderColor:'#d97706',backgroundColor:'rgba(217,119,6,0.05)',
         borderWidth:2,borderDash:[6,4],pointRadius:4,pointBackgroundColor:'#d97706',tension:0.35,fill:false,spanGaps:false},
        ...(het?[{label:`HET (${FMT(het)})`,data:Array(allLabels.length).fill(het),
          borderColor:'#16a34a',borderWidth:1.5,borderDash:[4,4],pointRadius:0,fill:false}]:[]),
      ]
    },
    options:{
      responsive:true,maintainAspectRatio:false,
      interaction:{mode:'index',intersect:false},
      plugins:{
        legend:{display:true,position:'top',labels:{font:{size:12},boxWidth:16,padding:14}},
        tooltip:{callbacks:{label:ctx=>ctx.raw===null?null:`${ctx.dataset.label}: ${FMT(ctx.raw)}`}}
      },
      scales:{
        x:{grid:{color:'rgba(0,0,0,0.05)'},ticks:{font:{size:11}}},
        y:{grid:{color:'rgba(0,0,0,0.05)'},ticks:{font:{size:11},callback:v=>FMT_SHORT(v)}}
      }
    }
  });
  document.getElementById('chart-note').innerHTML=`
    <span style="color:#2563eb;">━━</span> Data Histori &nbsp;
    <span style="color:#d97706;">╌╌</span> Prediksi ${lP[0]}–${lP[lP.length-1]} &nbsp;
    ${het?`<span style="color:#16a34a;">╌╌</span> HET Bapanas`:''}
    <span style="margin-left:8px;color:#9ca3af;">* Prediksi bukan data resmi</span>
  `;
}

function renderPrediksiInfo(hd) {
  const box=document.getElementById('prediksi-box');
  if(!box) return;
  const tr=hd.prediksi_trend||'stabil', f=hd.faktor||'', pl=hd.prediksi||[], lp=hd.label_prediksi||[], curr=hd.harga_saat_ini;
  const tl=tr==='naik'?'📈 Diprediksi NAIK':tr==='turun'?'📉 Diprediksi TURUN':'➡️ Diprediksi STABIL';
  const tc=tr==='naik'?'pred-box-naik':tr==='turun'?'pred-box-turun':'pred-box-stabil';
  box.className='prediksi-box '+tc;
  box.innerHTML=`
    <div class="pb-header"><div class="pb-label">Prediksi Harga</div><div class="pb-trend">${tl}</div></div>
    <div class="pb-weeks">
      ${pl.map((h,i)=>{
        const diff=curr?h-curr:0, pct=curr?((diff/curr)*100).toFixed(1):0, cl=diff>0?'#dc2626':diff<0?'#16a34a':'#6b7280';
        return `<div class="pb-week">
          <div class="pb-week-label">${lp[i]||'Mgg '+(i+1)}</div>
          <div class="pb-week-harga" style="color:${cl};">${FMT(h)}</div>
          <div class="pb-week-diff" style="color:${cl};">${diff>=0?'+':''}${pct}%</div>
        </div>`;
      }).join('')}
    </div>
    ${f?`<div class="pb-faktor"><span>💡</span><div><strong>Faktor:</strong> ${f}</div></div>`:''}
    <div class="pb-disclaimer">* Prediksi berdasarkan analisis tren historis + faktor musiman. Bukan data resmi pemerintah.</div>
  `;
  box.style.display='block';
}

// ── BAR CHART (fallback) ──────────────────────────────────────
async function renderBarChart(id, kdata) {
  if(chartInstance){chartInstance.destroy();chartInstance=null;}
  let kecData=[];
  try {
    const res=await fetch('/api/kecamatan');
    const json=await res.json();
    const km={daging_ayam_potong:'daging_ayam',beras_medium:'beras_medium',daging_sapi:'daging_sapi',telur_ayam_broiler:'telur_broiler'};
    const kf=km[id];
    if(kf) kecData=json.data.filter(r=>r.harga[kf]!==undefined)
      .map(r=>({kec:r.kecamatan,wilayah:r.wilayah,val:r.harga[kf]}))
      .sort((a,b)=>b.val-a.val);
  } catch(e){}
  if(!kecData.length) return;
  const canvas=document.getElementById('main-chart');
  if(!canvas) return;
  const het=HET_MAP[id];
  const colors=kecData.map(d=>{
    if(d.wilayah==='Kota Malang') return 'rgba(22,163,74,0.7)';
    if(d.wilayah==='Kota Batu') return 'rgba(217,119,6,0.7)';
    return het&&d.val>het*1.05?'rgba(220,38,38,0.7)':'rgba(37,99,235,0.7)';
  });
  chartInstance=new Chart(canvas.getContext('2d'),{
    type:'bar',
    data:{
      labels:kecData.map(d=>d.kec),
      datasets:[
        {label:kdata.nama,data:kecData.map(d=>d.val),backgroundColor:colors,borderRadius:5},
        ...(het?[{label:`HET (${FMT(het)})`,data:Array(kecData.length).fill(het),type:'line',
          borderColor:'#16a34a',borderWidth:1.5,borderDash:[4,4],pointRadius:0,fill:false}]:[]),
      ]
    },
    options:{responsive:true,maintainAspectRatio:false,
      plugins:{legend:{display:true,position:'top'},
        tooltip:{callbacks:{label:ctx=>`${ctx.dataset.label}: ${FMT(ctx.raw)}`}}},
      scales:{y:{ticks:{callback:v=>FMT_SHORT(v)}}}}
  });
  document.getElementById('chart-note').innerHTML=`
    <span style="color:#2563eb;">■</span> Kab. Malang &nbsp;
    <span style="color:#16a34a;">■</span> Kota Malang &nbsp;
    <span style="color:#d97706;">■</span> Kota Batu
  `;
}

// ── HERO PRICE LIST ───────────────────────────────────────────
function renderHeroPriceList(items) {
  const el=document.getElementById('hero-price-list');
  if(!el) return;
  el.innerHTML=items.map(k=>{
    const sym=k.perubahan_persen>0?'↑':k.perubahan_persen<0?'↓':'→';
    const cl=k.perubahan_persen>0?'#fca5a5':k.perubahan_persen<0?'#86efac':'#fde68a';
    return `<div class="hero-price-row">
      <div class="hpr-left"><span class="hpr-icon">${ICONS[k.id]||'📦'}</span><span class="hpr-name">${k.nama}</span></div>
      <div class="hpr-right"><span class="hpr-price">${FMT(k.harga)}</span><span class="hpr-change" style="color:${cl};">${sym}${Math.abs(k.perubahan_persen)}%</span></div>
    </div>`;
  }).join('');
}

// ── FILTER TABS ───────────────────────────────────────────────
document.querySelectorAll('.filter-tab').forEach(btn=>{
  btn.addEventListener('click',()=>{
    document.querySelectorAll('.filter-tab').forEach(b=>b.classList.remove('active'));
    btn.classList.add('active');
    activeFilter=btn.dataset.filter;
    renderKomoditasGrid(allData);
  });
});

// ── KECAMATAN TABLE ───────────────────────────────────────────
async function loadKecamatanTable() {
  try {
    const res=await fetch('/api/kecamatan');
    const json=await res.json();
    const tbody=document.getElementById('kec-tbody');
    if(!tbody) return;
    const groups={'Kabupaten Malang':[],'Kota Malang':[],'Kota Batu':[]};
    json.data.forEach(r=>{ if(groups[r.wilayah]) groups[r.wilayah].push(r); });
    let html='';
    Object.entries(groups).forEach(([nm,rows])=>{
      html+=`<tr class="kec-group-header"><td colspan="5" style="background:#f1f5f9;font-weight:700;color:#0a1628;padding:0.6rem 1rem;">${nm}</td></tr>`;
      rows.forEach(r=>{
        const h=r.harga;
        html+=`<tr>
          <td>${r.kecamatan}</td>
          <td>${h.beras_medium?FMT(h.beras_medium):'—'}</td>
          <td>${h.daging_ayam?FMT(h.daging_ayam):'—'}</td>
          <td>${h.daging_sapi?FMT(h.daging_sapi):'—'}</td>
          <td>${h.telur_broiler?FMT(h.telur_broiler):'—'}</td>
        </tr>`;
      });
    });
    tbody.innerHTML=html;
    setEl('kec-total', json.meta.total_kecamatan);
  } catch(err){ console.error(err); }
}

// ── NATIONAL COMPARISON ───────────────────────────────────────
async function loadComparison() {
  try {
    const res=await fetch('/api/nasional');
    const json=await res.json();
    const cont=document.getElementById('comparison-container');
    if(!cont) return;
    const km={
      'beras_medium_1':{local:'beras_medium',localNama:'Beras Medium',localHarga:null},
      'telur_ayam':{local:'telur_ayam_broiler',localNama:'Telur Ayam Broiler',localHarga:null},
      'daging_sapi_1':{local:'daging_sapi',localNama:'Daging Sapi',localHarga:null},
      'minyak_goreng_curah':{local:'minyak_goreng_curah',localNama:'Minyak Goreng Curah',localHarga:null},
      'gula_pasir':{local:'gula_pasir',localNama:'Gula Pasir',localHarga:null},
      'cabai_merah_besar':{local:'cabe_merah_besar',localNama:'Cabai Merah Besar',localHarga:null},
    };
    allData.forEach(k=>{ Object.values(km).forEach(m=>{ if(m.local===k.id) m.localHarga=k.harga; }); });
    cont.innerHTML=json.data.filter(d=>km[d.id]).map(d=>{
      const m=km[d.id];
      if(!m.localHarga) return '';
      const diff=m.localHarga-d.harga, pct=((diff/d.harga)*100).toFixed(1);
      const more=diff>0, bw=Math.min(Math.abs(pct)*2,100);
      return `<div class="comp-row">
        <div class="comp-nama">${m.localNama}</div>
        <div class="comp-prices">
          <div class="comp-local"><div class="comp-val">${FMT(m.localHarga)}</div><div class="comp-label">Kab. Malang</div></div>
          <div class="comp-bar-area">
            <div class="comp-bar" style="background:${more?'#fef2f2':'#f0fdf4'};">
              <div class="comp-bar-fill" style="width:${bw}%;background:${more?'#dc2626':'#16a34a'};"></div>
            </div>
            <div class="comp-diff" style="color:${more?'#dc2626':'#16a34a'};">${more?'+':''}${pct}% vs Nasional</div>
          </div>
          <div class="comp-national"><div class="comp-val">${FMT(d.harga)}</div><div class="comp-label">Nasional (PIHPS BI)</div></div>
        </div>
      </div>`;
    }).join('');
  } catch(err){ console.error(err); }
}

// ── INIT ──────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded',()=>{
  loadDashboard();
  loadKecamatanTable();
  loadComparison();
  setTimeout(()=>document.querySelectorAll('.reveal').forEach(el=>revealObs.observe(el)), 1200);
});
