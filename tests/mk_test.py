"""Génère test.html (index.html + état de départ + tests) à ouvrir dans Edge headless.
Usage : python mk_test.py ../index.html test.html"""
import sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()

pre = r"""<script>
localStorage.clear();
localStorage.setItem('carnet-street-state',JSON.stringify({setup:false,prefs:{sound:false,vibe:false,bw:64,freq:4}}));
</script>
"""

post = r"""<script>
(function(){const R=[];const ok=(n,c,info)=>R.push((c?'PASS ':'FAIL ')+n+(info!==undefined?' :: '+JSON.stringify(info):''));
try{
  // 0. Premier lancement
  ok('accueil : feuille Bienvenue',!!$('#sheet')&&$('#sheet').innerHTML.includes('Bienvenue'));
  ACT.setupOk();ok('setup enregistré',S.setup===true&&!$('#sheet'));
  // 1. Lecture des prescriptions
  ok('repsOf 5×5',repsOf('5×5')===5);ok('repsOf tenue = 0',repsOf('3×10 s')===0&&repsOf('5×8 s')===0,[repsOf('3×10 s')]);
  ok('repsOf / jambe',repsOf('3×10 / jambe')===10);ok('setsOf 1 tour',setsOf('1 tour')===1);
  // 2. Fréquence
  ok('4/sem : A B C D',daysOf(0).join()==='A,B,C,D'&&daysOf(3).join()==='A,B,C,T',[daysOf(0),daysOf(3)]);
  S.prefs.freq=3;ok('3/sem',daysOf(0).join()==='A,B,C'&&daysOf(3).join()==='A,B,T');
  S.prefs.freq=5;ok('5/sem',daysOf(0).join()==='A,B,E,C,D'&&daysOf(3).length===5&&daysOf(3)[4]==='T');
  S.prefs.freq=4;
  // 3. Durées
  const D=[];for(let w=0;w<4;w++)for(const d of ['A','B','C','D','E'])D.push(sessMin(w,d));
  ok('séances ≤ 90 min',D.every(m=>m<=90),D);
  const P={};for(const d of ['A','B','C','D','E']){P[d]=[90,75,60].map(m=>{const p=planOf(1,d,m<90?m:0),[,t]=sessCount(1,d),k=p.items.reduce((a,x)=>a+x.n,0);return m+':'+p.est+'min '+k+'/'+t+(canValidate(k,t)?' ok':' court')})}
  ok('plans S2 (info)',true,P);
  ok('1 h 15 tient en 75 min',['A','B','C','D','E'].every(d=>planOf(1,d,75).est<=75),P);
  ok('1 h tient en 60 min',['A','B','C','D','E'].every(d=>planOf(1,d,60).est<=60),P);
  ok('jamais coupés : levers + lesté',['A','B','C','D','E'].every(d=>{const ids=planOf(1,d,60).items.map(x=>x.it.id);return ids.includes('w1')&&(ids.includes('fl1')||ids.includes('bl1')||ids.includes('c1')||ids.includes('d1')||ids.includes('e1'))}));
  // 4. Charges
  ok('pas de 1RM : charge à trouver',loadTxt(loadFor(DAYS.A.secs[2].items[0],0,'0-A'))==='charge à trouver');
  S.e1.wpu={v:98,date:new Date().toISOString(),kg:20,reps:5};
  const a1=DAYS.A.secs[2].items[0];ok('a1 = tractions lestées',a1.id==='a1'&&a1.lift==='wpu');
  ok('S1 : 75 % de 98 − 64 = +10 kg',loadFor(a1,0,'0-A').kg===10,loadFor(a1,0,'0-A'));
  ok('S3 : 81 % → +15 kg',loadFor(a1,2,'2-A').kg===15,loadFor(a1,2,'2-A'));
  S.elbow['0-A']=4;ok('douleur 4 : −10 %',loadFor(a1,0,'0-A').kg===2.5&&loadFor(a1,0,'0-A').pain,loadFor(a1,0,'0-A'));delete S.elbow['0-A'];
  ok('e1 Epley',Math.abs(e1Of(20,5)-98)<0.01&&e1Of(10,1)===74,[e1Of(20,5),e1Of(10,1)]);
  // 5. Écrans
  ['today','prog','stats'].forEach(t=>{ui.tab=t;ui.detail=null;render(1);ok('rendu '+t,document.getElementById('view').innerHTML.length>500)});
  for(const d of ['A','B','C','D','E']){ui.detail={w:0,d};render();ok('détail '+d,document.getElementById('view').innerHTML.includes('Commencer la séance'))}
  ui.detail={w:3,d:'T'};render();ok('détail tests',document.getElementById('view').innerHTML.includes('Les tests'));
  ui.detail={w:0,d:'A'};render();ok('détail A : charge affichée',document.getElementById('view').innerHTML.includes('5×5 · +10 kg'));
  ui.detail=null;
  // 6. Séance A : tenue FL puis série lestée
  openWorkout(0,'A',0);
  ok('vidéo absente : recherche YouTube',$('#woVid').innerHTML.includes('Voir le mouvement sur YouTube'));
  const fi=W.items.findIndex(x=>x.it.id==='fl1');woGo(fi);
  ok('FL : vidéo vérifiée',$('#woVid').innerHTML.includes('f95deIjY0UU'));
  ok('FL : nom avec variante',$('#woBody').innerHTML.includes('Front lever tuck · tenues'));
  hvState().end=0;woMain();ok('FL : chrono prêt',!!H&&H.phase==='ready'&&H.bk==='fl0',H&&H.bk);
  ACT.hReady();H.phase='hold';H.t0=Date.now()-9000;hStop();ok('FL : tenue propre ?',!!HR);
  ACT.hAdj({dataset:{d:'-1'}});ACT.hOk();ok('FL : record fl0 = 8 s',S.best.fl0&&S.best.fl0.v===8,S.best.fl0);
  ok('FL : série cochée',!!S.checks['0-A-fl1-0']);
  endRest();
  const ai=W.items.findIndex(x=>x.it.id==='a1');woGo(ai);
  ok('A1 : chips charge + approche',$('#woBody').innerHTML.includes('+10 kg')&&$('#woBody').innerHTML.includes('Approche'),$('#woBody').querySelector('.chips').textContent);
  hvState().end=0;woMain();ok('A1 : Go lancé',hvState().go==='a1');
  woMain();ok('A1 : feuille de charge',!!$('#sheet')&&$('#sheet').innerHTML.includes('Série 1/5 faite')&&LF&&LF.kg===10&&LF.reps===5,LF);
  ACT.lfAdj({dataset:{k:'kg',d:'2.5'}});ACT.lfAdj({dataset:{k:'reps',d:'1'}});ok('A1 : +12,5 × 6',LF.kg===12.5&&LF.reps===6,LF);LF.kg=20;
  ACT.lfOk();ok('A1 : série enregistrée',S.lifts.length===1&&S.lifts[0].kg===20&&S.checks['0-A-a1-0'],S.lifts);
  ok('A1 : 1RM monté',Math.abs(S.e1.wpu.v-Math.round((64+20)*1.2*10)/10)<.01,S.e1.wpu);
  ok('A1 : record dans la séance',S.active.rec.some(r=>r.u==='kg'),S.active.rec);
  ok('A1 : note auto',(S.notes['0-A-a1']||'').includes('+20×6'),S.notes['0-A-a1']);
  endRest();
  // 7. Fin de séance
  sessItems(0,'A').forEach(x=>{for(let j=0;j<x.n;j++)S.checks[ck(0,'A',x.it.id,j)]=true});
  woFinish();ok('fin : log avec bloc',S.log.length===1&&S.log[0].b===1&&S.done['0-A'],S.log);
  ok('fin : écran',!!$('#fin')&&$('#fin').innerHTML.includes('/4</b>')&&$('#fin').innerHTML.includes('kg</b>'));
  ACT.finOk();ok('prochaine = B',nextSession().d==='B');
  // 8. Variante suivante
  S.best.fl0={v:16,date:new Date().toISOString()};ui.tab='today';render();ok('bannière variante',document.getElementById('view').innerHTML.includes('Tu peux passer en advanced tuck'));
  ACT.lv({dataset:{lv:'fl',v:'1'}});ok('FL → advanced tuck',S.lvl.fl===1&&DAYS.A.secs[1].items[0].n==='Front lever advanced tuck · tenues'&&bkOf(DAYS.A.secs[1].items[0])==='fl1');
  ACT.lv({dataset:{lv:'fl',v:'-1'}});ok('FL ← tuck',S.lvl.fl===0);
  // 9. Tests de fin de bloc
  closeSheet();openWorkout(3,'T',0);const xi=W.items.findIndex(x=>x.it.id==='x1');woGo(xi);
  ok('test FL : Go · max',$('#woFoot').innerHTML.includes('Go · max'));
  hvState().end=0;woMain();H.phase='hold';H.t0=Date.now()-12000;hStop();ACT.hOk();ok('test FL rempli',S.tests.flmax==='12',S.tests);
  const x3=W.items.findIndex(x=>x.it.id==='x3');woGo(x3);hvState().end=0;woMain();woMain();ok('test traction : charge visée',!!LF,LF);
  LF.kg=25;LF.reps=3;ACT.lfOk();ok('test traction rempli',S.tests.wpu==='+25 × 3',S.tests);
  closeWorkout();
  // 10. Nouveau bloc
  ACT.nbYes();ok('bloc 2',S.block===2&&!Object.keys(S.done).length&&DAYS.C.secs[1].items[0].lift==='wmu'&&DAYS.A.secs[2].items[0].rx[0]==='5×4');
  ok('records gardés',!!S.e1.wpu&&!!S.best.fl0);
  // 11. Export / import
  {const snap=JSON.stringify(S);openSettings();const ta=$('#backup');ta.value=snap.replace(/ /g,String.fromCharCode(10));ACT.imp();ok('import',$('#bkmsg').textContent==='Sauvegarde importée');closeSheet()}
  ok('réglages : poids',(()=>{openSettings();const h=$('#sheet').innerHTML;closeSheet();return h.includes('data-bw')})());
}catch(err){R.push('ERROR '+err.message+' '+err.stack)}
const pre=document.createElement('pre');pre.id='testout';pre.textContent=R.join('\n');document.body.appendChild(pre);
})();
</script>
"""
i = s.index('<script>')
j = s.rindex('</script>') + len('</script>')
s = s[:i] + pre + s[i:j] + post + s[j:]
open(out, 'w', encoding='utf-8').write(s)
print('ok')
