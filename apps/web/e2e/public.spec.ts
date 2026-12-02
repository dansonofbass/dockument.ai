import {test,expect} from '@playwright/test';
test('public sample has no upload or private API traffic', async ({page}) => {
  test.skip(process.env.PUBLIC_SAMPLE_TEST !== '1', 'Requires the public sample build');
  const calls:string[]=[];
  const missingPayloads:string[]=[];
  page.on('response', response => {if(response.status()>=400 && response.url().includes('/__next.'))missingPayloads.push(response.url())});
  page.on('request', request => {if(request.url().includes('/api/v1/'))calls.push(request.url())});
  await page.goto('/documents');
  await expect(page.getByRole('heading',{name:'Process your own files locally.'})).toBeVisible();
  await expect(page.locator('input[type=file]')).toHaveCount(0);
  await page.getByRole('link',{name:'Set up the local workspace'}).click();
  await expect(page.getByRole('heading',{name:'Run locally.'})).toBeVisible();
  await page.goto('/playground');
  await expect(page.getByText('Source verified',{exact:true})).toBeVisible();
  expect(calls).toEqual([]);
  expect(missingPayloads).toEqual([]);
});
