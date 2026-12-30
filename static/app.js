const $=id=>document.getElementById(id);
$("go").onclick=async()=>{
 $("err").textContent=""; $("go").disabled=true; $("go").textContent="Analysing…";
 try{
  const r=await fetch("/api/analyse",{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify({text:$("req").value})});
  const d=await r.json(); if(!r.ok) throw new Error(d.error||"Something went wrong");
  $("result").hidden=false;
  const ring=$("ring"); ring.style.setProperty("--p",0);
  requestAnimationFrame(()=>ring.style.setProperty("--p",d.score));
  const t0=performance.now(); (function tick(t){const k=Math.min(1,(t-t0)/900);
    $("scoreNum").textContent=Math.round(d.score*(1-Math.pow(1-k,3)));
    if(k<1)requestAnimationFrame(tick)})(t0);
  $("breakdown").innerHTML=Object.values(d.breakdown)
    .map(b=>`<li>${b.name}: <b>${b.points}/${b.max}</b></li>`).join("");
  for(const [label,id] of [["Confirmed","confirmed"],["Unclear","unclear"],["Missing","missing"]]){
    const items=d.items.filter(i=>i.label===label);
    $(id).innerHTML=items.length?items.map(i=>
      `<li>${i.point}${i.evidence?`<blockquote>“${i.evidence}”</blockquote>`:""}</li>`).join("")
      :"<li>Nothing here.</li>";
  }
  const confirmed=d.items.filter(i=>i.label==="Confirmed");
  const gaps=d.items.filter(i=>i.label!=="Confirmed");
  $("brief").value="PROJECT BRIEF\n\nConfirmed deliverables:\n"+
    (confirmed.map(i=>"- [ ] "+i.point).join("\n")||"- (none confirmed yet)")+
    "\n\nTo be confirmed:\n"+(gaps.map(i=>"- "+i.point+" — To be confirmed").join("\n")||"- (nothing)");
  $("questions").innerHTML=d.questions.map(q=>`<li>${q.q}</li>`).join("")||"<li>No questions — ready to quote.</li>";
 }catch(e){$("err").textContent=e.message}
 $("go").disabled=false; $("go").textContent="Analyse request";
};
$("copyBrief").onclick=()=>navigator.clipboard.writeText($("brief").value);
$("copyQ").onclick=()=>navigator.clipboard.writeText(
 [...$("questions").children].map((li,i)=>`${i+1}. ${li.textContent}`).join("\n"));
