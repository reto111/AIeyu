// Runs against a disposable SQLite copy; never calls a model provider.
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.AIEYU_PLAYWRIGHT || 'playwright');
const root = path.resolve(__dirname, '..');
const out = path.join(root, 'data/processed/frontend_review');
fs.mkdirSync(out, {recursive:true});
const server = spawn('python', ['-X','utf8','-B','tests/vocabulary_preview_server.py'], {cwd:root, windowsHide:true, stdio:['pipe','pipe','inherit']});
let browser;
(async () => {
  const url = await new Promise((resolve,reject) => {
    let output=''; server.stdout.on('data', d=>{output+=d; if(output.includes('\n')) resolve(output.trim());});
    server.on('error',reject); server.on('exit',code=>reject(new Error(`server exited ${code}`)));
  });
  browser = await chromium.launch({channel:'msedge',headless:true});
  const page = await browser.newPage({viewport:{width:1440,height:1000}});
  const errors=[]; page.on('pageerror',e=>errors.push(e.message));
  await page.goto(url+'/register.html');
  await page.locator('[name="display_name"]').fill('界面验收同学'+Date.now());
  await page.locator('[name="student_year"]').selectOption('1');
  await page.locator('[name="password"]').fill('sample-password-123');
  await page.locator('[name="confirmation"]').fill('sample-password-123');
  await page.locator('#authSubmit').click(); await page.waitForURL('**/login.html**');
  await page.locator('[name="password"]').fill('sample-password-123');
  await page.locator('#authSubmit').click(); await page.waitForURL(url+'/');
  await page.locator('[data-view="practice"]').click();
  await page.locator('#typeControls input').first().waitFor();
  await page.screenshot({path:path.join(out,process.argv.includes('--before')?'before.png':'setup.png'),fullPage:true});
  if(process.argv.includes('--before')) return;
  await page.locator('#generateBtn').click();
  await page.locator('.question').first().waitFor();
  assert.equal(await page.locator('#practicePage').evaluate(e=>e.classList.contains('is-practicing')),true);
  const count=await page.locator('.question').count();
  assert.equal(await page.locator('#questionNav button').count(),count);
  await page.locator('.question').first().locator('input').first().check();
  assert.match(await page.locator('#quizProgressText').innerText(),new RegExp(`1/${count}`));
  await page.locator('#nextUnansweredBtn').click();
  assert.equal(await page.locator('.question').nth(1).evaluate(e=>e===document.activeElement),true);
  await page.locator('#practiceSettingsBtn').click();
  assert.equal(await page.locator('.practice-tools').isVisible(),true);
  await page.locator('#practiceSettingsBtn').click();
  for(const width of [1440,768,390,320]) {
    await page.setViewportSize({width,height:900});
    await page.locator('#questionNav button').first().click();
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true,`overflow ${width}`);
    await page.screenshot({path:path.join(out,`practice-${width}.png`)});
  }
  // Incomplete submission is caught locally, then a server error retains all choices.
  let submissions=0;
  await page.route('**/api/grade',route=>{submissions++; return route.fulfill({status:503,contentType:'application/json',body:JSON.stringify({error:'测试：暂时无法批改，请重试'})});});
  await page.locator('#quizForm button[type=submit]').click();
  assert.equal(submissions,0);
  assert.match(await page.locator('#answerHint').innerText(),/未作答/);
  for(const q of await page.locator('.question').all()) await q.locator('input').first().check();
  await page.locator('#quizForm button[type=submit]').click();
  await page.locator('#answerHint').filter({hasText:'测试：'}).waitFor();
  assert.equal(await page.locator('.question input:checked').count(),count);
  assert.equal(submissions,1);
  await page.unroute('**/api/grade');
  await page.route('**/api/grade',route=> {
    const answers=route.request().postDataJSON().answers;
    return route.fulfill({contentType:'application/json',body:JSON.stringify({
      accuracy:1, correct_count:answers.length, total_questions:answers.length,
      weakness:[], wrong_questions:[], explanation:null, explanation_error:'本地界面测试，不调用 AI',
      graded_questions:answers.map(a=>({...a,correct_answer:a.selected_answer,is_correct:true}))
    })});
  });
  await page.locator('#quizForm button[type=submit]').click();
  await page.locator('#answerHint').filter({hasText:'已批改'}).waitFor();
  assert.equal(await page.locator('.option.correct').count(),count);
  assert.match(await page.locator('#resultBox').innerText(),/100%/);
  // Reading groups remain complete and navigable; a new quiz resets the answer map.
  await page.locator('#practiceSettingsBtn').click();
  for(const input of await page.locator('#typeControls input').all()) await input.uncheck();
  await page.locator('#typeControls label').filter({hasText:'阅读'}).locator('input').check();
  await page.locator('#generateBtn').click();
  await page.locator('.passage').first().waitFor();
  assert.equal(await page.locator('#questionNav .answered').count(),0);
  assert.ok(await page.locator('.passage-body').first().innerText());
  await page.locator('[data-view="study"]').click();
  await page.setViewportSize({width:1440,height:1000});
  await page.screenshot({path:path.join(out,'study.png'),fullPage:true});
  await page.locator('[data-view="practice"]').click();
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.locator('#questionNav button').first().click();
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify({passed:true,widths:[1440,768,390,320],questions:count,scriptErrors:errors,grade:'mock success and failure; no provider calls'}));
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(async()=>{if(browser)await browser.close(); server.stdin.end('\n');});
