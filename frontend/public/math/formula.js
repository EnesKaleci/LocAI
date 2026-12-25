/* Keep TeX out of Markdown. Render only typed math after HTML sanitization. */
window.locMath = function (el, source, markdown) {
  const parts=[]
  const key='LOCAIMATH'+Math.random().toString(36).slice(2)+'X'
  const tokens=/^ {0,3}(\x60{3,}|~{3,})[^\n]*\n[\s\S]*?(?:^ {0,3}\1[ \t]*$|(?![\s\S]))|(\x60+)[^\n]*?\2|\\\$|\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\]|\\\(([\s\S]+?)\\\)|\$(?![\s$])((?:\\.|[^$\n\\])+?)\$(?!\d)/gm
  const masked=source.replace(tokens,(raw,fence,ticks,block,bracket,paren,single)=>{
    const tex=block??bracket??paren??single
    if(tex===undefined || parts.length>=100 || tex.length>5000) return raw
    parts.push({raw,tex,display:block!==undefined||bracket!==undefined})
    return key+(parts.length-1)+'Z'
  })
  if(markdown) markdown(masked)
  else el.textContent=masked
  if(!parts.length)return
  const nodes=[], walker=document.createTreeWalker(el,NodeFilter.SHOW_TEXT)
  while(walker.nextNode())if(walker.currentNode.data.includes(key))nodes.push(walker.currentNode)
  for(const node of nodes){
    const frag=document.createDocumentFragment()
    let last=0
    for(const match of node.data.matchAll(new RegExp(key+'(\\d+)Z','g'))){
      frag.append(node.data.slice(last,match.index))
      const {raw,tex,display}=parts[Number(match[1])]
      try{
        if(node.parentElement.closest('pre,code'))throw Error()
        const box=document.createElement('span')
        box.className=display?'loc-formula block-math':'loc-formula'
        const clean=tex.trim().replace(/\\_(?=\s*\{)/g,'_')
        katex.render(clean,box,{displayMode:display,trust:false,throwOnError:true,maxSize:12,maxExpand:500,strict:'ignore'})
        frag.append(box)
      }catch{frag.append(raw)}
      last=match.index+match[0].length
    }
    frag.append(node.data.slice(last))
    node.replaceWith(frag)
  }
}
