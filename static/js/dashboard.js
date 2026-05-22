// static/js/dashboard.js
document.addEventListener("DOMContentLoaded", function(){
    document.querySelectorAll(".small-graph").forEach(function(el){
      const raw = el.getAttribute("data-values") || "";
      if (!raw) return;
      const vals = raw.split(",").map(v => parseInt(v,10) || 0);
      const w = 140, h = 36, pad = 4;
      const max = Math.max(...vals, 1);
      const min = Math.min(...vals, 0);
      const range = Math.max(max - min, 1);
  
      const points = vals.map((v,i) => {
        const x = pad + (i/(Math.max(vals.length-1,1)))*(w - pad*2);
        const y = pad + (1 - (v-min)/range) * (h - pad*2);
        return `${x},${y}`;
      }).join(" ");
  
      const svg = `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="orders trend">
        <polyline fill="none" stroke="#D4AF37" stroke-width="2" points="${points}" stroke-linecap="round" stroke-linejoin="round" />
      </svg>`;
      el.innerHTML = svg;
    });
  });
  