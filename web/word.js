// Keep every version separate, even when the numbering starts over in one document.
let versions=[],selectedWord=-1,wordRequest=0
function resetWord(){
  wordRequest++;versions=[];selectedWord=-1
  el('wordPanel').hidden=true;el('wordStatus').textContent=''
  el('btnConfirmImportQuestions').disabled=false
  el('btnConfirmImportQuestions').textContent='Xác nhận nhập câu hỏi'
}
function wordStatus(){
  if(selectedWord<0)return
  const d=versions[selectedWord]
  const missing=d.items.filter(q=>q.correctAnswer==null).length
  el('wordStatus').textContent=versions.length+' đề • '+versions.reduce((n,v)=>n+v.items.length,0)+' câu trong các tệp. Đề đang chọn còn '+missing+' câu thiếu đáp án. '+d.warnings.join(' ')
  el('btnConfirmImportQuestions').textContent=missing?'Lưu đề đang chọn vào nháp':'Nhập đề đang chọn'
  const batch=versions.length>1&&el('importTargetModeSelect').value==='NEW_EXAM'
  el('wordBatch').hidden=!batch
  const count=new Set(versions.map(d=>d.signature)).size
  el('mergePanel').hidden=!batch||count===versions.length
  el('mergeText').textContent='Gộp các đề trùng nội dung khi lưu tất cả (còn '+count+' đề)'
  el('wordBatch').textContent='Lưu '+(el('mergeWord').checked?count:versions.length)+' đề nháp'
  if(d.duplicate)el('wordStatus').textContent+=' Trùng nội dung với '+d.duplicate+'.'

  el('importPreviewCountBadge').textContent=d.items.length+' câu • '+(d.items.length-missing)+' đáp án'
}
function useWord(i){
  if(selectedWord>=0)versions[selectedWord].title=el('importNewExamTitle').value.trim()
  selectedWord=i;const d=versions[i]
  el('importNewExamTitle').value=d.title
  stagedImportQuestions=d.items
  renderStagedImportPreview();wordStatus()
  el('importPreviewContainer').scrollTop=0
}
async function readWordFiles(files){
  const generation=wordRequest
  const loaded=[]
  el('btnConfirmImportQuestions').disabled=true
  try{
    for(const file of files){
      if(!/\.docx$/i.test(file.name))throw Error('Khi chọn nhiều tệp, hãy chỉ chọn tệp Word .docx.')
      if(file.size>18000000)throw Error('Tệp quá lớn, vui lòng chia nhỏ.')
      el('importPreviewCountBadge').textContent='Đang đọc '+file.name
      const data=await new Promise((resolve,reject)=>{
        const r=new FileReader()
        r.onerror=()=>reject(Error('Không đọc được '+file.name))
        r.onload=()=>resolve(r.result.split(',')[1])
        r.readAsDataURL(file)
      })
      let docs=await rpc('parseWord',{data})
      if(generation!==wordRequest)return
      if(!docs.length){
        if(files.length!==1)throw Error('Hãy nhập riêng đề dạng khác trong '+file.name)
        const result=await window.mammoth.convertToHtml({arrayBuffer:await file.arrayBuffer()},{styleMap:['u => u']})
        const body=new DOMParser().parseFromString(result.value,'text/html').body
        if(generation!==wordRequest)return
        stagedImportQuestions=parseAdaptiveDocxText(formattedText(body))
        if(!stagedImportQuestions.length)throw Error('Chưa nhận ra số câu. Kiểm tra văn bản trong tệp.')
        renderStagedImportPreview();return
      }
      for(const d of docs){
        d.title=file.name.replace(/\.docx$/i,'')+' · '+d.label
        loaded.push(d)
      }
    }
    for(const d of loaded){
      d.signature=JSON.stringify(d.items.map(q=>[q.content,q.options,q.passage])).replace(/<[^>]*>|\s/g,'')
    }
    for(const d of loaded)d.duplicate=loaded.find(v=>v!==d&&v.signature===d.signature)?.title
    el('mergeWord').checked=false
    el('mergeWord').onchange=wordStatus
    versions=loaded
    el('wordPanel').hidden=false
    el('wordVersion').replaceChildren(...loaded.map((d,i)=>new Option(d.title+' ('+d.items.length+' câu)',i)))
    el('wordVersion').onchange=e=>useWord(+e.target.value)
    el('importTargetModeSelect').addEventListener('change',wordStatus)
    el('importNewExamSubject').value='Tiếng Anh'
    el('wordBatch').onclick=()=>saveWordDrafts(versions)
    useWord(0)
  }finally{if(generation===wordRequest)el('btnConfirmImportQuestions').disabled=false}
}
async function commitWords(exams){
  if(saving||dirty){await persist();if(dirty||saving)throw Error('Đợi lưu xong rồi thử lại.')}
  const changes=exams.map(value=>({id:value.id,value}))
  await rpc('change',{exams:changes})
  const fresh=await rpc('refresh')
  loadData(fresh)
  el('importExamModal').classList.add('hidden');el('importExamModal').classList.remove('flex')
  renderAll()
  el('adminExamSelect').value=exams[0].id
  renderAdminQuestionsView()
}
async function saveWordDrafts(list){
  if(el('importTargetModeSelect').value!=='NEW_EXAM')return showToast('Chọn tạo đề mới để lưu nháp.','warning')
  if(list.some(d=>d.warnings.length))return showToast('Kiểm tra các cảnh báo tách câu trước khi lưu.','warning')
  versions[selectedWord].title=el('importNewExamTitle').value.trim()
  if(list.length>1&&el('mergeWord').checked){
    const unique=new Map()
    for(const d of list){
      if(!unique.has(d.signature)){
        unique.set(d.signature,{...d,items:d.items.map(q=>({...q}))})
        continue
      }
      const first=unique.get(d.signature)
      for(const [i,q] of d.items.entries()){
        if(q.correctAnswer==null)continue
        const prev=first.items[i]
        if(prev.correctAnswer!=null&&prev.correctAnswer!==q.correctAnswer)return showToast('Đáp án câu '+(i+1)+' khác nhau giữa hai đề trùng. Bỏ chọn gộp để lưu riêng.','warning')
        prev.correctAnswer=q.correctAnswer
      }
    }
    list=Array.from(unique.values())
  }
  const now=Date.now()
  const exams=list.map((d,i)=>{
    const id='DOC_'+now+'_'+i
    return {id,title:d.title||d.label,subject:el('importNewExamSubject').value.trim()||'Tiếng Anh',
      durationMinutes:Math.min(180,Math.max(5,Number(el('importNewExamDuration').value)||45)),
      classIds:[...document.querySelectorAll('#importClasses input:checked')].map(x=>x.value),
      creatorId:currentUser.id,createdBy:currentUser.username,creatorName:currentUser.fullName,
      createdAt:new Date().toISOString().slice(0,10),listeningScript:'',shuffleOptions:el('shuffleImport').checked,
      status:'CLOSED',items:d.items.map((q,j)=>({...q,examId:id,id:id+'_'+j}))}
  })
  el('btnConfirmImportQuestions').disabled=el('wordBatch').disabled=true
  try{await commitWords(exams);showToast('Đã lưu '+list.length+' đề nháp. Chọn Duyệt đáp án để mở đề.')}
  catch(err){failed(err)}
  finally{el('btnConfirmImportQuestions').disabled=el('wordBatch').disabled=false}
}
function reviewWord(){
 const ex=appState.exams.find(x=>x.id===el('adminExamSelect').value)
 const items=appState.questions.filter(q=>q.examId===ex.id).map(q=>({...q}))
 const rows=items.filter(q=>q.type==='mcq')
 const grid=el('wordGrid')
 el('reviewName').textContent=ex.title
 el('pasteKeys').value='';grid.replaceChildren()
 function check(){
   const n=rows.filter(q=>Number.isInteger(q.correctAnswer)).length
   el('keyProgress').textContent=n+' / '+rows.length+' câu đã có đáp án'
   el('publishWord').disabled=n!==rows.length||!rows.length
 }
 for(const [i,q] of rows.entries()){
   const label=document.createElement('label'), box=document.createElement('select')
   label.append('Câu '+(q.sourceNo||i+1)+' ',box)
   box.add(new Option('—',''))
   for(const [j,v] of q.options.entries())box.add(new Option('ABCD'[j],j))
   box.value=q.correctAnswer??''
   box.onchange=()=>{q.correctAnswer=box.value===''?null:Number(box.value);check()}
   grid.append(label)
 }
 el('fillKeys').onclick=()=>{
   const keys=el('pasteKeys').value.toUpperCase().replace(/[\s,;|]+/g,'')
   if(keys.length!==rows.length||/[^ABCD]/.test(keys)){
     el('keyProgress').textContent='Cần đúng '+rows.length+' chữ A–D theo thứ tự câu.';return
   }
   grid.querySelectorAll('select').forEach((box,i)=>{box.value='ABCD'.indexOf(keys[i]);box.onchange()})
 }
 async function save(open){
   el('publishWord').disabled=el('keepWord').disabled=true
   try{
     await commitWords([{...ex,items,status:open?'OPEN':'CLOSED'}])
     el('reviewWord').close();showToast(open?'Đã mở đề.':'Đã lưu nháp.')
   }catch(e){el('keyProgress').textContent=e.message}
   finally{el('keepWord').disabled=false;check()}
 }
 el('keepWord').onclick=()=>save(false)
 el('publishWord').onclick=()=>save(true)
 check();el('reviewWord').showModal()
}
