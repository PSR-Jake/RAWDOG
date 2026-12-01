/* Run Chromium/Firefox/WebKit against the Git checkout served by the local preview. */
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const {createHash} = require('node:crypto');
const {spawn} = require('node:child_process');
const {once} = require('node:events');
const {chromium, firefox, webkit} = require(process.env.RAWDOG_PLAYWRIGHT || 'playwright');

const root = path.resolve(__dirname,'..');
const output = path.resolve(process.argv[2] || 'browser-acceptance');
const engines = (process.env.RAWDOG_BROWSERS || 'chromium,firefox,webkit').split(',');
const releaseURL='https://github.com/PSR-Jake/RAWDOG/releases/download/v1.1.0/RAWDOG-v1.1.0.zip';
const releaseArchive=process.env.RAWDOG_RELEASE_ARCHIVE;
const websiteFiles=['index.html','assets/app.js','assets/explorer.js','assets/style.css',
 'assets/catalog.json','assets/reference_links.json','assets/phase-d-v1/SHA256SUMS.txt'];
const settings = {
  chromium: {engine:chromium, exec:process.env.RAWDOG_CHROMIUM_EXECUTABLE},
  firefox: {engine:firefox, exec:process.env.RAWDOG_FIREFOX_EXECUTABLE},
  webkit: {engine:webkit, exec:process.env.RAWDOG_WEBKIT_EXECUTABLE},
};

async function startServer(){
  const server=spawn(process.env.PYTHON||'python3',['scripts/serve_preview.py','--port','0'],{cwd:root});
  server.stderr.on('data',()=>{}); // The acceptance output records only workflow results.
  const url=await Promise.race([
    once(server.stdout,'data').then(([line])=>line.toString().match(/http:\/\/127\.0\.0\.1:\d+\//)?.[0]),
    once(server,'exit').then(([status])=>{throw Error('Preview exited with '+status);}),
  ]);
  assert(url,'preview URL');
  return {url,server};
}

const actions = page => ({
  search:value=>page.locator('#scientific-search').fill(value),
  select:(name,value)=>page.locator('#explorer-'+name).selectOption(value),
  text:selector=>page.locator(selector).innerText(),
  tab:async name=>{
    await page.locator(`[data-explorer-mode="${name}"]`).click();
    const title={radio:'Radio Explorer',xray:'X-ray Explorer',systems:'System Explorer'}[name];
    await page.getByRole('heading',{name:title,exact:true}).waitFor();
    await page.locator('#scientific-search').waitFor();
  },
  advanced:async()=>{
    const group=page.locator('.scientific-advanced');
    if(await group.getAttribute('open')===null) await group.locator('summary').click();
  },
  source:async(name)=>{
    await page.locator('#scientific-table').getByRole('link',{name,exact:true}).first().press('Enter');
    await page.locator('#scientific-source').waitFor();
  },
  record:async(id,section)=>{
    await page.locator('#scientific-table').getByRole('link',{name:id,exact:true}).press('Enter');
    await page.locator('[id="'+section+'"][open]').waitFor();
  },
  close:()=>page.locator('#close').press('Enter'),
  keys:()=>page.locator('#scientific-table tbody tr').evaluateAll(rows=>rows.map(r=>r.dataset.rowKey)),
});

async function download(page, target, selector='#scientific-export'){
  const event=page.waitForEvent('download',{timeout:12000});
  await page.locator(selector).click();
  const file=await event;
  if(selector==='#scientific-export')assert.match(file.suggestedFilename(),/^RAWDOG-v1\.1\.0-filtered-/);
  await file.saveAs(target);
  assert.equal(await file.failure(),null);
  assert((await fs.stat(target)).size>0,`completed file ${target}`);
}

async function desktop(browser, url, directory){
  const properties={viewport:{width:1365,height:950},acceptDownloads:true};
  const page=await browser.newPage(properties);
  page.setDefaultTimeout(7000);
  const errors=[];
  page.on('pageerror',error=>errors.push(error.message));
  const {search,select,text,tab,advanced,source,record,close,keys}=actions(page);
  const count=()=>text('#scientific-count');
  const exports={};
  const save=async name=>{exports[name]=await keys();await download(page,path.join(directory,name+'.csv'));};
  const checks=[];
  await page.goto(url);
  await page.locator('#scientific-search').waitFor();
  assert.match(await count(),/^59 of 59 systems/);
  assert.equal(await text('.eyebrow'),'v1.1.0 · website web r27');
  assert.match(await text('#cite'),/Zhao, J\. \(2026\).*\(v1\.1\.0\)/);
  assert.match(await text('#cite'),/does not replace those original citations/);
  assert.equal(await page.locator('#release-archive').getAttribute('href'),releaseURL);
  for(const document of ['CITATION.cff','LICENSING.md','docs/RELEASE_1.1.0.md','docs/USER_GUIDE.md']){
    assert.equal((await page.request.get(url+document)).status(),200,document);
  }
  checks.push('final version, citation, local documentation and release asset URL');
  if(releaseArchive){
    const header={'content-disposition':'attachment; filename="RAWDOG-v1.1.0.zip"'};
    await page.route(releaseURL,route=>route.fulfill({path:releaseArchive,headers:header,contentType:'application/zip'}));
    const local=path.join(directory,'final-release.zip');
    await download(page,local,'#release-archive');
    assert.deepEqual(await fs.readFile(local),await fs.readFile(releaseArchive));
    checks.push('release link serves the exact ZIP when the staged asset is supplied locally');
  }
  for(const query of ['AR Sco','AR Scorpii','6050296829033196032',' gaia-dr3:6050296829033196032 ']){
    await search(query);
    assert.deepEqual(await keys(),['gaia-dr3:6050296829033196032'],query);
  }
  await search('ASKAP J1745−5051');
  assert.deepEqual(await keys(),['gaia-dr3:5946454415417964032']);
  await save('systems');
  await source('ASKAP J174508.9-505149');
  assert.equal(await text('.detail-version'),'v1.1.0 · web r27 · evidence v1.0.4');
  assert.match(await text('#scientific-distances + p'),/322 pc.*|Model-dependent SED/);
  for(const [query, canonical, evidence] of [
    ['ASKAP J1745−5051','ASKAP J174508.9-505149',/M04668/],
    ['GLEAM-X J0704−37','GLEAM-X J0704-37',/M04422[\s\S]*3010/],
    ['ILT J1101+5521','ILT J1101+5521',/M04296[\s\S]*333/],
    ['ASKAP J1448−6856','ASKAP J144834-685644',/1000|3000/],
    ['GPM J071507−114153','GPM J071507-114153',/M07324[\s\S]*M07325/],
  ]){
    if(await page.locator('#detail').getAttribute('open')!==null)await close();
    await search(query);await source(canonical);
    await page.getByText(/Alternative distance evidence \(\d+\)/).click();
    assert.match(await text('.science-distances'),evidence,query);
  }
  const permalink=page.url();
  await page.reload();
  await page.locator('#scientific-source').waitFor();
  assert.equal(page.url(),permalink);
  await close();
  checks.push('system aliases, exact Gaia IDs, five alternative distance disclosures, source permalink');
  for (const [name, expected] of [
    ['Her 1', /M02229[\s\S]*Posterior mode and 68% highest-density interval/],
    ['Hya 1', /M00940[\s\S]*r_est, r_lo, r_hi/],
    ['V1084 Her', /M04047[\s\S]*literature-quoted distance/],
  ]) {
    await search(name);await source(name);
    await page.getByText(/Alternative distance evidence \(\d+\)/).click();
    const alternatives=await text('.science-distances');
    assert.match(alternatives,expected);
    assert.doesNotMatch(alternatives,/M02230|M00857/);
    if (name==='Her 1') {
      const location=new URL(page.url());
      await page.goto(location.href+'&record=M02230');
      const prior=page.locator('#M02230[open]');
      await prior.waitFor();
      assert.match(await prior.locator('.help').innerText(),/Current interpretation.*661\.7973 pc.*r_len/);
    }
    if (name==='Hya 1') {
      const review=page.locator('#scientific-review');
      await review.locator('summary').first().click();
      await review.getByText('Implemented development corrections',{exact:true}).click();
      await review.getByText('M00857',{exact:true}).click();
      assert.match(await review.innerText(),/Excluded counterpart evidence/);
    }
    await close();
  }
  for (const selector of ['.sky-figure','.cmd-figure']) {
    await page.locator(selector).getByRole('link',{name:'Upstream credits and terms'}).waitFor();
    assert.match(await text(selector),/ESA Gaia.*DPAC/);
  }
  checks.push('DR2 mode intervals, excluded counterpart, prior-scale evidence permalink, literature quote, and Gaia figure credits');
  await search('RAWDOG deterministic empty result');
  await save('empty');
  assert.deepEqual(exports.empty,[]);
  await page.getByRole('button',{name:'Reset filters',exact:true}).click();
  await page.waitForFunction(()=>document.querySelectorAll('#scientific-table tbody tr').length===59);

  await tab('radio');
  assert.match(await count(),/^141 of 354/);
  assert.match(await text('#scientific-notes'),/reduces known repeated representations/);
  await page.locator('#selection-qualifiers summary').click();
  assert.match(await text('#selection-qualifiers'),/85 have unknown publication detection status/);
  await page.locator('#selection-qualifiers summary').click();
  assert.equal(await page.locator('#explorer-fmin').evaluate(el=>el.closest('fieldset')===el.form.elements.fmax.closest('fieldset')),true);
  const layout=await page.locator('#scientific-table').evaluate(el=>({
    table:el.scrollWidth,container:el.parentElement.clientWidth,
    overflowingHeaders:[...el.tHead.rows[0].cells].filter(th=>th.scrollWidth>th.clientWidth+2).map(th=>th.innerText)
  }));
  assert(layout.table<=layout.container+2 && layout.overflowingHeaders.length===0,JSON.stringify(layout));
  await page.locator('#explorer-title').scrollIntoViewIfNeeded();
  await page.screenshot({path:path.join(directory,'radio-explorer.jpg'),type:'jpeg',quality:87,animations:'disabled'});
  await select('emission','continuum');
  await page.locator('#explorer-fmin').fill('1');await page.locator('#explorer-fmax').fill('10');
  await advanced();await select('observable','flux_density');
  await save('radio');
  assert.equal(exports.radio.length,41);
  await tab('systems');await tab('radio');assert.deepEqual(await keys(),exports.radio);
  await page.getByRole('button',{name:'Reset filters',exact:true}).click();
  await page.waitForFunction(()=>document.querySelectorAll('#scientific-table tbody tr').length===141);

  await select('selection','all');await search('R0081');
  await page.locator('#explorer-fmin').fill('1.45');await page.locator('#explorer-fmax').fill('1.46');
  assert.equal((await keys()).length,0);
  await select('frequencyMode','band');
  assert.deepEqual(await keys(),['RAD:R0081']);
  assert.match(await text('#scientific-table tbody'),/Derived nominal endpoints/);
  assert.match(await text('#scientific-table tbody'),/Publication · Unknown[\s\S]*RAWDOG · Reported detection/);
  await page.locator('#explorer-fmin').fill('');await page.locator('#explorer-fmax').fill('');
  await select('frequencyMode','reference');
  await record('R0081','science-radio-R0081');
  assert.match(await text('#science-radio-R0081'),/1\.365 GHz/);
  assert.match(await text('#science-radio-R0081'),/µJy beam⁻¹/);
  const radioInput=page.locator('#science-radio-R0081 p').filter({hasText:'Radio measurement references'});
  const distanceInput=page.locator('#science-radio-R0081 p').filter({hasText:'Preferred distance'});
  assert.match(await radioInput.getByRole('link',{name:'Rose+26',exact:true}).getAttribute('href'),/^https:/);
  assert.match(await distanceInput.getByRole('link',{name:'Knigge+26',exact:true}).getAttribute('href'),/^https:/);
  checks.push('separate original flux and adopted-distance references in the derived radio record');
  await page.locator('#science-radio-R0081 [data-measurement="M04669"]').click();
  await page.locator('#M04669[open]').waitFor();
  await close();
  await record('R0081','science-radio-R0081');
  await page.locator('#science-radio-R0081 [data-jump-target="observation-R0081"]').click();
  await page.locator('#observation-R0081').waitFor();
  await close();
  await record('R0081','science-radio-R0081');
  await page.locator('#science-radio-R0081 [data-measurement="M04740"]').click();
  await page.locator('#M04740[open]').waitFor();
  assert.match(await text('#M04740'),/Rose\+26/);
  await close();

  await search('GPM J071507−114153');await select('emission','maximum_pulse');
  assert.equal((await keys()).length,4);
  assert(await page.locator('#scientific-table tbody tr').evaluateAll(rows=>rows.every(r=>
    r.cells[5].textContent==='—' && r.cells[6].textContent==='—' && r.cells[7].textContent!=='—')));
  await select('emission','burst');await search('ASKAP J1448−6856');assert((await keys()).length>0);
  assert(await page.locator('#scientific-table tbody tr').evaluateAll(rows=>rows.every(r=>r.cells[5].textContent==='—')));
  await select('emission','pulse');await search('ILT J1101');assert((await keys()).includes('RAD:R0078:pulse7'));
  await select('emission','');await search('');await select('publication','detection');
  assert((await keys()).length>0);
  await select('publication','unknown');assert((await keys()).includes('RAD:R0081'));
  await select('publication','');await select('censor','upper_limit');await search('M06021');
  assert.deepEqual(await keys(),['RAD:M06021']);
  assert.match(await text('#scientific-table tbody'),/Upper limit[\s\S]*</);
  await search('M04481');await select('frequencyMode','unknownReference');assert.deepEqual(await keys(),['RAD:M04481']);
  checks.push('radio frequencies, scopes, status, luminosity separation, publication versus classification, provenance and record links');

  await select('view','polarization');await page.locator('#explorer-observable').waitFor();
  assert.match(await count(),/^628 of 628/);
  await search('ASKAP J1448−6856');
  await save('polarization');
  assert(exports.polarization.length>0);
  await tab('xray');
  await search('YZ Cnc');await save('xray');
  assert.deepEqual(exports.xray,['M06052','M06053','M06054']);
  assert.match(await text('#scientific-table tbody'),/M06053[\s\S]*Existing evaluation retained/);
  await search('AE Aqr');assert.match(await text('#scientific-table tbody'),/M03056[\s\S]*5\.866[\s\S]*M03061[\s\S]*6\.779/);
  await search('M04490');
  assert(await page.locator('#scientific-table tbody tr').evaluate(r=>r.cells[1].textContent.startsWith('<')&&r.cells[2].textContent.startsWith('<')));
  await search('M04492');assert.match(await text('#scientific-table tbody'),/Existing evaluation retained/);
  await select('view','xray-direct');await page.locator('#explorer-absorption').waitFor();
  await select('absorption','unabsorbed');await search('M04778');await save('direct');
  assert.deepEqual(exports.direct,['XFLUX:M04778']);
  await record('M04778','science-direct-M04778');
  assert.match(await text('#science-direct-M04778'),/0\.5–10 keV · unabsorbed/);
  assert.match(await text('#science-direct-M04778'),/shares observing context XOBS:M04779/);
  assert.match(await text('#science-direct-M04778'),/Model flux \(erg cm⁻² s⁻¹\)/);
  const recordPermalink=page.url();
  await page.reload();
  await page.locator('#science-direct-M04778[open]').waitFor();
  assert.equal(page.url(),recordPermalink);
  await page.locator('#detail').screenshot({path:path.join(directory,'xray-direct.jpg'),type:'jpeg',quality:88});
  await close();
  checks.push('X-ray values, limits, route-specific absorption, shared context, record reload and exact desktop exports');

  await tab('systems');await search('AR Scorpii');
  await page.locator('#plot-filter').check();
  assert.match(await text('#sky-count'),/^1 plotted \/ 59/);
  assert.match(await text('#cmd-count'),/^1 plotted \/ 56/);
  for(const [id,n] of [['sky',2],['cmd',1]]){
    const markers=await page.locator('#'+id).evaluate(object=>{
      const points=[...object.contentDocument.querySelectorAll('[id^="point-"][data-source="gaia-dr3:6050296829033196032"]')];
      points[0].dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true}));
      return points.length;
    });
    assert.equal(markers,n);
    await page.locator('#scientific-source').waitFor();
    assert.equal(await text('#scientific-source'),'AR Sco');
    await close();
  }
  await download(page,path.join(directory,'historical.zip'),'#downloads a.archive');
  await page.goto(url+'?catalog=v1.0.4#catalog');
  await page.locator('#systems tbody tr').first().waitFor();
  assert.match(await text('.eyebrow'),/Historical v1.0.4 · web r26/);
  assert.equal(await page.locator('#systems tbody tr').count(),59);
  await page.goto(url+'?phase-b=1#catalog');
  await page.locator('#systems tbody tr').first().waitFor();
  assert.match(await text('.detail-version'),/Phase B preview/);
  assert.deepEqual(errors,[]);
  checks.push('frozen archive, sky map, CMD, and historical website modes');
  await page.close();
  return {checks, exports, viewport:properties.viewport, radioLayout:layout};
}

async function narrow(browser,url,directory){
  const viewport={width:390,height:844};
  const page=await browser.newPage({viewport,acceptDownloads:true});
  page.setDefaultTimeout(7000);
  const {search,select,record,close,keys}=actions(page);
  await page.goto(url+'#radio-explorer');
  await page.locator('#explorer-selection').waitFor();
  await select('selection','all');await search('R0088');
  const matched=await keys();
  assert.deepEqual(matched,['RAD:R0088']);
  const dimensions=await page.locator('#scientific-table').evaluate(el=>({
    top:window===window.top, width:innerWidth, page:document.documentElement.scrollWidth,
    container:el.parentElement.clientWidth,table:el.parentElement.scrollWidth
  }));
  assert(dimensions.top && dimensions.width===390 && dimensions.page===390 && dimensions.table>dimensions.container,
    JSON.stringify(dimensions));
  await page.locator('#catalog .table-scroll').focus();
  await page.keyboard.press('ArrowRight');
  await page.waitForFunction(()=>document.querySelector('#catalog .table-scroll').scrollLeft>0);
  await download(page,path.join(directory,'narrow.csv'));
  await record('R0088','science-radio-R0088');
  await page.locator('#detail').screenshot({path:path.join(directory,'narrow-radio.jpg'),type:'jpeg',quality:88});
  await close();
  await page.locator('#scientific-table').getByRole('link',{name:'R0088',exact:true}).focus();
  await page.keyboard.press('Enter');
  await page.locator('#science-radio-R0088[open]').waitFor();
  await page.keyboard.press('Escape');
  await page.locator('#detail').waitFor({state:'hidden'});
  await page.close();
  return {viewport,dimensions,exports:{narrow:matched}};
}

(async()=>{
 const {url,server}=await startServer();
 const results={node:process.version,playwright:require(path.join(
   path.dirname(require.resolve(process.env.RAWDOG_PLAYWRIGHT||'playwright')),'package.json')).version,engines:{}};
 results.website_source_sha256=Object.fromEntries(await Promise.all(websiteFiles.map(async file=>[file,
   createHash('sha256').update(await fs.readFile(path.join(root,file))).digest('hex')])));
 try{
   for(const name of engines){
     const {engine,exec}=settings[name];
     const directory=path.join(output,name);
     await fs.mkdir(directory,{recursive:true});
     let instance;
     try{
       instance=await engine.launch({headless:true, ...(exec?{executablePath:exec}:{}),
           ...(name==='chromium'&&exec?{args:['--disable-dev-shm-usage','--no-sandbox','--disable-gpu']}:{})});
     }catch(error){
       results.engines[name]={status:'unavailable',reason:error.message.split('\n').slice(0,5).join('\n')};
       continue;
     }
     try{
       const desktopResult=await desktop(instance,url,directory);
       const narrowResult=await narrow(instance,url,directory);
       results.engines[name]={status:'passed',version:instance.version(),desktop:desktopResult,narrow:narrowResult};
     }catch(error){
       results.engines[name]={status:'failed',version:instance.version(),reason:error.stack};
     }finally{await instance.close();}
   }
 }finally{server.kill();}
 await fs.mkdir(output,{recursive:true});
 await fs.writeFile(path.join(output,'browser-results.json'),JSON.stringify(results,null,2)+'\n');
 for(const [engine,result] of Object.entries(results.engines))console.log(engine,result.status,result.version||'',result.reason||'');
 const outcomes=Object.values(results.engines);
 if((engines.includes('chromium')&&results.engines.chromium?.status!=='passed')||
     !outcomes.some(r=>r.status==='passed')||outcomes.some(r=>r.status==='failed'))process.exitCode=1;
})().catch(error=>{console.error(error);process.exitCode=1;});
