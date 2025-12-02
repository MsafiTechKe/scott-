
console.log("Scott e-commerce JS loaded");
// Simple animation: fade-in cards
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.card').forEach((c,i)=>{
    c.style.opacity=0;
    setTimeout(()=>{ c.style.transition='opacity .6s ease, transform .4s ease'; c.style.opacity=1; c.style.transform='translateY(0)'; }, 80*i);
  });
});
