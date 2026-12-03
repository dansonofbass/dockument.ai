import {test,expect} from '@playwright/test';
import path from 'node:path';
import {ownerLogin} from './support';

test('documented free filter and failed batch recovery preserve results',async({page})=>{
 const eligible={id:'qwen/qwen3.8-27b',eligible:true,contract_compatible:true,eligibility_label:'Documented free tier; account acknowledgement required',modalities:['text'],structured_output:false,context_length:131072,pricing_url:'https://console.groq.com/docs/rate-limits'};
 await page.route('**/public/providers/test',r=>r.fulfill({json:{authenticated:true,models:[eligible,{...eligible,id:'unknown-text',eligible:false,eligibility_label:'Unknown pricing'},{...eligible,id:'paid-text',eligible:false,eligibility_label:'Paid model blocked'},{...eligible,id:'audio-only',eligible:false,contract_compatible:false,modalities:['audio']}]}}));
 let calls=0;
 await page.route('**/public/extract',async route=>{calls++;if(calls===2){await route.fulfill({status:429,json:{detail:'Provider quota is exhausted. Completed results are preserved.'}});return;}const body=route.request().postDataJSON();await route.fulfill({json:{results:body.category_ids.map((id:string)=>({category:id,status:'not_found',values:[],source_verified:false,requires_review:true,method:'explicit-browser-mock'})),requests:1,seconds:0.1,usage:{total_tokens:10},requested_model:eligible.id,resolved_model:eligible.id}})});
 await page.goto('/documents');await page.getByRole('combobox',{name:'Provider',exact:true}).selectOption('groq');await page.getByLabel('Your API key',{exact:true}).fill('test-only-browser-key');await page.getByRole('button',{name:'Test connection and list models'}).click();
 await expect(page.getByRole('combobox',{name:'Exact model',exact:true})).toHaveValue(eligible.id);
 await page.getByLabel('Free models only',{exact:true}).uncheck();await expect(page.getByRole('option',{name:/Unknown pricing/})).toBeDisabled();await expect(page.getByRole('option',{name:/Paid model blocked/})).toBeDisabled();await expect(page.getByRole('option',{name:/audio-only/})).toHaveCount(0);await page.getByLabel('Free models only',{exact:true}).check();
 await page.locator('input[type=file]').setInputFiles(path.resolve('public/samples/contract.pdf'));await page.getByRole('button',{name:'Upload and read PDF text',exact:true}).click();await expect(page.getByRole('status')).toContainText('Native PDF text parsed');
 const category=page.getByRole('listbox',{name:'Official CUAD categories',exact:true});const ids=await category.locator('option').evaluateAll(options=>options.slice(0,9).map(o=>(o as HTMLOptionElement).value));await category.selectOption(ids);
 await page.getByRole('checkbox',{name:/I authorize sending/}).check();await page.getByRole('checkbox',{name:/I have checked my account/}).check();await page.getByRole('button',{name:'Extract selected categories',exact:true}).click();
 await expect(page.locator('p[role=alert]')).toContainText('quota is exhausted');await expect(page.getByRole('button',{name:'Extract selected categories',exact:true})).toBeEnabled();expect(calls).toBe(2);await expect(page.getByText('not_found · review required')).toHaveCount(8);
 await page.getByRole('button',{name:'Retry remaining categories'}).click();await expect(page.getByRole('status')).toContainText('Selected categories completed');await expect(page.getByText('not_found · review required')).toHaveCount(9);expect(calls).toBe(3);
});

test('hosted owner PDF checkpoints, review and export use durable real backend',async({page})=>{
 await ownerLogin(page);await page.goto('/admin/documents');
 const parsed=page.waitForResponse(r=>r.request().method()==='POST'&&r.url().endsWith('/admin/documents/parse'));
 await page.getByLabel('Private PDF',{exact:true}).setInputFiles(path.resolve('public/samples/contract.pdf'));await page.getByRole('button',{name:'Upload and read private PDF',exact:true}).click();const document=await(await parsed).json();
 const session=await(await page.request.get('/api/v1/auth/session')).json();const headers={Origin:process.env.PLAYWRIGHT_BASE_URL||'http://127.0.0.1:3000','X-CSRF-Token':session.csrf_token};
 const response=await page.request.post('/api/v1/admin/benchmarks',{headers,data:{name:'Private browser synthetic baseline',profile:'private',document_id:document.id,categories:['governing_law'],models:[{provider:'baseline',model:'deterministic-v1'}]}});expect(response.status()).toBe(200);const run=await response.json();
 expect((await page.request.post('/api/v1/admin/benchmarks/'+run.id+'/start',{headers})).status()).toBe(200);expect((await page.request.post('/api/v1/admin/benchmarks/'+run.id+'/step',{headers})).status()).toBe(200);
 await page.reload();await page.getByRole('button',{name:/Private browser synthetic baseline/}).first().click();await expect(page.locator('canvas[data-rendered="true"]')).toBeVisible();await page.getByRole('button',{name:'Add review',exact:true}).click();await page.getByLabel('Review note',{exact:true}).fill('Browser synthetic review');await page.getByRole('button',{name:'Append review',exact:true}).click();await expect(page.getByText(/Browser synthetic review/)).toBeVisible();
 const download=page.waitForEvent('download');await page.getByRole('button',{name:'Export CSV',exact:true}).click();expect((await download).suggestedFilename()).toBe('private-document-results.csv');
 await page.reload();await page.getByRole('button',{name:/Private browser synthetic baseline/}).first().click();await expect(page.getByText(/Browser synthetic review/)).toBeVisible();
});

for (const admissionCode of ['output_token_limit', 'provider_output_token_limit']) {
test(`output recovery ${admissionCode} preserves earlier results`, async ({page}) => {
 const model='qwen/qwen3.8-27b';
 await page.route('**/public/providers/test',r=>r.fulfill({json:{authenticated:true,models:[{id:model,eligible:true,contract_compatible:true,modalities:['text'],pricing_url:'https://console.groq.com/docs/rate-limits'}]}}));
 const sizes:number[]=[];
 await page.route('**/public/extract',async route=>{
  const body=route.request().postDataJSON();sizes.push(body.category_ids.length);
  expect(body.config.evidence_method).toBe('source_spans');expect(body.config.retrieval).toBe('hybrid');if(sizes.length>2&&admissionCode==='provider_output_token_limit')expect(body.config.output_tokens).toBe(1000);
  if(sizes.length===2){await route.fulfill({status:422,json:{detail:{message:'Output token limit',code:admissionCode,suggested_output_tokens:admissionCode==='provider_output_token_limit'?1000:undefined,generation_requests:1,usage:{total_tokens:20},seconds:0.2}}});return;}
  await route.fulfill({json:{results:body.category_ids.map((category:string)=>({category,status:'not_found',values:[],source_verified:false,requires_review:true,method:'explicit-browser-mock'})),requests:1,seconds:0.1,usage:{total_tokens:10},requested_model:model,resolved_model:model,configuration:body.config}});
 });
 await page.goto('/documents');await page.getByRole('combobox',{name:'Provider',exact:true}).selectOption('groq');await page.getByLabel('Your API key',{exact:true}).fill('test-only-key');await page.getByRole('button',{name:'Test connection and list models'}).click();await expect(page.getByRole('combobox',{name:'Exact model',exact:true})).toHaveValue(model);
 await page.locator('input[type=file]').setInputFiles(path.resolve('public/samples/contract.pdf'));await page.getByRole('button',{name:'Upload and read PDF text',exact:true}).click();await expect(page.getByRole('status')).toContainText('Native PDF text parsed');
 const categories=page.getByRole('listbox',{name:'Official CUAD categories',exact:true});const ids=await categories.locator('option').evaluateAll(options=>options.slice(0,17).map(o=>(o as HTMLOptionElement).value));await categories.selectOption(ids);await page.getByRole('checkbox',{name:/I authorize sending/}).check();await page.getByRole('checkbox',{name:/I have checked my account/}).check();await page.getByRole('button',{name:'Extract selected categories',exact:true}).click();await expect(page.locator('p[role=alert]')).toContainText('Output token limit');await expect(page.getByText('not_found · review required')).toHaveCount(8);
 await page.getByRole('button',{name:'Retry remaining categories'}).click();await expect(page.getByRole('status')).toContainText('Selected categories completed');await expect(page.getByText('not_found · review required')).toHaveCount(17);expect(sizes).toEqual([8,8,4,4,1]);
});

}
