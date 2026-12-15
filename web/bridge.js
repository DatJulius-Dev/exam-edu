// One request at a time so Streamlit never folds successive draft events together.
let initial, pending, queue=[], baseline={}, dirty=false, saving=false, draftTimeout
const el=id=>document.getElementById(id)
function post(type,opts={}){
  parent.postMessage({isStreamlitMessage:true,type:'streamlit:'+type,...opts},'*')
}
function nextRequest(){
  if(pending||!queue.length)return
  pending=queue.shift()
  post('setComponentValue',{dataType:'json',value:pending.message})
}
function rpc(op,payload={}){
  return new Promise((resolve,reject)=>{
    const message={id:Date.now()+'-'+Math.random(),op,payload:JSON.parse(JSON.stringify(payload))}
    queue.push({resolve,reject,message});nextRequest()
  })
}
function failed(err){showToast(err.message||String(err),'error')}
window.addEventListener('message',e=>{
  if(e.source!==parent||e.data.type!=='streamlit:render')return
  const {initial:init,reply}=e.data.args
  if(!initial){
    initial=init
    if(init.invite)enterGate(init.invite)
    else {
      // No spreadsheet, Word or QR libraries on the direct exam route.
      for(const src of ['qr.js','roster.js','xlsx.full.min.js','mammoth.browser.min.js']){
        const script=document.createElement('script')
        script.src=src
        document.head.append(script)
      }
      openSpotlightAuthStage('LOGIN')
    }
    el('curtain').hidden=true
    appState.classes=init.classes
    Object.assign(appState.settings,init.settings)
    syncSignupClassSelectWithClasses()
    el('storageName').textContent=init.storage
    el('signupInfo').textContent='Tài khoản mới cần giáo viên mở quyền trước khi đăng nhập.'
  }
  if(reply&&pending?.message.id===reply.id){
    const job=pending;pending=null
    if(reply.error)job.reject(Error(reply.error))
    else job.resolve(reply.data)
    nextRequest()
  }
})
function snapshot(){
  const s={}
  for(const k of ['classes','users','exams','logs','submissions','cheatAlerts','studyNotes']){
    if(currentUser.role==='student'&&!['users','logs','cheatAlerts'].includes(k))continue
    s[k]={}
    for(const row of appState[k]||[]){
      const obj=k==='exams'?{...row,items:appState.questions.filter(q=>q.examId===row.id)}:row
      s[k][row.id]=JSON.stringify(obj)
    }
  }
  if(currentUser.role==='admin'){
    s.settings=JSON.stringify(appState.settings)
    s.rolePermissions=JSON.stringify(appState.rolePermissions)
  }
  return s
}
async function persist(){
 if(!isAuthenticated||saving)return
 saving=true
 try{
  while(dirty){
    dirty=false
    const snap=snapshot(),patch={}
    for(const [k,values] of Object.entries(snap)){
      const before=baseline[k]||{}
      if(typeof values==='string'){if(before!==values)patch[k]=JSON.parse(values);continue}
      const changes=[]
      for(const id of new Set([...Object.keys(values),...Object.keys(before)])){
        if(values[id]!==before[id])changes.push({id,value:values[id]?JSON.parse(values[id]):null})
      }
      if(changes.length)patch[k]=changes
    }
    if(!Object.keys(patch).length)continue
    el('headerSheetStatusText').textContent='Đang lưu…'
    await rpc('change',patch)
    for(const change of patch.users||[]){
      const v=change.value
      if(!v?.password)continue
      const u=appState.users.find(x=>x.id===v.id)
      if(u&&u.password===v.password)u.password=''
      v.password='';snap.users[v.id]=JSON.stringify(v)
    }
    baseline=snap
    renderSheetConnectionHeaderBadge()
  }
 }catch(err){
   dirty=true
   el('headerSheetStatusText').textContent='Chưa lưu • thử lại'
   failed(err)
 }finally{saving=false}
}
function saveAppState(){
 if(!isAuthenticated)return
 dirty=true;queueMicrotask(persist)
}
function loadData(res){
 appState=res.state
 currentUser=appState.users.find(x=>x.username===res.login)
 prepareOriginalReadings()
 baseline=snapshot();dirty=false
}
async function signIn(op,data){
 if(saving)return showToast('Vui lòng đợi lưu xong.','warning')
 const button=el(op+'Form').querySelector('button[type=submit]')
 button.disabled=true
 try{
   const r=await rpc(op,data)
   if(r.waiting){setAuthSpotlightMode('LOGIN');showToast('Đã đăng ký. Chờ giáo viên mở quyền.');return}
   loadData(r)
   el('loginModal').classList.add('hidden')
   el('loginModal').classList.remove('flex')
   if(sphereAnimFrameId)cancelAnimationFrame(sphereAnimFrameId)
   el('loginPasswordInput').value='';el('signupPassword').value=''
   selectedClassFilter='ALL';selectedQuestionTypeFilter='ALL'
   switchUserAccount(currentUser)
 }catch(err){failed(err);console.error(err)}
 finally{button.disabled=false}
}
async function refreshData(){
 if(dirty||saving){await persist();if(dirty||saving)return}
 if(activeExamSession)return
 try{const r=await rpc('refresh');if(activeExamSession||saving||dirty)return;loadData(r);renderAll();showToast('Đã cập nhật dữ liệu.')}
 catch(err){failed(err)}
}
function renderSheetConnectionHeaderBadge(){
 if(!initial)return
 el('headerSheetStatusDot').className='w-2 h-2 rounded-full bg-emerald-400 animate-pulse'
 el('headerSheetStatusText').textContent=initial.storage+' • '+(dirty?'Chưa lưu':'Đã kết nối')
}
function storageOverview(){
 return '<div class="grid grid-cols-2 sm:grid-cols-3 gap-3">'+getSheetInventoryMeta().map(x=>'<div class="bg-indigo-50 text-slate-700 p-3 rounded-xl text-xs">'+escapeHtml(x.desc)+'<strong class="block text-xl text-indigo-700">'+x.count+'</strong></div>').join('')+'</div>'
}
function renderSheetStorageOverviewCard(){el('adminSheetStorageOverviewBox').innerHTML=storageOverview()}
function openSheetConnectionModal(){
 el('storageStats').innerHTML=storageOverview()
 el('sheetConnectionModal').classList.remove('hidden');el('sheetConnectionModal').classList.add('flex')
}
function pack(a){return {examId:a.exam.id,nonce:a.nonce,answers:a.answers,flags:a.flagged,tabs:a.tabSwitchCount,seq:++a.seq}}
function autoSaveActiveExamDraft(){
 const a=activeExamSession
 if(!a||a.submitting||!a.nonce)return
 clearTimeout(draftTimeout)
 const status=el('examAutoSaveBadge')
 if(status)status.textContent='Đang lưu…'
 draftTimeout=setTimeout(async()=>{
   if(a.submitting)return
   try{
     const r=await rpc('draft',pack(a))
     if(a!==activeExamSession)return
     if(r.result){completeExam(r.result);return}
     if(status)status.textContent='Đã lưu nháp lúc '+new Date().toLocaleTimeString('vi-VN')
   }catch(err){if(status)status.textContent='Chưa lưu được';failed(err)}
 },250)
}
function completeExam(sub){
 const a=activeExamSession
 if(!a)return
 clearInterval(a.timerId)
 stopListeningAudioPlayback()
 el('submitConfirmModal').classList.add('hidden')
 el('submitConfirmModal').classList.remove('flex')
 activeExamSession=null;document.body.classList.remove('in-exam')
 if(initial.invite){showReceipt(sub);return}
 recordActivityLog('SUBMIT_EXAM',currentUser.fullName+' đã nộp '+a.exam.title+' · '+sub.score10+'/10')
 appState.submissions=[sub,...appState.submissions.filter(x=>x.id!==sub.id)]
 renderAll();openSubmissionDetailModal(sub.id)
}
async function submitOnline(){
 const a=activeExamSession
 if(!a||a.submitting)return
 clearTimeout(draftTimeout);a.submitting=true
 try{const r=await rpc('submit',pack(a));completeExam(r.result)}
 catch(err){a.submitting=false;failed(err)}
}
function oldAnswers(run){
 const ans={}
 run.questions.forEach((q,i)=>{
   let v=run.answers[i];if(v===undefined)return
   ans[q.id]=q.type==='tf_group'?[0,1,2,3].map(j=>v[j]??null):v
 })
 return ans
}
function ready(){
 post('componentReady',{apiVersion:1})
 post('setFrameHeight',{height:window.innerHeight||800})
 setInterval(async()=>{
   if(!isAuthenticated||pending||dirty||saving||document.hidden)return
   if(currentUser.role==='student'&&!activeExamSession)return
   try{
    const alerts=await rpc('alerts')
    if(!dirty&&!saving&&isAuthenticated){
      appState.cheatAlerts=alerts;baseline.cheatAlerts=snapshot().cheatAlerts
      renderCheatAlertBadges()
      if(currentUser.role==='student')checkAndDisplayPendingTeacherReminder()
      else if(activeTab==='view-admin-submissions')renderTeacherProctoringCenter()
    }
   }catch(err){failed(err)}
 },15000)
}
