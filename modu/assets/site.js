(function(){
  var hd=document.querySelector('.hd'),b=document.body;
  function onS(){if(hd)hd.classList.toggle('solid',scrollY>40||b.classList.contains('open'))}
  addEventListener('scroll',onS,{passive:true});onS();
  var bg=document.querySelector('.burger');
  if(bg)bg.addEventListener('click',function(){var o=b.classList.toggle('open');bg.setAttribute('aria-expanded',o);bg.setAttribute('aria-label',o?'메뉴 닫기':'메뉴 열기');onS()});
  document.querySelectorAll('.drawer a').forEach(function(a){a.addEventListener('click',function(){b.classList.remove('open');onS()})});
  var rv=document.querySelectorAll('.rv');
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('on');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});
    rv.forEach(function(el){io.observe(el)});
  }else rv.forEach(function(el){el.classList.add('on')});
  // 영상: 화면에 보일 때만 재생
  var vs=document.querySelectorAll('video[data-auto]');
  if('IntersectionObserver' in window){
    var vo=new IntersectionObserver(function(es){es.forEach(function(e){var v=e.target;if(e.isIntersecting){var p=v.play();if(p&&p.catch)p.catch(function(){})}else v.pause()})},{threshold:.2});
    vs.forEach(function(v){vo.observe(v)});
  }
})();
