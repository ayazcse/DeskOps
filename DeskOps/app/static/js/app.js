document.addEventListener('DOMContentLoaded',()=>{
  document.querySelectorAll('form').forEach(form=>form.addEventListener('submit',()=>{
    const btn=form.querySelector('button[type="submit"],button:not([type])');
    if(btn&&!btn.dataset.noLoading){btn.dataset.original=btn.innerHTML;btn.disabled=true;btn.innerHTML='Processing…';setTimeout(()=>{btn.disabled=false;btn.innerHTML=btn.dataset.original||'Submit'},8000)}
  }));
});
