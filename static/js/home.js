/* home.js */
/* Intro Lottie + logo */
(function(){
  const overlay = document.getElementById('introOverlay');
  const container = document.getElementById('lottieContainer');
  const logo = document.getElementById('introLogo');

  if (!overlay || !container || !logo) return;

  const playOnce = true;
  const alreadyPlayed = sessionStorage.getItem('introPlayed');

  if (playOnce && alreadyPlayed) {
    overlay.setAttribute('aria-hidden','true');
    overlay.style.opacity = 0; overlay.style.visibility = 'hidden';
    return;
  }

  const anim = lottie.loadAnimation({
    container: container,
    renderer: 'svg',
    loop: false,
    autoplay: false,
    path: '/static/animations/spray.json'  // assure-toi que ce fichier existe
  });

  logo.style.opacity = 0;
  logo.style.transform = 'translateY(6px) scale(.98)';

  window.addEventListener('load', function(){
    setTimeout(()=>{ logo.style.opacity = 1; logo.style.transform = 'translateY(0) scale(1)'; }, 120);
    if (anim.isLoaded) anim.play(); else anim.addEventListener('DOMLoaded', ()=> anim.play());

    anim.addEventListener('complete', ()=> {
      overlay.style.opacity = 0; overlay.style.visibility = 'hidden';
      overlay.setAttribute('aria-hidden','true');
      sessionStorage.setItem('introPlayed','1');
    });

    setTimeout(()=> {
      if (overlay.style.opacity !== '0') {
        overlay.style.opacity = 0; overlay.style.visibility = 'hidden';
        sessionStorage.setItem('introPlayed','1');
      }
    }, 2500);
  });
})();

/* Hero carousel */
(function(){
  const slides = Array.from(document.querySelectorAll('.hero-slide'));
  const dotsWrap = document.getElementById('carouselDots');
  if (!slides.length || !dotsWrap) return;
  let idx = 0; let timer = null; const interval = 6000;

  function buildDots(){
    slides.forEach((s,i)=>{
      const d = document.createElement('button');
      d.className = 'carousel-dot';
      d.addEventListener('click', ()=> goTo(i));
      dotsWrap.appendChild(d);
    });
  }

  function render(){
    slides.forEach((s,i)=> s.classList.toggle('active', i===idx));
    Array.from(dotsWrap.children).forEach((d,i)=> d.classList.toggle('active', i===idx));
  }

  function next(){ idx = (idx+1) % slides.length; render(); }
  function prev(){ idx = (idx-1 + slides.length) % slides.length; render(); }
  function goTo(i){ idx = i; render(); resetTimer(); }

  buildDots(); render();
  document.getElementById('carouselNext').addEventListener('click', ()=> { next(); resetTimer(); });
  document.getElementById('carouselPrev').addEventListener('click', ()=> { prev(); resetTimer(); });

  function resetTimer(){ if (timer) clearInterval(timer); timer = setInterval(next, interval); }
  resetTimer();

  document.querySelector('.hero-carousel').addEventListener('mouseenter', ()=> { if(timer) clearInterval(timer); });
  document.querySelector('.hero-carousel').addEventListener('mouseleave', resetTimer);
})();
