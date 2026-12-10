const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1275,height:1650},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/plan_listo.html');await p.waitForTimeout(300);
await p.screenshot({path:__dirname+'/Tu_plan_esta_listo.png'});await b.close();})();
