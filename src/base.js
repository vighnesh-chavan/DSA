"use strict";
const $=id=>document.getElementById(id);
const esc=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function theme(){const root=document.documentElement,light=root.dataset.theme==="light";root.dataset.theme=light?"dark":"light";$("theme").textContent=light?"☀":"☾";$("theme").setAttribute("aria-label",light?"Switch to light theme":"Switch to dark theme")}
$("theme").onclick=theme;
