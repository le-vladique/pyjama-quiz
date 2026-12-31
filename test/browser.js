// Plays the quiz in Chrome with a TV, a host phone and a player phone, and saves screenshots to test/shots.
// Needs: npm i playwright-core, and Chrome (path in CHROME if it is not found). Run: node test/browser.js
const {chromium}=require(process.env.PLAYWRIGHT||'playwright-core'),{spawn}=require('child_process'),fs=require('fs'),path=require('path'),os=require('os');
const D=fs.mkdtempSync(path.join(os.tmpdir(),'quiz-')),PORT=8132,B=`http://127.0.0.1:${PORT}`,SH=__dirname+'/shots/',sleep=ms=>new Promise(r=>setTimeout(r,ms)),bad=[],ok=(c,m)=>{if(!c)bad.push(m)};
fs.mkdirSync(SH,{recursive:true});let err='';
const srv=spawn(process.platform==='win32'?'py':'python3',['server.py'],{cwd:path.join(__dirname,'..'),env:{...process.env,QUIZ_DATA:D,QUIZ_PORT:PORT},stdio:['ignore','ignore','pipe']});srv.stderr.on('data',d=>err+=d);
const post=async(u,b)=>(await fetch(B+u,{method:'POST',body:JSON.stringify(b)})).json(),get=async(q='')=>(await fetch(B+'/api/state'+q)).json();
const done=c=>{clearTimeout(cap);srv.kill();console.log(bad.length?'PROBLEMS\n'+[...new Set(bad)].join('\n'):'ALL OK',err.slice(0,600));fs.rmSync(D,{recursive:true,force:true});process.exit(bad.length?1:c)},cap=setTimeout(()=>{bad.push('took over 3 minutes');done(1)},180000);
(async()=>{await sleep(900);const br=await chromium.launch({...(process.env.CHROME?{executablePath:process.env.CHROME}:{channel:'chrome'}),headless:true,args:['--mute-audio']});
 const watch=(p,n)=>{p.on('pageerror',e=>bad.push(n+' js: '+e.message));p.on('response',r=>{if(r.status()>=400&&!r.url().includes('favicon'))bad.push(n+' '+r.status()+' '+r.url())});return p};
 const phone=async n=>watch(await (await br.newContext({viewport:{width:390,height:760},deviceScaleFactor:2,isMobile:true,hasTouch:true})).newPage(),n);
 const tv=watch(await br.newPage({viewport:{width:1920,height:1080}}),'tv');await tv.goto(B+'/tv');await tv.click('#go');
 const s0=await get(),[me,...rest]=s0.names.filter(n=>n!==s0.hostname),pin=process.env.PIN||fs.readFileSync(__dirname+'/../questions.py','utf8').match(/^PIN = "(.*?)"/m)[1];
 const host=await phone('host'),pl=await phone('player');
 // Replies to requests sent before joining arrive late, as on busy Wi-Fi: the phone must stay logged in
 await host.route('**/api/state?t=',async r=>{const x=await r.fetch();await sleep(400);await r.fulfill({response:x}).catch(()=>{})});
 host.on('dialog',async d=>{await sleep(700);d.accept(pin)});await host.goto(B);await host.tap(`text=${s0.hostname} (host)`);await sleep(2000);ok(await host.locator('text=Host remote').count(),'host was thrown out after joining');
 await pl.goto(B);await pl.waitForSelector('.names');await pl.screenshot({path:SH+'phone-1-names.png'});await pl.tap(`.names button:text-is("${me}")`);await pl.waitForSelector('text=Hi '+me);
 const T={};for(const n of rest)T[n]=(await post('/api/join',{name:n})).t;
 const art=['🦊','🐸','🐼','🐙','🦄','🐨','🐵','🐯','🐰','🦉','🐶'],face=async i=>Buffer.from(await tv.evaluate(([e,i])=>{const c=document.createElement('canvas');c.width=c.height=480;const x=c.getContext('2d');x.fillStyle=`hsl(${i*47} 60% 60%)`;x.fillRect(0,0,480,480);x.font='300px serif';x.textAlign='center';x.fillText(e,240,350);return c.toDataURL('image/jpeg').split(',')[1]},[art[i%art.length],i]),'base64');
 for(let i=0;i<rest.length;i++)await fetch(B+'/api/photo?t='+T[rest[i]],{method:'POST',body:await face(i)});
 for(const [p,i] of [[pl,rest.length],[host,rest.length+1]])await p.setInputFiles('#cam',{name:'me.jpg',mimeType:'image/jpeg',buffer:await face(i)});
 await pl.waitForSelector("text=You're in");await sleep(1200);ok(Object.keys((await get()).faces).length===s0.names.length,'selfies missing');await tv.screenshot({path:SH+'tv-0-lobby.png'});await host.screenshot({path:SH+'phone-2-host.png'});
 const next=async()=>{await host.waitForSelector('#nx:not([disabled])');await host.tap('#nx')},fits=async w=>{const n=await tv.evaluate(()=>[...document.querySelectorAll('.o,.top,h1,.r,.c')].filter(e=>{const b=e.getBoundingClientRect();return b.bottom>innerHeight+2||b.right>innerWidth+20||b.top<-20}).length);ok(!n,w+': does not fit the screen')};
 await next();for(let q=0;q<s0.total;q++){const N=`tv-${q+1}`;await sleep(1000);await tv.screenshot({path:SH+N+'a-title.png'});await sleep(2000);await tv.screenshot({path:SH+N+'b-question.png'});
  const m=await tv.evaluate(()=>{const p=document.getElementById('vid')||(document.querySelector('.bars')?document.getElementById('aud'):null);return p&&{e:p.error&&p.error.code,t:p.currentTime}});ok(!m||(!m.e&&m.t>0),`question ${q+1}: clip does not play`);
  await next();await pl.waitForSelector('.opts button');await sleep(900);await tv.screenshot({path:SH+N+'c-answers.png'});await pl.screenshot({path:`${SH}phone-3-answers-${q+1}.png`});await fits('question '+(q+1));const n=(await get()).options.length;
  for(let i=0;i<rest.length;i++)await post('/api/answer',{t:T[rest[i]],q,c:(i+q)%n});await pl.tap(`.opts button >> nth=${(q+1)%n}`);
  await tv.waitForSelector('.note',{timeout:20000}).catch(()=>bad.push(`question ${q+1}: no answer shown`));await sleep(700);await tv.screenshot({path:SH+N+'d-reveal.png'});await fits('answer '+(q+1));await pl.waitForFunction(()=>s&&!s.wait);await sleep(400);if(!q)await pl.screenshot({path:SH+'phone-4-result.png'});
  await next();await sleep(300);if((await get()).stage==='s'){await sleep(4700);await fits('scoreboard');await tv.screenshot({path:SH+N+'e-scores.png'});await next();await sleep(300)}
 }
 ok((await get()).stage==='end','no podium');await sleep(12500);await fits('podium');await tv.screenshot({path:SH+'tv-end.png'});await pl.screenshot({path:SH+'phone-5-end.png'});
 await br.close()})().catch(e=>bad.push('crash '+e.message.slice(0,400))).finally(()=>done(0));
