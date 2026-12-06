window.B='https://raw.githubusercontent.com/zetaeerrebii-hash/hyperfuzz/purini-refs/sea/';
window.GRID = async (urls, name, S=1360, C=5) => {
  const imgs = await Promise.all(urls.map(u => fetch(u,{cache:'no-store'}).then(r=>r.blob()).then(b=>createImageBitmap(b))));
  const R = Math.ceil(urls.length/C);
  const cv = document.createElement('canvas'); cv.width=S*C; cv.height=S*R;
  const g = cv.getContext('2d'); g.fillStyle='#000'; g.fillRect(0,0,cv.width,cv.height);
  imgs.forEach((im,i)=>g.drawImage(im,(i%C)*S,Math.floor(i/C)*S,S,S));
  const b = await new Promise(r=>cv.toBlob(r,'image/jpeg',0.93));
  const a=document.createElement('a'); a.href=URL.createObjectURL(b); a.download=name; document.body.appendChild(a); a.click(); a.remove();
  return [imgs.length, b.size];
};
window.GRIDN = async n => { const u = await fetch(B+'res'+n+'.json?'+Date.now(),{cache:'no-store'}).then(r=>r.json()); return GRID(u,'rev3_blocco'+n+'.jpg'); };
window.PUTALL = async n => {
  const J = await fetch(B+'up'+n+'.json?'+Date.now(),{cache:'no-store'}).then(r=>r.json());
  const S='https://storage.googleapis.com/upload/storage/v1/b/cdn.openart.ai/o?name=openart-uploads%2Fproduction%2F2026-12%2Fcreate-image%2F715WaUq7NnncdkTvfqe0%2F';
  return (await Promise.all(J.map(async ([f,q])=>{const b=await fetch(B+f+'?'+Date.now(),{cache:'no-store'}).then(r=>r.blob());const r=await fetch(S+q,{method:'PUT',headers:{'Content-Type':'image/jpeg'},body:b});return r.status;}))).join(',');
};
'ok'
