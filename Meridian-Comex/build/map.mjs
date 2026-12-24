// Gera build/map.json. Uso: node build/map.mjs <pasta com world-atlas e topojson-client instalados>
import {createRequire} from 'module'; import fs from 'fs'; import path from 'path';
const dir = path.resolve(process.argv[2]), req = createRequire(dir + '/x.js');
const topo = req('topojson-client');
const w = JSON.parse(fs.readFileSync(dir + '/node_modules/world-atlas/countries-50m.json'));
const S = 20; // px por grau de longitude
const merc = lat => Math.log(Math.tan(Math.PI / 4 + lat * Math.PI / 360)) * 180 / Math.PI;
const proj = ([lon, lat]) => [540 + (lon + 58) * S, 960 - merc(lat) * S];
// só os polígonos que podem aparecer no enquadramento (Américas)
const ok = r => { const x = r.map(c => c[0]), y = r.map(c => c[1]); return Math.min(...x) > -170 && Math.max(...x) < -25 && Math.max(...x) > -125 && Math.min(...y) < 62 && Math.max(...y) > -58; };
const line = r => 'M' + r.map(c => proj(c).map(v => v.toFixed(1)).join(' ')).join('L') + 'Z';
const countries = topo.feature(w, w.objects.countries).features.map(f => { const g = f.geometry; const ps = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
  return {name: f.properties.name, d: ps.filter(p => ok(p[0])).map(p => p.map(line).join('')).join('')}; }).filter(f => f.d);
const raw = [[-46.2,-24.2],[-44,-25],[-40.2,-23.8],[-37.6,-18],[-34.2,-10],[-33.9,-6],[-36,-2.5],[-43,2],[-50,7],[-56,12.5],[-60,17.3],[-66,19.8],[-72,20.9],[-75.2,21.6],[-78,23],[-79.7,24.4],[-79.9,25.7]].map(proj);
// Catmull-Rom densificada
const pts = []; for (let i = 0; i < raw.length - 1; i++) { const [a,b,c,d] = [raw[i-1]??raw[i], raw[i], raw[i+1], raw[i+2]??raw[i+1]];
  for (let k = 0; k < 12; k++) { const t = k/12; pts.push([0,1].map(j => +(0.5*((2*b[j])+(-a[j]+c[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(-a[j]+3*b[j]-3*c[j]+d[j])*t**3)).toFixed(1))); } }
pts.push(raw.at(-1).map(v => +v.toFixed(1)));
fs.writeFileSync(new URL('./map.json', import.meta.url), JSON.stringify({countries, route: pts, miami: proj([-80.2,25.8]), brasil: proj([-52,-10])}));
console.log(countries.length, pts[0], pts.at(-1));
