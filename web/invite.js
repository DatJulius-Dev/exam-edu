let sharingId='', currentLink=null
function enterGate(info){
  el('joinSchool').textContent=initial.settings.schoolName
  el('entry').hidden=false
  if(info.error){
    el('joinTitle').textContent='Không thể mở đề'
    el('joinForm').hidden=true
    el('receipt').hidden=false
    el('receiptTitle').textContent='Kiểm tra đường dẫn'
    el('receiptName').textContent=info.error
    return
  }
  el('joinTitle').textContent=info.title
  el('joinSubject').textContent=info.subject
  el('joinFacts').textContent=info.count+' câu hỏi   •   '+info.minutes+' phút'
  if(info.classes.length){
    el('pupilClass').disabled=el('pupilClass').hidden=true
    el('clsLabel').htmlFor='chooseClass'
    const box=el('chooseClass')
    box.hidden=false;box.required=true
    if(info.classes.length>1)box.add(new Option('Chọn lớp của bạn',''))
    info.classes.forEach(c=>box.add(new Option(c,c)))
  }
}
function deviceKey(){
  const key='eduExam.device.v1'
  const random=()=>Array.from(crypto.getRandomValues(new Uint8Array(24)),n=>n.toString(16).padStart(2,'0')).join('')
  try{
    let id=localStorage.getItem(key)
    if(!id){id=random();localStorage.setItem(key,id)}
    return id
  }catch(_){throw Error('Vui lòng cho phép trình duyệt lưu dữ liệu để có thể mở lại bài đang làm.')}
}
async function enterByName(event){
  event.preventDefault()
  const btn=el('enterExam')
  btn.disabled=true;el('joinError').textContent=''
  try{
    const name=el('pupilName').value.trim(), cls=el(initial.invite.classes.length?'chooseClass':'pupilClass').value.trim()
    if(!name||!cls)throw Error('Vui lòng điền đủ họ tên và lớp.')
    const r=await rpc('join',{name,cls,code:el("studentCode").value,device:deviceKey()})
    if(r.result)return showReceipt(r.result)
    currentUser={id:r.login,username:r.login,code:r.login.slice(6,14).toUpperCase(),fullName:r.name,className:r.cls,role:'student',status:'ACTIVE',allowedExams:[r.exam.id]}
    Object.assign(appState,{exams:[r.exam],questions:r.run.questions,users:[currentUser],submissions:[],logs:[],cheatAlerts:[],studyNotes:[]})
    appState.rolePermissions.student=r.permissions
    isAuthenticated=true;activeTab='view-exam-portal';baseline=snapshot()
    document.body.classList.add('guest')
    document.querySelectorAll('main>section').forEach(x=>x.classList.toggle('hidden',x.id!==activeTab))
    el('entry').hidden=true
    await startExamSession(r.exam.id,r.run)
  }catch(e){el('entry').hidden=false;if(e.message.includes('Trùng họ tên'))el('duplicateName').hidden=false;el('joinError').textContent=e.message}
  finally{btn.disabled=false}
}
function showReceipt(sub){
  isAuthenticated=false
  el('activeExamWorkspace').classList.add('hidden')
  el('entry').hidden=false;el('entry').scrollTop=0
  el('joinForm').hidden=true;el('receipt').hidden=false
  el('receiptTitle').textContent='Đã nhận bài làm'
  el('receiptName').textContent=sub.studentName+' · '+sub.className
  el('receiptScore').textContent='Mã bài '+sub.id.slice(0,8).toUpperCase()
  el('receiptTime').textContent='Nộp lúc '+sub.submittedAt+'. Giáo viên sẽ thông báo kết quả.'
}
async function shareRequest(action){
  const id=sharingId
  const classes=[...el('shareClasses').querySelectorAll('input:checked')].map(c=>c.value)
  el('shareMessage').textContent='Đang xử lý…'
  try{
    const data=await rpc('share',{action,examId:id,classes,free:el('anyClass').checked,previous:currentLink?.token||''})
    if(id!==sharingId)return
    currentLink=data
    el('shareSetup').hidden=!!data;el('shareReady').hidden=!data
    el('shareMessage').textContent=action==='revoke'?'Đã thu hồi. Tạo link mới nếu muốn giao lại.':''
    el('sure').hidden=true
    if(!data)return
    const url=new URL(initial.publicUrl||document.referrer||location.origin)
    if(!['http:','https:'].includes(url.protocol))throw Error('Kiểm tra PUBLIC_URL.')
    if(!initial.publicUrl&&initial.lan&&['localhost','127.0.0.1'].includes(url.hostname))url.hostname=initial.lan
    url.hash='';url.search='';url.searchParams.set('de',data.token)
    el('examUrl').value=url.href
    el('linkScope').textContent=data.classes.length?'Lớp được chọn · '+data.classes.join(', '):'Học sinh tự nhập lớp'
    const local=['localhost','127.0.0.1','0.0.0.0','[::1]'].includes(url.hostname)
    el('addressNote').textContent=local?'Link chỉ mở trên máy này. Để dùng chung Wi-Fi, chạy Chay_Lop_Hoc.bat.':initial.lan?'Dành cho thiết bị cùng mạng nội bộ. Hãy thử trên một điện thoại trước khi gửi.':'Hãy thử link trên thiết bị học sinh trước khi gửi cả lớp.'
    const qr=qrcode(0,'M');qr.addData(url.href);qr.make()
    const img=new Image();img.alt='QR vào đề';img.src=qr.createDataURL(9,36)
    el('qrOutput').replaceChildren(img)
  }catch(e){el('shareMessage').textContent=e.message}
}
async function openShare(){
  if(saving||dirty){await persist();if(saving||dirty)return showToast('Đợi lưu xong rồi mở lại Chia sẻ đề.','warning')}
  const ex=appState.exams.find(x=>x.id===el('adminExamSelect').value)
  if(!ex)return
  sharingId=ex.id;currentLink=null
  el('shareTitle').textContent=ex.title
  el('shareSetup').hidden=el('shareReady').hidden=true
  el('shareClasses').replaceChildren()
  for(const c of appState.classes){
    const row=document.createElement('label'),input=document.createElement('input')
    input.type='checkbox';input.value=c.name;input.checked=ex.classIds.includes(c.id)
    row.append(input,document.createTextNode(c.name));el('shareClasses').append(row)
  }
  el('anyClass').checked=!appState.classes.length
  el('classScope').hidden=el('anyClass').checked
  el('shareBox').showModal()
  await shareRequest('read')
}
function initLinks(){
 el('joinForm').onsubmit=enterByName
 el('shareExam').onclick=openShare
 el('anyClass').onchange=()=>el('classScope').hidden=el('anyClass').checked
 el('makeLink').onclick=()=>shareRequest('create')
 el('revoke').onclick=()=>el('sure').hidden=false
 el('confirmRevoke').onclick=()=>shareRequest('revoke')
 el('saveQR').onclick=()=>{
  const a=document.createElement('a');a.href=el('qrOutput').firstChild.src;a.download='EduExam-'+sharingId+'.gif';a.click()
 }
 el('copyLink').onclick=async()=>{
   const field=el('examUrl');field.select()
   let done=false
   try{done=document.execCommand('copy')}catch(_){}
   if(!done)try{await navigator.clipboard.writeText(field.value);done=true}catch(_){}
   el('shareMessage').textContent=done?'Đã sao chép link đề thi.':'Đã chọn link. Nhấn Ctrl+C hoặc giữ để sao chép.'
 }
}

function renderMode(){
 const mode=appState.accessMode||'password'
 el(mode+'Mode').checked=true
 el('modeStatus').textContent=mode==='link'?'Đang dùng link':'Đang dùng mật khẩu'
}
async function saveMode(){
 const btn=el('applyMode')
 btn.disabled=true
 try{
   const mode=el('linkMode').checked?'link':'password'
   const r=await rpc('mode',{mode})
   appState.accessMode=r.mode
   renderMode();renderAdminQuestionsView()
   showToast('Đã lưu chế độ vào thi. Giáo viên đang đăng nhập cần cập nhật danh sách.')
 }catch(e){failed(e)}
 finally{btn.disabled=false}
}
