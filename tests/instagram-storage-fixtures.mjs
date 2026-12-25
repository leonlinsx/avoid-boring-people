// Real storage helper with disposable keys and mocked provider I/O only.
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import vm from 'node:vm';
import {gunzipSync} from 'node:zlib';

const sourceUrl = new URL('../scripts/instagram_growth/autonomy/storage.mjs', import.meta.url);
const source = await fs.readFile(sourceUrl, 'utf8');
const host = 'kveensoemz2j3t8d.public.blob.vercel-storage.com';
const stable = value => JSON.stringify(value, (_key, item) => item && typeof item === 'object' && !Array.isArray(item) ? Object.fromEntries(Object.keys(item).sort().map(key => [key, item[key]])) : item);
const sha = bytes => crypto.createHash('sha256').update(bytes).digest('hex');

async function scenario(name, supplied) {
  const root = await fs.mkdtemp(path.join(os.tmpdir(), 'abp-storage-fixture-'));
  try {
    const privateKey = supplied ? crypto.createPrivateKey(await fs.readFile(supplied.private_key_path)) : crypto.generateKeyPairSync('ed25519').privateKey;
    const publicKey = crypto.createPublicKey(privateKey);
    const keyPath = path.join(root, 'key');
    await fs.writeFile(keyPath, privateKey.export({type:'pkcs8',format:'pem'}), {mode:0o600});
    const sign = body => ({...body,auto_signature:crypto.sign(null,Buffer.from(stable(body)),privateKey).toString('base64')});
    const media = supplied ? Buffer.from(supplied.media_base64,'base64') : Buffer.from('disposable fixture, not a real Reel');
    const m = supplied ? JSON.parse(supplied.manifest_json) : {artifact_type:'abp_auto_manifest_v1',account:'avoidboringpeople',review_status:'AUTO_ADMITTED',trial:false,concept_id:'fixture-only',video_sha256:sha(media),video_url:`https://${host}/instagram/reels/auto/fixture-only/${sha(media)}.mp4`};
    const input = path.join(root,'input.json'), video = path.join(root,'video.mp4'), config = path.join(root,'config.json');
    await fs.writeFile(video,media);
    await fs.writeFile(config,JSON.stringify({root,signing_key:keyPath,vercel_cli:'fixture-vercel'}));
    const signed = supplied ? m : sign(m);
    if(name==='forged')signed.auto_signature=Buffer.alloc(64).toString('base64');
    await fs.writeFile(input,JSON.stringify({manifest:signed,local_video:video,factory:{status:'healthy'},
      signing_payload:supplied?.signing_payload??stable(m),manifest_json:supplied?.manifest_json??stable(signed)}));
    if(['budget','invalid_budget'].includes(name))await fs.writeFile(path.join(root,`usage-${new Date().toISOString().slice(0,7)}.json`),JSON.stringify({bytes_reserved:name==='invalid_budget'?-1:0,operations_reserved:900}));
    if(name==='byte_budget')await fs.writeFile(path.join(root,`usage-${new Date().toISOString().slice(0,7)}.json`),JSON.stringify({bytes_reserved:256*1024*1024-1,operations_reserved:0}));
    if(name==='recovery_budget')await fs.writeFile(path.join(root,`usage-${new Date().toISOString().slice(0,7)}.json`),JSON.stringify({bytes_reserved:0,operations_reserved:888}));
    const objects = new Map(), puts = [], lines = [];
    const feedUrl = `https://${host}/instagram/reels/auto/feed.json`;
    let requests=0;
    const heartbeat=name.startsWith('heartbeat');
    const pacing=['grant','rollover','daily','bank','retry','december_closed'].includes(name);
    const recovery=heartbeat||pacing||['stale_feed','checkpoint','stale_checkpoint','checkpoint_tamper','registry_forged','registry_hash','registry_duplicate','registry_overflow'].includes(name);
    const prior=[];
    if(recovery){
      for(const id of ['earlier-one','earlier-two']){
        const envelope=sign({...m,concept_id:id,video_sha256:sha(id),video_url:`https://${host}/instagram/reels/auto/${id}/${sha(id)}.mp4`});
        if(name==='registry_forged'&&id==='earlier-two')envelope.auto_signature=Buffer.alloc(64).toString('base64');
        if(name==='registry_duplicate')envelope.concept_id='earlier-one';
        const bytes=Buffer.from(stable(envelope)),hash=sha(bytes),url=`https://${host}/instagram/reels/auto/manifests/${hash}.json`;
        objects.set(url,{data:name==='registry_hash'&&id==='earlier-two'?Buffer.from('changed'):bytes,etag:hash});
        prior.push({concept_id:envelope.concept_id,url,sha256:hash});
      }
      const feed=sign({artifact_type:'abp_auto_feed_v1',account:'avoidboringpeople',items:prior});
      objects.set(feedUrl,{data:Buffer.from(stable(feed)),etag:'current'});
      if(['checkpoint','stale_checkpoint','checkpoint_tamper'].includes(name)){
        if(name==='checkpoint_tamper')feed.auto_signature=Buffer.alloc(64).toString('base64');
        if(name==='checkpoint_tamper')objects.set(feedUrl,{data:Buffer.from(stable(feed)),etag:'current'});
        await fs.writeFile(path.join(root,`usage-${new Date().toISOString().slice(0,7)}.json`),JSON.stringify({bytes_reserved:0,operations_reserved:0,feed_snapshot:{etag:name==='stale_checkpoint'?'older':'current',feed}}));
        if(name==='checkpoint')objects.set(`https://${host}/instagram/reels/auto/registry-bootstrap-v1.json`,{data:Buffer.from(stable(sign({artifact_type:'abp_registry_bootstrap_v1',account:'avoidboringpeople',items:prior}))),etag:'bootstrap'});
      }
    }
    const usagePath=path.join(root,`usage-${new Date().toISOString().slice(0,7)}.json`);
    if(heartbeat){
      const feed=sign({artifact_type:'abp_auto_feed_v1',account:'avoidboringpeople',items:prior,
        generated_at:new Date(Date.now()-(name==='heartbeat_recent'?1:9)*86400000).toISOString(),factory:{status:'healthy'}});
      objects.set(feedUrl,{data:Buffer.from(stable(feed)),etag:'current'});
      if(name==='heartbeat_forged')feed.auto_signature=Buffer.alloc(64).toString('base64');
      await fs.writeFile(usagePath,JSON.stringify({bytes_reserved:123,operations_reserved:name==='heartbeat_exhausted'?896:895,
        feed_snapshot:{etag:name==='heartbeat_changed'?'older':'current',feed}}));
    }
    const date=name==='grant'||name==='december_closed'?'2026-12-25':'2027-01-01';
    const clock=Date.parse(date+'T05:30:00Z');
    class Clock extends Date {
      constructor(...args){super(...(args.length?args:[clock]));}
      static now(){return clock;}
    }
    if(pacing){
      const feed=sign({artifact_type:'abp_auto_feed_v1',account:'avoidboringpeople',items:prior,
        generated_at:new Date(clock-86400000).toISOString(),factory:{status:'healthy'}});
      const checkpoint={etag:'current',feed};
      const grant={account:'avoidboringpeople',month:'2026-12',operations:112};
      if(name!=='december_closed')await fs.writeFile(path.join(root,'operation-grant-2026-12.json'),JSON.stringify(grant));
      await fs.writeFile(path.join(root,'usage-2026-12.json'),JSON.stringify({
        operations_reserved:name==='rollover'?1012:900,bytes_reserved:1254,feed_snapshot:checkpoint}));
      if(['daily','bank','retry'].includes(name))await fs.writeFile(path.join(root,'usage-2027-01.json'),JSON.stringify({
        operations_reserved:name==='retry'?0:16,bytes_reserved:0,feed_snapshot:checkpoint,
        last_attempt_day:name==='daily'?date:undefined,attempts:name==='retry'?{'fixture-only':2}:{}}));
    }
    if(name==='bytes')objects.set(m.video_url,{data:Buffer.from('changed'),etag:'video'});
    if(['cas','weak_etag'].includes(name))objects.set(feedUrl,{data:Buffer.from(stable(sign({artifact_type:'abp_auto_feed_v1',account:'avoidboringpeople',items:[]}))),etag:'"old"'});
    class BlobNotFoundError extends Error {}
    const command=name==='retry'||name==='scheduled'?'scheduled-upload':heartbeat||pacing?'capacity':'upload';
    const context = vm.createContext({Buffer,URL,Date:pacing?Clock:Date,console:{log:line=>lines.push(line)},
      process:{argv:['node','storage',command,input],env:{ABP_AUTO_CONFIG:config}},
      fetch:async(url,options)=>{
        requests++;assert.equal(options.redirect,'error');
        const u=new URL(url);u.search='';
        if(u.hostname==='api.github.com'){
          assert.equal(options.headers.Accept,'application/vnd.github.raw+json');
          const data=Buffer.from(JSON.stringify({account:'avoidboringpeople',receipts:{}}));
          return {ok:true,body:{async *[Symbol.asyncIterator](){yield data;}}};
        }
        assert.equal(u.hostname,host);
        if(u.href===feedUrl)assert.equal(name,'stale_feed','Mutable public CDN reads must never supply a feed write base');
        // HEAD sees both earlier entries, but the CDN still has only the first.
        const row=u.href===feedUrl?{data:Buffer.from(stable(sign({artifact_type:'abp_auto_feed_v1',account:'avoidboringpeople',items:prior.slice(0,1)})))}:objects.get(u.href);
        return {status:row?200:404,ok:!!row,body:{async *[Symbol.asyncIterator](){yield row.data;}},arrayBuffer:async()=>row.data,json:async()=>JSON.parse(row.data.toString())};
      }});
    const modules={
      'node:fs/promises':{default:{...fs,
        readFile:async(p,...args)=>String(p).endsWith('/public-key.pem')?publicKey.export({type:'spki',format:'pem'}):fs.readFile(p,...args),
        rename:async(from,to)=>{if(name==='checkpoint_crash'&&JSON.parse(await fs.readFile(from,'utf8')).feed_snapshot)throw Error('fixture crash after feed commit');return fs.rename(from,to);}}},
      'node:path':{default:path},'node:crypto':{default:crypto},
      'node:zlib':{gunzipSync},
      'node:child_process':{execFileSync:(_cmd,args)=>{
        requests++;
        return Buffer.from(JSON.stringify(args[1].startsWith('/v2/teams/')
          ?{id:'team_cilwkczruho74HBIaE1IlQIt',billing:{plan:name==='paid'?'pro':'hobby',status:'active'}}
          :{id:'store_kvEENsOeMZ2J3t8D',ownerId:'team_cilwkczruho74HBIaE1IlQIt',access:'public',status:'available',usageQuotaExceeded:name==='quota',size:name==='metadata_headroom'?750*1024*1024-media.length-1:10,count:1}));
      }},
      '@vercel/oidc':{getVercelOidcToken:async()=>'disposable-fixture-token'},
      '@vercel/blob':{
        list:async options=>{
          if(options.prefix==='instagram/reels/auto/pending/')return {hasMore:false,blobs:[...objects].filter(([url])=>url.includes('/pending/')).map(([url,row])=>({url,pathname:new URL(url).pathname.slice(1),size:row.data.length}))};
          assert.notEqual(name,'recovery_budget','Registry read must reserve its allowance first');
          assert.notEqual(name,'checkpoint','Matching signed checkpoint must avoid registry reads');
          assert.equal(options.prefix,'instagram/reels/auto/manifests/');assert.equal(options.limit,65);
          return {hasMore:name==='registry_overflow',blobs:[...objects].filter(([url])=>url.includes('/manifests/')).map(([url,row])=>({url,pathname:new URL(url).pathname.slice(1),size:row.data.length}))};
        },
        get:async(url,options)=>{
          assert.equal(options.useCache,false);
          if(name==='heartbeat'&&puts.length){
            // The public CDN may still serve the previous feed on its bare URL.
            if(url===feedUrl)return null;
            assert.equal(url,feedUrl+'?v='+sha(objects.get(feedUrl).data));
            url=feedUrl;
          }
          const row=objects.get(url);
          if(!row)return null;
          const weak=url===feedUrl&&(name==='weak_etag'||options.headers?.['accept-encoding']!=='identity');
          return {statusCode:200,blob:{etag:weak?'W/'+row.etag:row.etag,size:row.data.length},stream:{async *[Symbol.asyncIterator](){yield row.data;}}};
        },
        del:async()=>assert.fail('No archive: no index can be deleted'),
        head:async url=>{if(!objects.has(url))throw new BlobNotFoundError();return {etag:objects.get(url).etag};},
        put:async(pathname,bytes,options)=>{
          const url=`https://${host}/${pathname}`;puts.push({url,options});
          if(url===feedUrl&&objects.has(url))assert.equal(options.ifMatch,objects.get(url).etag);
          if(name==='cas'&&url===feedUrl)throw Error('fixture CAS conflict');
          if(objects.has(url))assert.notEqual(options.allowOverwrite,false);
          objects.set(url,{data:Buffer.from(bytes),etag:String(puts.length)});return {url,etag:String(puts.length)};
        }},
    };
    const module=new vm.SourceTextModule(source,{context,identifier:sourceUrl.href,initializeImportMeta:meta=>{meta.url=sourceUrl.href;}});
    await module.link(specifier=>{
      const exports=modules[specifier];assert.ok(exports,`Unexpected import ${specifier}`);
      return new vm.SyntheticModule(Object.keys(exports),function(){for(const [key,value]of Object.entries(exports))this.setExport(key,value);},{context});
    });
    if(name==='scheduled'){
      await module.evaluate();
      const ledger=JSON.parse(await fs.readFile(usagePath,'utf8'));
      assert.equal(ledger.last_attempt_day,new Date().toISOString().slice(0,10));
      assert.equal(ledger.operations_reserved,19);
      assert.deepEqual(ledger.attempts,{});
      assert.equal(JSON.parse(lines[0]).status,'AUTO_HOSTED');
      return;
    }
    if(pacing){
      if(name==='retry')await assert.rejects(module.evaluate(),/requires review/);
      else {
        await module.evaluate();
        const report=JSON.parse(lines[0]);
        assert.equal(report.uploads,['grant','rollover'].includes(name)?1:0);
        assert.equal(report.operation_limit,name==='grant'?1012:900);
        if(name==='rollover'){
          assert.equal(report.operations_reserved,0);
          assert.equal(report.generated_at,new Date(clock-86400000).toISOString());
        }
        if(name==='daily')assert.equal(report.reason,'daily_upload_reserved');
        if(name==='bank')assert.equal(report.reason,'daily_operation_budget');
      }
      assert.equal(puts.length,0);assert.equal(requests,0);
      return;
    }
    if(heartbeat){
      if(name==='heartbeat'||name==='heartbeat_recent'){
        await module.evaluate();
        const report=JSON.parse(lines[0]),ledger=JSON.parse(await fs.readFile(usagePath,'utf8'));
        assert.equal(report.uploads,0);
        assert.equal(puts.length,name==='heartbeat'?1:0);
        assert.equal(ledger.operations_reserved,name==='heartbeat'?900:895);
        assert.equal(ledger.bytes_reserved,123);
        const {auto_signature,...body}=JSON.parse(objects.get(feedUrl).data);
        assert.ok(crypto.verify(null,Buffer.from(stable(body)),publicKey,Buffer.from(auto_signature,'base64')));
        assert.deepEqual(body.items,prior);
        assert.equal(body.generated_at,report.generated_at);
        if(name==='heartbeat'){
          assert.equal(puts[0].options.ifMatch,'current');
          assert.equal(body.factory.pause_reason,'monthly_operation_budget');
          assert.equal(body.usage.operations_reserved,900);
          assert.ok(Date.now()-Date.parse(body.generated_at)<60000);
        }
      }else{
        await assert.rejects(module.evaluate(),{heartbeat_changed:/origin mismatch/,heartbeat_exhausted:/allowance circuit/,heartbeat_forged:/signature/}[name]);
        assert.equal(puts.length,0);
      }
      return;
    }
    if(['valid','stale_feed','checkpoint','stale_checkpoint'].includes(name)){
      await module.evaluate();const receipt=JSON.parse(lines[0]);
      assert.equal(receipt.status,'AUTO_HOSTED');
      const {auto_signature,...body}=JSON.parse(objects.get(feedUrl).data);
      assert.ok(crypto.verify(null,Buffer.from(stable(body)),publicKey,Buffer.from(auto_signature,'base64')));
      if(name==='valid')assert.ok(puts.every(row=>row.options.allowOverwrite===false));
      else assert.equal(puts.at(-1).options.ifMatch,'current');
      assert.equal(body.items.length,name==='valid'?1:3);
      assert.deepEqual(body.items.map(x=>x.concept_id).sort(),[...prior.map(x=>x.concept_id),m.concept_id].sort());
      assert.equal(receipt.usage.operations_reserved,name==='checkpoint'?16:name==='valid'?19:21);
      const bootstrapBytes=name==='checkpoint'?0:objects.get(`https://${host}/instagram/reels/auto/registry-bootstrap-v1.json`).data.length;
      assert.equal(receipt.usage.bytes_reserved,media.length+2*Buffer.byteLength(supplied?.manifest_json??stable(signed))+bootstrapBytes);
      const checkpoint=JSON.parse(await fs.readFile(path.join(root,`usage-${new Date().toISOString().slice(0,7)}.json`),'utf8')).feed_snapshot;
      assert.equal(checkpoint.etag,objects.get(feedUrl).etag);assert.deepEqual(checkpoint.feed,JSON.parse(objects.get(feedUrl).data));
      assert.equal(body.usage.feed_snapshot,undefined,'Do not recursively publish the local checkpoint');
      if(supplied?.output)await fs.writeFile(supplied.output,JSON.stringify({feed:objects.get(feedUrl).data.toString(),manifest:objects.get(body.items[0].url).data.toString()}));
    }else{
      const expected=name==='weak_etag'?/strong ETag/:name==='cas'?/fixture CAS conflict/:undefined;
      await assert.rejects(module.evaluate(),expected);assert.equal(lines.length,0);
      if(['forged','paid','quota','budget','invalid_budget','byte_budget','metadata_headroom','bytes'].includes(name))assert.equal(puts.length,0);
      else if(!['cas','checkpoint_crash'].includes(name))assert.ok(puts.every(row=>row.url!==feedUrl),`${name}: failure must preserve the previous feed`);
      if(name==='checkpoint_crash'){
        assert.equal(JSON.parse(objects.get(feedUrl).data).items.length,1);
        assert.equal(JSON.parse(await fs.readFile(path.join(root,`usage-${new Date().toISOString().slice(0,7)}.json`),'utf8')).feed_snapshot,undefined);
      }
      if(name==='cas'){
        const failed=JSON.parse(await fs.readFile(usagePath,'utf8'));
        assert.equal(failed.last_attempt_day,new Date().toISOString().slice(0,10));
        assert.equal(failed.attempts[m.concept_id],1);
        assert.ok(failed.operations_reserved>=16);
      }
      if(name==='forged')assert.equal(requests,0);
      if(['cas','weak_etag'].includes(name))assert.equal(objects.get(feedUrl).etag,'"old"');
    }
  }finally{await fs.rm(root,{recursive:true,force:true});}
}
for(const name of ['scheduled','grant','rollover','daily','bank','retry','december_closed','heartbeat','heartbeat_recent','heartbeat_forged','heartbeat_changed','heartbeat_exhausted','valid','forged','paid','quota','budget','invalid_budget','byte_budget','metadata_headroom','bytes','cas','weak_etag','stale_feed','checkpoint','stale_checkpoint','checkpoint_tamper','registry_forged','registry_hash','registry_duplicate','registry_overflow','recovery_budget','checkpoint_crash'])await scenario(name);
if(process.argv[2])await scenario('valid',JSON.parse(await fs.readFile(process.argv[2],'utf8')));
console.log('PASS: signed upload, immutable bytes, no-paid/budget gates and CAS conflict; provider I/O faked');
