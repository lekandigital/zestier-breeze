// A 24 Hz host supplies the same element for 240 calls. Separately record
// actual media presentations, draws and asynchronous GPU completion. The
// measurement hook is installed only in this test, outside the served tree.
async ({n,fps})=>{
  const el=window.playing;
  const gl=document.querySelector('canvas').getContext('webgl2');
  const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
  await el.play();
  setAeroBackground(el);
  await sleep(1200);

  const before=el.getVideoPlaybackQuality();
  const calls=[],times=[],delays=[],done=[],fences=[],stamps=[];
  let running=true, lastVideoTime=0, presentedId=0;
  const t0=performance.now();
  let frames=ready.frames;
  Object.defineProperty(ready,'frames',{
    configurable:true,get(){return frames;},set(value){
      frames=value;
      if(lastVideoTime && running){
        delays.push(performance.now()-lastVideoTime);
        fences.push([gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0),lastVideoTime]);
        gl.flush();
        lastVideoTime=0;
      }
    }
  });
  function onFrame(t,m){
    if(!running)return;
    lastVideoTime=performance.now();
    presentedId=m.presentedFrames;
    stamps.push([lastVideoTime-t0,m.mediaTime,presentedId,el.getVideoPlaybackQuality().droppedVideoFrames-before.droppedVideoFrames]);
    el.requestVideoFrameCallback(onFrame);
  }
  el.requestVideoFrameCallback(onFrame);
  function testFences(){
    while(fences.length){
      const [f,t]=fences[0];
      if(gl.clientWaitSync(f,0,0)===gl.TIMEOUT_EXPIRED) break;
      done.push(performance.now()-t);
      gl.deleteSync(f);
      fences.shift();
    }
    if(running || fences.length)setTimeout(testFences,4);
  }
  testFences();
  const first=frames;
  for(let i=0;i<n;i++){
    const due=t0+1000*i/fps;
    if(due>performance.now())await sleep(due-performance.now());
    const start=performance.now();
    setAeroBackground(el);
    calls.push(performance.now()-start);
    times.push(start-t0);
  }
  const elapsed=performance.now()-t0;
  await sleep(1000*n/fps-elapsed);
  const after=el.getVideoPlaybackQuality();
  running=false;
  const draws=frames-first;
  Object.defineProperty(ready,'frames',{value:frames,writable:true,configurable:true});
  while(fences.length)await sleep(5);
  const stats=values=>{
    const sorted=[...values].sort((a,b)=>a-b);
    return {p50:sorted[Math.floor(sorted.length*.5)],p95:sorted[Math.floor(sorted.length*.95)],max:Math.max(...values)};
  };
  return {n,elapsed,fps:(n-1)*1000/elapsed,draws,videoCallbacks:stamps.length,measured:done.length,
    decoded:after.totalVideoFrames-before.totalVideoFrames,dropped:after.droppedVideoFrames-before.droppedVideoFrames,
    callMs:stats(calls),submitMs:stats(delays),completeMs:stats(done),glError:gl.getError(),
    times,delays,done,stamps};
}
