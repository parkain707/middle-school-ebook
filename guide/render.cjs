const { chromium } = require('playwright');
const path = require('node:path');
const fs = require('node:fs');
const { pathToFileURL } = require('node:url');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname,'..');
async function build() {
  const browser = await chromium.launch({executablePath: process.env.CHROME_PATH || undefined});
  try {
    const page=await browser.newPage({viewport:{width:1152,height:990},deviceScaleFactor:1.5});
    const errors=[];
    page.on('pageerror', e => errors.push(e.message));
    await page.goto(pathToFileURL(path.join(root,'index.html')).href);
    await page.emulateMedia({media:'print'});
    await page.evaluate(()=>document.fonts.ready);
    await page.locator('.reason').evaluate(el => el.open = true);
    const overflow=await page.locator('article').evaluateAll(articles=>articles.map(a=>[a.id,a.scrollHeight,a.scrollWidth,Math.round(a.lastElementChild.getBoundingClientRect().bottom-a.getBoundingClientRect().bottom)]).filter(([id,h,w,y])=>h>905||w>641||y>-15));
    console.log('overflow',overflow);
    await page.locator('#p1').screenshot({path:path.join(root,'cover.jpg'),quality:94});
    const pdf = await page.pdf({preferCSSPageSize:true,printBackground:true,outline:true,tagged:true});
    for(const name of ['ebook_final.pdf','꿈을_여는_공부의_새벽_완결본.pdf'])fs.writeFileSync(path.join(root,name),pdf);
    console.log('PDF',pdf.length);
    await page.emulateMedia({media:'screen'});
    for (const width of [1280,375,320]){
      await page.setViewportSize({width,height:860});
      await page.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
      console.log('layout',width,await page.evaluate(()=>[document.body.scrollWidth,...Array.from(document.querySelectorAll('article,details,.rail')).filter(a=>a.scrollWidth>a.clientWidth+1).map(a=>a.id)]));
      assert.equal(await page.evaluate(()=>document.body.scrollWidth),width);
    }
    const text = selector=>page.locator(selector).innerText();
    assert.match(await text('#grade'),/89 /);
    const numbers=page.locator('#scores input');
    await numbers.nth(0).fill('86');await numbers.nth(3).fill('86');await numbers.nth(6).fill('40');
    assert.match(await text('#grade'),/91.6/);
    await numbers.nth(8).fill('30');
    assert.match(await text('#grade'),/100%/);
    await numbers.nth(6).fill('-2');
    assert.match(await text('#grade'),/만점/);
    for(const [i,v] of ['0','1','1','0','1','0'].entries())await page.locator('#quiz select').nth(i).selectOption(v);
    await page.click('#quiz button');
    assert.equal((await text('#feedback')).match(/2\/2/g).length,3);
    await page.click('#done');
    await page.click('[aria-label="조건 추가"]');
    await page.reload();
    await page.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
    assert.match(await text('#tip'),/총 1건/);
    assert.match(await text('#count'),/1 \//);
    assert.ok(await page.locator('#day1 input').isChecked());
    await page.evaluate(()=>document.querySelectorAll('[data-day]:not(:checked)').forEach(c=>c.click()));
    assert.match(await text('#count'),/100%/);
    await page.locator('#day2 input').uncheck();
    assert.match(await text('#next'),/02일/);
    page.on('dialog',d=>d.accept());
    await page.click('#reset');
    assert.match(await text('#count'),/^0 /);
    await page.fill('#jump input','111');await page.click('#jump button');
    assert.ok(page.url().endsWith('#p111'));
    await page.evaluate(()=>Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>window.copied=t}}));
    await page.locator('.prompt button').first().click();
    assert.equal(await page.evaluate(()=>window.copied),await page.locator('.prompt span').first().innerText());
    await page.click('.launch a');
    assert.ok(page.url().endsWith('#p101'));
    await page.click('.subjects a[href="#p104"]');
    assert.ok(page.url().endsWith('#p104'));
    for (const index of [0,4]) {
      const card = page.locator('#p104 .practice').nth(index);
      await card.locator('button').click();
      assert.equal(await page.evaluate(()=>window.copied),await card.locator('p').innerText());
    }
    await page.click('#p104 .back');
    assert.ok(page.url().endsWith('#p101'));
    await page.click('#p101 a[href="#p102"]');
    for (const [i, feedback] of [/전체 인원/,/맞아!/,/먼저 12명/].entries()) {
      await page.locator('#judge button').nth(i).click();
      assert.match(await text('#judge output'), feedback);
    }
    await page.fill('#jump input','126');await page.click('#jump button');
    assert.ok(page.url().endsWith('#p126'));
    assert.deepEqual(errors,[]);
    assert.deepEqual(overflow,[]);
    console.log('OK');
  } finally { await browser.close(); }
}
build().catch(e=>{console.error(e);process.exitCode=1});
