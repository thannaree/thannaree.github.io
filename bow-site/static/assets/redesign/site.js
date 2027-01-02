'use strict';
document.querySelectorAll('[data-year]').forEach(el=>el.textContent=new Date().getFullYear());
const dialog=document.getElementById('lightbox');
if(dialog && typeof dialog.showModal==='function'){
  const photo=document.getElementById('lightbox-photo');
  const caption=document.getElementById('lightbox-caption');
  const heading=document.getElementById('lightbox-heading');
  const status=document.getElementById('lightbox-status');
  const close=dialog.querySelector('[data-close]');
  const prev=dialog.querySelector('[data-prev]');
  const next=dialog.querySelector('[data-next]');
  let group=[],position=0,opener=null,category='';
  function show(index){
    position=index;
    const link=group[position], alt=link.querySelector('img').alt;
    photo.src=link.href;
    photo.alt=alt;
    caption.textContent=alt;
    heading.textContent=category;
    status.textContent=`${position+1} of ${group.length}`;
    prev.disabled=position===0;
    next.disabled=position===group.length-1;
  }
  document.querySelectorAll('[data-photo]').forEach(link=>{
    link.addEventListener('blur',()=>link.removeAttribute('data-pointer-return'));
    link.addEventListener('click',event=>{
      if(event.defaultPrevented||event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
      event.preventDefault();
      opener=link;
      opener.removeAttribute('data-pointer-return');
      const section=link.closest('[data-gallery]');
      group=[...section.querySelectorAll('[data-photo]')];
      category=section.querySelector('h2').textContent;
      show(group.indexOf(link));
      dialog.showModal();
      close.focus();
    });
  });
  prev.addEventListener('click',()=>{if(position>0){show(position-1);if(prev.disabled)next.focus();}});
  next.addEventListener('click',()=>{if(position<group.length-1){show(position+1);if(next.disabled)prev.focus();}});
  // Restore focus after every close, but avoid a persistent mouse-only focus ring.
  function dismiss(event){
    if(event.detail>0 && opener)opener.setAttribute('data-pointer-return','');
    dialog.close();
  }
  close.addEventListener('click',dismiss);
  document.addEventListener('keydown',()=>{
    if(document.activeElement?.hasAttribute('data-pointer-return')){
      document.activeElement.removeAttribute('data-pointer-return');
    }
  },true);
  dialog.addEventListener('keydown',event=>{
    if(event.key==='ArrowLeft'&&position>0){event.preventDefault();show(position-1);if(prev.disabled&&document.activeElement===prev)next.focus();}
    if(event.key==='ArrowRight'&&position<group.length-1){event.preventDefault();show(position+1);if(next.disabled&&document.activeElement===next)prev.focus();}
  });
  dialog.addEventListener('click',event=>{
    if(event.target!==dialog)return;
    const rect=dialog.getBoundingClientRect();
    if(event.clientX<rect.left||event.clientX>rect.right||event.clientY<rect.top||event.clientY>rect.bottom)dismiss(event);
  });
  dialog.addEventListener('close',()=>{opener?.focus({preventScroll:true});});
}
