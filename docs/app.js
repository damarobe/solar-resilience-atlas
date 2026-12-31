const $=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)]
function search(){
 let words=$('#query').value.toLowerCase().trim().split(/\s+/),res=$('#results');res.replaceChildren()
 let matches=Object.entries(pages).filter(([u,d])=>words.every(w=>d.join(' ').toLowerCase().includes(w))).sort((a,b)=>Number(b[1][0].toLowerCase().includes(words[0]))-Number(a[1][0].toLowerCase().includes(words[0])))
 res.textContent=matches.length+' pages'
 for(let [url,[name,kind]] of matches.slice(0,60)){let a=document.createElement('a');a.className='row';a.href=url+'.html';a.textContent=kind+'  /  '+name;res.append(a)}
}
$('#find').onclick=()=>{$('dialog').showModal();$('#query').focus();search()}
$('#query').oninput=search
document.addEventListener('keydown',e=>{if(e.key==='/'&&!e.target.matches('input,select')){e.preventDefault();$('#find').click()}})
if($('#filter')){
 function filter(){
 let n=0
 for(let el of all('.item')){
 el.hidden=!$('#filter').value.toLowerCase().trim().split(/\s+/).every(w=>el.textContent.toLowerCase().includes(w))||['type','year'].some(k=>$('#'+k)?.selectedIndex>0&&$('#'+k).value!==el.dataset[k]);if(!el.hidden)n++
 }
 for(let b of all('.block'))b.hidden=!b.querySelector('.item:not([hidden])')
 $('#count').textContent=n+' results'
 }
 all('.controls input,.controls select').forEach(el=>el.oninput=filter);filter()
}
if($('#map')){
 const keys=Object.keys(nodes),focusBox=$('#focus'),weight=$('#weight'),colors=['#1b666b','#b4512d','#3862a4','#77539b','#547831']
 const points=keys.map((k,i)=>{let t=i*2*Math.PI/keys.length-Math.PI/2;return [320+240*Math.cos(t),320+240*Math.sin(t),t]})
 function draw(){
 let f=focusBox.selectedIndex?focusBox.value:'',w=+weight.value,svg='',links=0
 $('#threshold').textContent=w
 keys.forEach((k,i)=>{for(let [n,y] of nodes[k][4]){
 if(n<w||y<k||(f&&k!==f&&y!==f))continue
 links++
 let [x1,y1]=points[i],[x2,y2]=points[keys.indexOf(y)]
 svg+='<path d="M'+x1+' '+y1+' Q320 320 '+x2+' '+y2+'" stroke="'+(f?'#e98c39':'#22757b')+'" opacity="'+(f?.8:.2)+'" fill="none" stroke-width="'+Math.min(7,Math.sqrt(n))+'"/>'
 }})
 keys.forEach((k,i)=>{
 let [x,y,t]=points[i],d=nodes[k],on=!f||f===k||d[4].some(([n,z])=>z===f&&n>=w),left=x<319
 svg+='<g data-key="'+k+'" style="cursor:pointer" opacity="'+(on?1:.24)+'"><title>'+k+' · '+d[2]+' groups</title><circle cx="'+x+'" cy="'+y+'" r="'+(6+Math.sqrt(d[2]))+'" fill="'+(k===f?'#ff9b37':colors[d[1]-2022])+'"/><text transform="translate('+x+' '+y+') rotate('+(t*180/Math.PI+(left?180:0))+')" x="'+(left?-18:18)+'" y="4" text-anchor="'+(left?'end':'start')+'" font-size="12">'+k.split(/\d/)[0].slice(0,8)+'</text></g>'
 })
 $('#map').innerHTML=svg
 all('[data-key]').forEach(g=>g.onclick=()=>{focusBox.value=g.dataset.key;draw()})
 let panel=$('#detail');panel.replaceChildren()
 function put(tag,txt){let el=document.createElement(tag);el.textContent=txt;panel.append(el);return el}
 put('small',links+' visible pairs')
 if(f){let [title,yr,n,u,near]=nodes[f];put('h2',f);put('p',title);put('a','Read study →').href=u+'.html';put('h3',n+' citation groups');for(let [v,k] of near)if(v>=w)put('button',k+' · '+v+'×').onclick=()=>{focusBox.value=k;draw()}}
 else{put('h2','Publication year');colors.forEach((c,i)=>put('p','●  '+(2022+i)).style.color=c);put('p','Thicker lines indicate more shared groups. The threshold hides weaker links but retains all nodes. Select a paper from the menu or map to inspect its connections.')}
 }
 let key=new URLSearchParams(location.search).get('study');if(keys.includes(key))focusBox.value=key
 focusBox.onchange=weight.oninput=draw;$('#reset').onclick=()=>{focusBox.selectedIndex=0;weight.value=1;draw()};draw()
}
all('.compare').forEach((section,i)=>{
 let sel=section.querySelector('select')
 sel.onchange=()=>section.querySelectorAll('article').forEach((article,j)=>article.hidden=sel.selectedIndex!==j)
 sel.selectedIndex=i%2;sel.onchange()
})
