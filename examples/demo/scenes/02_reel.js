// Original illustrative plates for the moving film. Each is painted once at full cell resolution.
const reelMain = ['lens', 'honeycomb', 'chirp', 'tracks', 'doubleWell', 'bloch', 'diffraction',
  'dipole', 'lightCone', 'spins', 'dirac', 'interferometer', 'orbital', 'string', 'phase',
  'cavity', 'kepler'];
const reelAdvanced = ['avoidedCrossing'];
const reelIntermediate = ['bragg', 'cyclotron'];
const reelPopular = ['prism', 'eclipse', 'pendulum', 'ripples'];
const reelImages = new Map();

function drawReelPlate(name) {
  if (!reelImages.has(name)) {
    const image = document.createElement('canvas');
    image.width = 960; image.height = 540;
    const g = image.getContext('2d');
    g.scale(2, 2);
    g.lineJoin = 'round'; g.lineCap = 'round';
    paintReelPlate(g, name);
    reelImages.set(name, image);
  }
  ctx.drawImage(reelImages.get(name), 0, 0);
}

function paintReelPlate(g, name) {
  const paper = ['lens','tracks','bloch','dipole','spins','orbital','phase','kepler','bragg','pendulum'].includes(name);
  const ground = paper ? '#eee7d7' : '#11212b';
  const ink = paper ? '#253237' : '#e7e5cf';
  const cyan = paper ? '#167985' : '#65d4cb';
  const gold = paper ? '#b25e2e' : '#f2b16f';
  const dim = paper ? '#a39d8e' : '#516373';
  const rose = paper ? '#a54c62' : '#ec90a4';
  const tau = 2 * Math.PI;
  g.fillStyle = ground; g.fillRect(0, 0, 480, 270);
  function path(d, stroke, width=2.5, fill) {
    const p = new Path2D(d);
    if (fill) { g.fillStyle=fill; g.fill(p); }
    if (stroke) { g.strokeStyle=stroke; g.lineWidth=width; g.stroke(p); }
  }
  function line(x,y,u,v,color,width=2) { path('M'+x+' '+y+'L'+u+' '+v,color,width); }
  function curve(fn,color,width=3,steps=80) {
    g.beginPath();
    for (let i=0; i<=steps; i++) {
      const [x,y]=fn(i/steps);
      if (i) g.lineTo(x,y); else g.moveTo(x,y);
    }
    g.strokeStyle=color; g.lineWidth=width; g.stroke();
  }
  function ellipse(x,y,rx,ry,stroke,width=2,fill) {
    g.beginPath(); g.ellipse(x,y,rx,ry,0,0,tau);
    if (fill) {g.fillStyle=fill; g.fill();}
    if (stroke) {g.strokeStyle=stroke;g.lineWidth=width;g.stroke();}
  }
  function dot(x,y,r,color) { ellipse(x,y,r,r,null,0,color); }
  function axis() { line(44,220,442,220,dim); line(65,235,65,34,dim); }
  function arrow(x,y,u,v,color,width=3,head=9) {
    const a=Math.atan2(v-y,u-x);
    line(x,y,u,v,color,width);
    for (const sign of [-1,1]) line(u,v,u-head*Math.cos(a+sign*.48),v-head*Math.sin(a+sign*.48),color,width);
  }
  switch(name) {
    case 'lens': {
      line(25,134,457,134,dim,1.3);
      path('M213 31 Q157 134 213 239 Q268 134 213 31Z',cyan,3,'#bfd9cf');
      for (const y of [64,99,169,204]) {
        const dy=y-134;
        arrow(26,y,129,y,gold,2.6);
        path('M129 '+y+'H200 L224 '+(y-.08*dy)+' L435 '+(134-dy*.57),gold,2.6);
      }
      dot(354,134,4,ink); break;
    }
    case 'honeycomb': {
      const r=29;
      const nodeSet=new Map();
      for(let col=-1;col<9;col++) for(let row=-1;row<6;row++) {
        const x=32+col*r*1.5, y=25+(row+(col%2===0?0:.5))*Math.sqrt(3)*r;
        const pts=Array.from({length:6},(_,n)=>[x+r*Math.cos(n*tau/6),y+r*Math.sin(n*tau/6)]);
        pts.forEach(([a,b],n)=>{const [c,d]=pts[(n+1)%6];line(a,b,c,d,dim,2.4);nodeSet.set(Math.round(a)+','+Math.round(b),[a,b,n%2]);});
      }
      for(const [x,y,k] of nodeSet.values())dot(x,y,5.2,k?gold:cyan);
      break;
    }
    case 'chirp':
      line(28,139,455,139,dim,1);
      curve(t=>{const envelope=t<.84?8+59*Math.pow(t/.84,2.4):70*Math.exp(-(t-.84)*26);
        return [25+430*t,139-envelope*Math.sin(tau*(3*t+10*t**3))];},cyan,3.5,620);
      break;
    case 'tracks': {
      const x=238,y=135;
      for(const r of [32,58,88,115]) ellipse(x,y,r,r,dim,1.2);
      for(let n=0;n<16;n++){const a=n*tau/16;line(x+89*Math.cos(a),y+89*Math.sin(a),x+114*Math.cos(a),y+114*Math.sin(a),dim,1);}
      for(const [dx,dy,b,c] of [[174,-65,-48,rose],[-125,-102,24,cyan],[142,94,47,cyan],[-173,41,32,gold],[29,-119,43,gold],[-54,124,-29,rose],[165,-5,34,ink]]) {
        curve(t=>[x+dx*t-dy/170*b*t*t,y+dy*t+dx/170*b*t*t],c,3);
      }
      dot(x,y,5,ink);break;
    }
    case 'doubleWell':
      axis(); curve(t=>{const x=(t-.5)*2.6;return [67+354*t,192-96*(x*x-.85)**2];},gold,4);
      for(const y of [177,157]) {line(93,y,171,y,cyan,2);line(318,y,393,y,cyan,2);}
      break;
    case 'bloch':
      ellipse(239,141,90,90,ink,2.4);
      g.setLineDash([5,5]);ellipse(239,141,90,24,dim,2);g.setLineDash([]);
      path('M239 51 C184 80 184 202 239 231',dim,1.5);
      arrow(239,236,239,25,ink,2); arrow(147,164,335,116,dim,1.6);
      arrow(239,141,297,82,cyan,5,14); dot(297,82,6,gold);break;
    case 'diffraction': {
      // Fraunhofer intensity of a finite double slit: a sinc-squared envelope times interference fringes.
      const intensity=x=>{const a=4.6*x;return (a===0?1:Math.sin(a)/a)**2*Math.cos(18.5*x)**2;};
      for(let i=0;i<400;i++){const q=intensity((i-200)/200);g.fillStyle='rgb('+[16+210*q,37+165*q,43+69*q].map(Math.round).join(',')+')';g.fillRect(40+i,39,1.1,77);}
      line(39,221,442,221,dim,1.8);
      curve(t=>[40+400*t,220-89*intensity(2*t-1)],gold,3,400);break;
    }
    case 'dipole': {
      for(let n=0;n<5;n++)for(const sign of [-1,1]){
        const height=(49+n*27)*sign;
        path('M162 135 C'+(57-n*8)+' '+(135+height)+' '+(422+n*8)+' '+(135+height)+' 318 135',cyan,2.4);
      }
      g.fillStyle=rose;g.fillRect(158,115,82,40);g.fillStyle=cyan;g.fillRect(240,115,82,40);
      g.font='600 22px sans-serif';g.textAlign='center';g.fillStyle=ground;g.fillText('N',199,143);g.fillText('S',281,143);
      break;
    }
    case 'lightCone':
      path('M135 47 Q232 18 329 47 L232 138 Z',cyan,2,'#1f5058');
      path('M140 229 Q232 255 324 229 L232 138 Z',gold,2,'#533d33');
      ellipse(232,47,97,18,cyan,2.5);ellipse(232,229,92,16,gold,2.5);
      arrow(232,243,232,16,ink,1.7);arrow(87,156,386,118,dim,1.5);dot(232,138,4,ink);break;
    case 'dirac': {
      for(const dir of [-1,1]){
        const c=dir<0?cyan:gold;
        for(let i=1;i<=6;i++){const h=i*15;ellipse(240,135+dir*h,h*1.25,h*.19,c,1.6);}
        for(let j=0;j<12;j++){const a=tau*j/12;line(240,135,240+112.5*Math.cos(a),135+dir*90+17.1*Math.sin(a),c,1.4);}
      } dot(240,135,4,ink);break;
    }
    case 'spins':
      for(let j=0;j<6;j++)for(let i=0;i<13;i++){
        const x=45+i*32,y=45+j*36;
        const up=Math.sin(i*.52)+Math.cos(j*.85+i*.27)>.1;
        dot(x,y,2.3,dim);arrow(x,y+(up?9:-9),x,y+(up?-10:10),up?cyan:rose,2.6,6);
      }break;
    case 'interferometer': {
      const a=[155,196],b=[155,74],c=[315,196],d=[315,74];
      line(40,196,...a,gold,4);path('M155 196V74H315',cyan,4);path('M155 196H315V74',gold,4);
      line(...d,422,74,cyan,3);line(...d,315,26,gold,3);
      for(const [x,y] of [a,b,c,d]){line(x-13,y+13,x+13,y-13,ink,6);}
      ellipse(425,74,8,14,null,0,rose);ellipse(315,23,14,6,null,0,rose);break;
    }
    case 'orbital': {
      for(let i=0;i<4;i++){
        const a=(i+.5)*Math.PI/2;
        g.save();g.translate(237,136);g.rotate(a);g.scale(1.16,.9);
        path('M0 0 C27 -15 36 -45 82 -42 C137 -38 137 38 82 42 C36 45 27 15 0 0Z',i%2?gold:cyan,2,i%2?'#dfac82':'#85bbb6');g.restore();
      }
      line(95,136,381,136,dim,1.5);line(237,18,237,253,dim,1.5);dot(237,136,4,ink);break;
    }
    case 'string':
      line(34,135,447,135,dim,1.5);
      for(const k of [-1,-.55,.55,1])curve(t=>[48+384*t,135+69*k*Math.sin(t*3*Math.PI)],Math.abs(k)==1?cyan:dim,Math.abs(k)==1?3.2:1.4);
      for(let i=0;i<4;i++)dot(48+128*i,135,5.5,gold);break;
    case 'phase':
      arrow(38,138,449,138,dim,1.7);arrow(243,246,243,22,dim,1.7);
      for(let n=1;n<=5;n++){const rx=34*n,ry=18*n;ellipse(243,138,rx,ry,n===4?gold:cyan,2.2);
        const a=-.8;const x=243+rx*Math.cos(a),y=138+ry*Math.sin(a);arrow(x-5,y-3,x+3,y+2,n===4?gold:cyan,2,6);}
      break;
    case 'cavity': {
      // A rectangular membrane mode, rendered from its signed displacement field.
      for(let j=0;j<40;j++)for(let i=0;i<72;i++){
        const v=Math.sin(3*Math.PI*(i+.5)/72)*Math.sin(2*Math.PI*(j+.5)/40);
        const rgb=v>0?[63,196,185]:[232,145,94];
        g.fillStyle='rgb('+rgb.map((c,k)=>Math.round([17,33,43][k]+(c-[17,33,43][k])*Math.abs(v))).join(',')+')';
        g.fillRect(60+i*5,35+j*5,5.3,5.3);
      }
      path('M60 35H420V235H60Z',dim,1.5);break;
    }
    case 'kepler': {
      ellipse(241,135,171,84,ink,2.7);
      const focus=241-Math.sqrt(171**2-84**2);
      const point=a=>[241+171*Math.cos(a),135+84*Math.sin(a)];
      function sector(a,b){g.beginPath();g.moveTo(focus,135);for(let j=0;j<=48;j++)g.lineTo(...point(a+(b-a)*j/48));g.closePath();g.fillStyle='#d9b891';g.fill();g.strokeStyle=gold;g.lineWidth=2;g.stroke();}
      const ecc=Math.sqrt(1-(84/171)**2), edge=.78;
      const area=edge-ecc*Math.sin(edge);
      let farEdge=area/(1+ecc);
      for(let j=0;j<5;j++)farEdge-=(farEdge+ecc*Math.sin(farEdge)-area)/(1+ecc*Math.cos(farEdge));
      sector(Math.PI-edge,Math.PI+edge);sector(-farEdge,farEdge);
      dot(focus,135,9,gold);dot(...point(-farEdge),5,cyan);break;
    }
    case 'avoidedCrossing':
      axis();for(const s of [-1,1]){line(83,135+s*78,421,135-s*78,dim,1.4);
        curve(t=>[83+338*t,135+s*Math.sqrt((151*(t-.5))**2+19**2)],s===1?gold:cyan,4);}
      break;
    case 'bragg': {
      for(let j=0;j<3;j++){line(37,140+38*j,445,140+38*j,dim,1.4);for(let i=0;i<11;i++)dot(42+i*39,140+j*38,4,cyan);}
      for(let n=0;n<2;n++){const x=201+n*43,y=140+n*38;path('M'+(x-129)+' '+(y-85)+'L'+x+' '+y+'L'+(x+129)+' '+(y-85),gold,3.3);arrow(x+89,y-59,x+112,y-74,gold,3,8);}
      break;
    }
    case 'cyclotron': {
      // Alternating semicircular orbits of increasing radius in two electrode halves.
      path('M232 29 A105 105 0 0 0 232 239Z',dim,2.3,'#223846');
      path('M248 29 A105 105 0 0 1 248 239Z',dim,2.3,'#2a3d46');
      let y=134;g.beginPath();g.moveTo(240,y);
      for(let k=1;k<=12;k++){const r=7*k,side=k%2?1:-1;const cy=y+side*r;
        g.arc(240,cy,r,side>0?-Math.PI/2:Math.PI/2,side>0?Math.PI/2:3*Math.PI/2);y+=2*side*r;}
      g.strokeStyle=gold;g.lineWidth=2.4;g.stroke();dot(240,134,4,cyan);break;
    }
    case 'prism': {
      path('M232 42L326 218H143Z',cyan,2.8,'#223f4a');
      const entryY=140,entryX=232-89*(entryY-42)/176;
      const normalIn=Math.atan2(89,176),normalOut=-Math.atan2(94,176),incident=-.27;
      line(32,entryY+(32-entryX)*Math.tan(incident),entryX,entryY,ink,4);
      const colors=['#f3897e','#f6b76e','#dbd079','#82c9aa','#72bada','#a394d8'];
      for(let i=0;i<colors.length;i++){
        const index=1.49+i*.013;
        const inside=normalIn+Math.asin(Math.sin(incident-normalIn)/index);
        const slope=Math.tan(inside),face=94/176;
        const x=(232+face*(entryY-42-entryX*slope))/(1-face*slope), y=entryY+(x-entryX)*slope;
        const outside=normalOut+Math.asin(index*Math.sin(inside-normalOut));
        line(entryX,entryY,x,y,ink,3);
        line(x,y,450,y+(450-x)*Math.tan(outside),colors[i],2.6);
      }
      break;
    }
    case 'eclipse': {
      // Common external tangents enclose the umbra. Internal tangents bound the penumbra.
      const center=135,sun=65,moon=183,sunRadius=27,moonRadius=18,far=435;
      function tangent(sign,side) {
        const nx=(sunRadius-sign*moonRadius)/(moon-sun), ny=side*Math.sqrt(1-nx*nx);
        const x1=sun+sunRadius*nx,y1=center+sunRadius*ny;
        const x2=moon+sign*moonRadius*nx,y2=center+sign*moonRadius*ny;
        return {x:x1,y:y1,at:x=>y1+(x-x1)*(y2-y1)/(x2-x1)};
      }
      const inner=[tangent(1,-1),tangent(1,1)],outer=[tangent(-1,1),tangent(-1,-1)];
      function shade(pair,color) {
        g.beginPath();g.moveTo(moon,pair[0].at(moon));g.lineTo(far,pair[0].at(far));
        g.lineTo(far,pair[1].at(far));g.lineTo(moon,pair[1].at(moon));g.closePath();g.fillStyle=color;g.fill();
      }
      shade(outer,'#435561');shade(inner,'#15212b');
      for(const ray of [...inner,...outer])line(ray.x,ray.y,far,ray.at(far),dim,1.4);
      dot(sun,center,sunRadius,gold);dot(moon,center,moonRadius,ink);
      dot(330,135,32,cyan);
      g.save();g.beginPath();g.arc(330,135,32,0,tau);g.clip();shade(inner,'#294753');
      path('M330 103 A32 32 0 0 1 330 167 Q350 135 330 103Z',null,0,'#224350');g.restore();
      break;
    }
    case 'pendulum': {
      line(182,45,298,45,ink,5);const x=240,y=48,l=148;
      curve(t=>[x+l*Math.sin((t-.5)*1.3),y+l*Math.cos((t-.5)*1.3)],dim,1.8);
      for(const [a,c,w] of [[-.63,dim,2],[0,dim,2],[.61,ink,3.5]]){
        const u=x+l*Math.sin(a),v=y+l*Math.cos(a);line(x,y,u,v,c,w);dot(u,v,a===.61?14:9,a===.61?gold:c);
      }dot(x,y,5,ink);break;
    }
    case 'ripples': {
      for(let j=1;j<=8;j++){const r=19*j;for(const x of [170,306])ellipse(x,135,r,r,j%2?cyan:dim,j%2?2.2:1.2);}
      dot(170,135,6,gold);dot(306,135,6,gold);break;
    }
  }
}
