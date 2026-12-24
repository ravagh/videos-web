import React, {useMemo} from 'react';
import {AbsoluteFill, Easing, interpolate, random, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {fitText, textWidth, useFonts} from '../lib/fonts';
import {paginate} from '../lib/captions';
import {clamp, easeIn, easeOut} from '../lib/theme';

/* Meridian Blue: investimento em comércio exterior. Todos os tempos `o(x)` estão em segundos da narração ORIGINAL
   e são convertidos para a voz final por timing.segs (ver build/voz.py). */
type Pt = [number, number];
type Props = {
  timing: {tempo: number; segs: number[][]; words: {text: string; startMs: number; endMs: number}[]};
  map: {countries: {name: string; d: string}[]; route: Pt[]; miami: Pt; brasil: Pt};
};
export const meta = {width: 1080, height: 1920, fps: 30, seconds: 60, defaultProps: {timing: {tempo: 1, segs: [[0, 99, 0]], words: []}, map: {countries: [], route: [[0, 0]], miami: [0, 0], brasil: [0, 0]}}};

const NAVY = '#002C59', DEEP = '#001B3A', BLUE = '#1F7AE0', SKY = '#6EC3FF', ICE = '#EAF5FF', YEL = '#FFC928', CORAL = '#FF5E4D', MINT = '#21C28B', WOOD = '#B9713A', SKIN = ['#8D5A3B', '#E3A77C', '#C98559'];
const F = 'Archivo Black';
const L = 9; // traço padrão

type Ctx = {t: number; o: (x: number) => number; pop: (at: number) => number; go: (a: number, b: number, from?: number, to?: number, e?: (n: number) => number) => number};
const C = React.createContext<Ctx>(null as unknown as Ctx);
const useC = () => React.useContext(C);

/* ---------- peças ---------- */
const G: React.FC<{x?: number; y?: number; s?: number; sx?: number; r?: number; o?: number; children?: React.ReactNode}> = ({x = 0, y = 0, s = 1, sx = 1, r = 0, o = 1, children}) =>
  o <= 0 || s <= 0.001 ? null : <g transform={`translate(${x} ${y}) rotate(${r}) scale(${s * sx} ${s})`} opacity={o}>{children}</g>;

const Txt: React.FC<{x: number; y: number; size: number; fill?: string; stroke?: string; sw?: number; shadow?: string; anchor?: 'start' | 'middle' | 'end'; font?: string; weight?: number; w?: number; children: string}> =
  ({x, y, size, fill = '#fff', stroke, sw = 0, shadow, anchor = 'middle', font = F, weight = 400, w, children}) => {
    const fs = w ? Math.min(size, size * w / textWidth(children, font, weight, size)) : size;
    const p = {x, y, textAnchor: anchor, fontFamily: `"${font}"`, fontWeight: weight, fontSize: fs, strokeLinejoin: 'round' as const, paintOrder: 'stroke'};
    return <>{shadow ? <text {...p} x={x + fs * 0.05} y={y + fs * 0.07} fill={shadow} stroke={shadow} strokeWidth={sw}>{children}</text> : null}<text {...p} fill={fill} stroke={stroke} strokeWidth={sw}>{children}</text></>;
  };

/** Título: cada linha entra no seu tempo, com mola. */
const Title: React.FC<{lines: {t: string; at: number; fill?: string; max?: number}[]; y?: number; fill?: string; shadow?: string; gap?: number; sw?: number}> = ({lines, y = 250, fill = '#fff', shadow = NAVY, gap = 0.98, sw = 0}) => {
  const {pop} = useC();
  let cy = y;
  return <>{lines.map((l, i) => {
    const size = fitText(l.t.replace(/ /g, '\u00a0'), {font: F, weight: 400, width: 860, max: l.max ?? 170});
    cy += size * gap;
    const p = pop(l.at);
    return <G key={i} x={540} y={cy - size * 0.36} s={p} r={(1 - p) * (i % 2 ? 8 : -8)}><Txt x={0} y={size * 0.36} size={size} fill={l.fill ?? fill} shadow={shadow} stroke={sw ? NAVY : undefined} sw={sw}>{l.t}</Txt></G>;
  })}</>;
};

const Pill: React.FC<{x: number; y: number; at: number; text: string; bg?: string; fg?: string; size?: number; r?: number; icon?: React.ReactNode}> = ({x, y, at, text, bg = YEL, fg = NAVY, size = 52, r = 0, icon}) => {
  const {pop} = useC();
  const w = textWidth(text, F, 400, size) + size * 1.3 + (icon ? size * 1.35 : 0), h = size * 1.75;
  return <G x={x} y={y} s={pop(at)} r={r}>
    <rect x={-w / 2 + 9} y={-h / 2 + 11} width={w} height={h} rx={h * 0.3} fill={NAVY} />
    <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={h * 0.3} fill={bg} stroke={NAVY} strokeWidth={L} />
    {icon ? <g transform={`translate(${-w / 2 + size * 1.05} 0)`}>{icon}</g> : null}
    <Txt x={icon ? size * 0.62 : 0} y={size * 0.36} size={size} fill={fg}>{text}</Txt>
  </G>;
};

const Check: React.FC<{s?: number; bg?: string}> = ({s = 1, bg = MINT}) => <g transform={`scale(${s})`}><circle r={34} fill={bg} stroke={NAVY} strokeWidth={8} /><path d="M-15 1 L-4 13 L17 -12" fill="none" stroke="#fff" strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" /></g>;

const Coin: React.FC<{r?: number; label?: string; fill?: string; inner?: string}> = ({r = 100, label = '$', fill = YEL, inner = '#FFE07A'}) => <g>
  <circle cx={r * 0.07} cy={r * 0.09} r={r} fill={NAVY} /><circle r={r} fill={fill} stroke={NAVY} strokeWidth={Math.max(6, r * 0.08)} />
  <circle r={r * 0.74} fill={inner} stroke={NAVY} strokeWidth={Math.max(3, r * 0.04)} />
  <Txt x={0} y={r * (label.length > 1 ? 0.27 : 0.4)} size={r * (label.length > 1 ? 0.76 : 1.1)} fill={NAVY}>{label}</Txt></g>;

const M_D = 'M6 5H86L144 102L203 5H283V62H268V198H283V255H184V198H199V134L144 225L90 134V198H105V255H6V198H21V62H6Z';
const B_D = 'M291 5H446L486 45V109L470 126L486 142V215L446 255H291V198H306V62H291ZM375 62V97H409L417 89V70L409 62ZM375 154V198H409L417 190V162L409 154Z';
const Logo: React.FC<{w: number; fill?: string; m?: number; b?: number}> = ({w, fill = '#fff', m = 1, b = 1}) => <g transform={`scale(${w / 480})`} fill={fill} fillRule="evenodd">
  <g transform={`translate(${(1 - m) * -900} 0)`}><path d={M_D} transform="translate(-246 -130)" /></g><g transform={`translate(${(1 - b) * 900} 0)`}><path d={B_D} transform="translate(-246 -130)" /></g></g>;

/** Cofre = o patrimônio da pessoa. */
const Safe: React.FC<{s?: number; spin?: number; worry?: boolean}> = ({s = 1, spin = 0}) => <g transform={`scale(${s})`} stroke={NAVY} strokeWidth={L} strokeLinejoin="round">
  <rect x={-118} y={118} width={46} height={26} fill={DEEP} /><rect x={72} y={118} width={46} height={26} fill={DEEP} />
  <rect x={-150} y={-130} width={300} height={255} rx={26} fill={BLUE} /><rect x={-118} y={-98} width={236} height={190} rx={14} fill={SKY} />
  <rect x={-162} y={-70} width={26} height={48} rx={8} fill={YEL} /><rect x={-162} y={20} width={26} height={48} rx={8} fill={YEL} />
  <g transform={`rotate(${spin})`}><circle r={56} fill={ICE} />{[0, 60, 120].map((a) => <path key={a} d="M0 -46 V46" transform={`rotate(${a})`} strokeWidth={8} />)}<circle r={20} fill={YEL} /></g>
</g>;

const Container: React.FC<{w?: number; h?: number; fill?: string; label?: string; ribs?: number; logo?: boolean}> = ({w = 400, h = 200, fill = YEL, label, ribs = 9, logo}) => <g stroke={NAVY} strokeWidth={L} strokeLinejoin="round">
  <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={8} fill={fill} />
  {Array.from({length: ribs}, (_, i) => <path key={i} d={`M${-w / 2 + (w * (i + 1)) / (ribs + 1)} ${-h / 2 + 16} V${h / 2 - 16}`} strokeWidth={5} opacity={0.35} />)}
  {label ? <g stroke="none"><Txt x={0} y={h * 0.16} size={h * 0.44} w={w * 0.8} fill={NAVY} stroke={fill} sw={26}>{label}</Txt></g> : null}
  {logo ? <g stroke="none"><rect x={-h * 0.62} y={-h * 0.34} width={h * 1.24} height={h * 0.68} fill={fill} /><Logo w={h * 1.02} fill={NAVY} /></g> : null}
</g>;

const Drum: React.FC<{s?: number; fill?: string}> = ({s = 1, fill = YEL}) => <g transform={`scale(${s})`} stroke={NAVY} strokeWidth={L} strokeLinejoin="round">
  <path d="M-55 -70 V72 Q0 100 55 72 V-70" fill={fill} /><ellipse cy={-70} rx={55} ry={19} fill="#FFE99A" /><path d="M-55 -22 Q0 6 55 -22 M-55 26 Q0 54 55 26" fill="none" strokeWidth={7} />
  <path d="M0 -14 C16 8 20 18 0 26 C-20 18 -16 8 0 -14Z" transform="translate(0 10)" fill={NAVY} stroke="none" /></g>;

const Ship: React.FC<{s?: number; sx?: number; cargo?: number; flag?: boolean; smoke?: boolean; hero?: number}> = ({s = 1, sx = 1, cargo = 9, smoke = true, hero = 0}) => {
  const {t} = useC();
  const cols = [YEL, ICE, CORAL, SKY, YEL, MINT, ICE, YEL, SKY];
  return <g transform={`scale(${s * sx} ${s})`} stroke={NAVY} strokeWidth={L} strokeLinejoin="round">
    {smoke ? [0, 1, 2].map((i) => { const k = (t * 0.8 + i / 3) % 1; return <circle key={i} cx={-232 - k * 90} cy={-215 - k * 95} r={14 + k * 26} fill="#fff" strokeWidth={6} opacity={1 - k} />; }) : null}
    <rect x={-250} y={-205} width={40} height={90} fill={CORAL} /><rect x={-290} y={-135} width={130} height={140} fill="#fff" /><rect x={-272} y={-112} width={94} height={32} rx={6} fill={SKY} />
    {Array.from({length: cargo}, (_, i) => { const c = i % 4, r = Math.floor(i / 4); return <rect key={i} x={-140 + c * 92 + (r === 2 ? 46 : 0)} y={-56 - r * 58} width={92} height={58} fill={cols[i % 9]} strokeWidth={7} />; })}
    {hero ? <g transform="translate(44 -57)" opacity={hero}><Container w={276} h={104} label="$" ribs={7} /></g> : null}
    <path d="M-330 0 H330 L268 112 Q262 122 250 122 H-270 Q-286 122 -290 108 Z" fill={BLUE} /><path d="M-318 40 H308" stroke="#fff" strokeWidth={12} />
    <g stroke="none"><g transform={`translate(-20 82) scale(${sx} 1)`}><Logo w={104} /></g></g>
  </g>;
};

/** Mar em camadas. */
const Sea: React.FC<{y: number; c1?: string; c2?: string; c3?: string; front?: boolean; back?: boolean; speed?: number}> = ({y, c1 = '#48A9F5', c2 = BLUE, c3 = NAVY, front = true, back = true, speed = 1}) => {
  const {t} = useC();
  const wave = (yy: number, amp: number, len: number, off: number) => { let d = `M-300 2100 V${yy}`; const x0 = -300 - (((off % (2 * len)) + 2 * len) % (2 * len)); d += ` H${x0}`; for (let x = x0, k = 0; x < 1500; x += len, k++) d += ` q${len / 2} ${k % 2 ? amp : -amp} ${len} 0`; return d + ' V2100 Z'; };
  return <g stroke={NAVY} strokeWidth={L}>
    {back ? <path d={wave(y, 36, 150, t * 70 * speed)} fill={c1} /> : null}
    {front ? <><path d={wave(y + 66, 40, 180, -t * 100 * speed)} fill={c2} /><path d={wave(y + 200, 44, 220, t * 130 * speed)} fill={c3} /></> : null}
  </g>;
};

const Bg: React.FC<{c: string; rays?: string; dots?: string; cx?: number; cy?: number}> = ({c, rays, dots, cx = 540, cy = 800}) => {
  const {t} = useC();
  const id = 'd' + (dots ?? '').replace('#', '');
  return <><rect x={-200} y={-200} width={1480} height={2320} fill={c} />
    {rays ? <g transform={`translate(${cx} ${cy}) rotate(${t * 5})`} fill={rays}>{Array.from({length: 12}, (_, i) => <path key={i} d="M0 0 L-190 -1900 H190 Z" transform={`rotate(${i * 30})`} />)}</g> : null}
    {dots ? <><defs><pattern id={id} width={44} height={44} patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx={22} cy={22} r={7} fill={dots} /></pattern></defs><rect x={-200} y={-200} width={1480} height={2320} fill={`url(#${id})`} /></> : null}</>;
};

const Burst: React.FC<{x: number; y: number; at: number; r?: number; c?: string; n?: number}> = ({x, y, at, r = 260, c = '#fff', n = 12}) => {
  const {t, go} = useC();
  if (t < at || t > at + 0.5) return null;
  const a = go(at, at + 0.45, 0.3, 1), b = go(at + 0.05, at + 0.5, 0.3, 1);
  return <g transform={`translate(${x} ${y})`} stroke={c} strokeWidth={16} strokeLinecap="round">{Array.from({length: n}, (_, i) => { const g = (i / n) * Math.PI * 2; return <path key={i} d={`M${Math.cos(g) * r * b} ${Math.sin(g) * r * b} L${Math.cos(g) * r * a} ${Math.sin(g) * r * a}`} />; })}</g>;
};

const Person: React.FC<{h?: number; shirt: string; skin: string; hair: string; kind: 'avo' | 'mae' | 'filho'; armUp?: number}> = ({h = 1, shirt, skin, hair, kind, armUp = 0}) => <g transform={`scale(${h})`} stroke={NAVY} strokeWidth={L / h} strokeLinejoin="round" strokeLinecap="round">
  {kind === 'mae' ? <path d="M-74 -330 Q-86 -190 -66 -200 H66 Q86 -190 74 -330 Z" fill={hair} /> : null}
  <path d="M-46 0 V-90 H46 V0 H8 V-60 H-8 V0 Z" fill={NAVY} /><path d="M-78 -70 V-170 Q-78 -218 -30 -218 H30 Q78 -218 78 -170 V-70 Z" fill={shirt} />
  <g transform={`translate(66 -184) rotate(${-armUp * 100})`}><path d="M0 0 V96" strokeWidth={46 / h ** 0} /><path d="M0 0 V96" stroke={shirt} strokeWidth={28} /><circle cy={108} r={18} fill={skin} strokeWidth={7} /></g>
  <circle cy={-292} r={74} fill={skin} />
  {kind === 'avo' ? <><path d="M-76 -300 Q-84 -250 -62 -262 M76 -300 Q84 -250 62 -262" stroke="#fff" strokeWidth={24} /><path d="M-34 -262 Q0 -286 34 -262" stroke="#fff" strokeWidth={18} /><circle cx={-27} cy={-302} r={21} fill="none" strokeWidth={6} /><circle cx={27} cy={-302} r={21} fill="none" strokeWidth={6} /></> : null}
  {kind === 'mae' ? <path d="M-76 -292 Q-70 -372 0 -372 Q70 -372 76 -292 Q20 -300 -10 -346 Q-30 -304 -76 -292Z" fill={hair} /> : null}
  {kind === 'filho' ? <path d="M-76 -300 Q-74 -376 0 -374 Q72 -376 76 -300 L44 -326 L18 -308 L-8 -328 L-36 -306 Z" fill={hair} /> : null}
  <g fill={NAVY} stroke="none"><circle cx={-26} cy={-300} r={7.5} /><circle cx={26} cy={-300} r={7.5} /></g><path d="M-20 -260 Q0 -240 20 -260" fill="none" strokeWidth={7} />
</g>;

const Hook: React.FC<{len?: number}> = ({len = 1800}) => <g stroke={NAVY} strokeLinecap="round" strokeLinejoin="round"><path d={`M0 ${-len} V-120`} strokeWidth={12} /><rect x={-56} y={-126} width={112} height={56} rx={12} fill={YEL} strokeWidth={L} /><path d="M0 -70 V-34 M0 -34 a30 30 0 1 1 -32 30" fill="none" strokeWidth={20} /></g>;

/* ---------- cenas ---------- */
const Tower: React.FC<{tilt: number; safeUp?: number; safeR?: number; fall?: number}> = ({tilt, safeUp = 0, safeR = 0, fall = 0}) => {
  const lay = [{w: 210, h: 104}, {w: 330, h: 104}];
  return <g transform={`translate(540 1262) rotate(${tilt})`} stroke={NAVY} strokeWidth={L} strokeLinejoin="round">
    <g transform={`rotate(${fall * -50}) translate(${-fall * 90} ${fall * 30})`}><rect x={-lay[0].w / 2} y={-104} width={lay[0].w} height={104} rx={14} fill={MINT} /><g stroke="none"><Txt x={0} y={-34} size={46} fill={NAVY}>R$</Txt></g></g>
    <g transform={`translate(${fall * 230} ${-104 + fall * 110}) rotate(${fall * 78})`}><rect x={-165} y={-104} width={330} height={104} rx={14} fill="#fff" /><g stroke="none"><Txt x={0} y={-34} size={48} fill={NAVY}>1 PAÍS</Txt></g></g>
    <g transform={`translate(0 ${-208 - 144 * 1.18 - safeUp}) rotate(${safeR})`}><Safe s={1.18} spin={tilt * 9} /><g transform="translate(0 -216)"><rect x={-236} y={-46} width={472} height={78} rx={18} fill={NAVY} /><g stroke="none"><Txt x={0} y={12} size={46}>SEU PATRIMÔNIO</Txt></g><path d="M-22 32 L0 58 L22 32Z" fill={NAVY} strokeWidth={2} /></g></g>
  </g>;
};

const S1: React.FC = () => {
  const {t, o, pop, go} = useC();
  const risk = o(4.82), hook = o(5.5), lift = o(6.36);
  const amp = interpolate(t, [0, o(3.8), risk, hook], [2.2, 5, 9, 7], clamp);
  const up = go(lift, lift + 0.75, 0, 1500, easeIn), held = t > lift - 0.1;
  const tilt = held ? 0 : Math.sin(t * 5.4) * amp;
  const hy = interpolate(t, [hook, lift - 0.12], [-500, 540], {...clamp, easing: easeOut});
  const danger = t >= risk && t < lift;
  return <>
    <Bg c={t >= risk ? CORAL : YEL} rays={t >= risk ? '#FF7768' : '#FFD658'} cy={900} />
    <rect x={-20} y={1262} width={1120} height={700} fill={NAVY} />
    <ellipse cx={540} cy={1290} rx={300} ry={16} fill={DEEP} />
    {danger ? <Title lines={[{t: 'É UM RISCO', at: risk, max: 170}]} y={230} /> : t < risk ?
      <Title fill={NAVY} shadow="#fff" lines={[{t: 'TUDO NO', at: -1, max: 120}, {t: 'MESMO PAÍS?', at: -1, max: 140}]} y={215} /> : null}
    <Tower tilt={tilt} safeUp={up} fall={go(lift, lift + 0.5, 0, 1, Easing.in(Easing.quad))} />
    {danger ? [[-1, 150], [1, 930]].map(([k, x]) => <G key={x} x={x} y={760} s={0.85 * pop(risk + 0.12)} r={Number(k) * 10}><path d="M0 -76 L84 70 H-84 Z" fill={YEL} stroke={NAVY} strokeWidth={12} strokeLinejoin="round" /><Txt x={0} y={52} size={100} fill={NAVY}>!</Txt></G>) : null}
    <g transform={`translate(540 ${(held ? 540 - up : hy) + 40})`}><Hook /></g>
  </>;
};

const S2: React.FC = () => {
  const {t, o, pop, go} = useC();
  const usd = o(9.14), cot = o(10.3);
  const small = go(o(8.45), o(8.45) + 0.4, 0, 1);
  const inX = go(o(7.2), o(7.2) + 0.35);
  const drop = go(cot - 0.3, cot, 0, 1, easeIn);
  return <><Bg c={NAVY} rays="#063A70" cy={760} />
    <G x={540} y={interpolate(small, [0, 1], [700, 275])} s={interpolate(small, [0, 1], [1, 0.3])}><Logo w={700} m={inX} b={inX} /></G>
    <Burst x={540} y={700} at={o(7.2) + 0.3} r={520} c={YEL} n={16} />
    {t < o(8.45) + 0.1 ? <G x={540} y={990} s={pop(o(7.7))}><Txt x={0} y={0} size={104} w={820}>MERIDIAN BLUE</Txt></G> : null}
    {t >= usd - 0.1 && drop < 1 ? <><G x={540} y={760 + drop * 60} s={pop(usd - 0.06) * (1 - drop * 0.7)} sx={Math.cos(go(usd, usd + 0.7, Math.PI * 2, 0))}><Coin r={230} /></G>
      <G x={540} y={1130} s={pop(usd + 0.1) * (1 - drop)}><Txt x={0} y={0} size={110}>EM DÓLAR</Txt></G></> : null}
    {t >= cot - 0.05 ? <>
      <Title y={395} lines={[{t: 'COTAS DE OPERAÇÕES', at: cot, max: 120}, {t: 'REAIS', at: o(11.26), fill: YEL, max: 170}]} shadow={DEEP} />
      <G x={540} y={960}>
        <rect x={-412} y={-212} width={840} height={450} rx={18} fill={DEEP} />
        <rect x={-424} y={-228} width={848} height={456} rx={18} fill={BLUE} stroke="#fff" strokeWidth={L} />
        {Array.from({length: 12}, (_, i) => { const c = i % 4, r = Math.floor(i / 4), mine = i === 6; const p = pop(cot + 0.04 * i + (mine ? 0.35 : 0)); const x = -306 + c * 204, y = -140 + r * 140;
          return <G key={i} x={x} y={y} s={p * (mine ? 1.16 + Math.sin(t * 7) * 0.025 : 1)}><rect x={-92} y={-60} width={184} height={120} rx={12} fill={mine ? YEL : SKY} stroke={mine ? '#fff' : NAVY} strokeWidth={mine ? 11 : 7} />
            {mine ? <Txt x={0} y={13} size={36} w={148} fill={NAVY}>SUA COTA</Txt> : <Txt x={0} y={24} size={64} fill={BLUE}>$</Txt>}</G>; }).sort((a, b) => Number(a.key === '6') - Number(b.key === '6'))}
      </G>
      <Pill x={540} y={1240} at={o(12.04)} text="NEGOCIAÇÃO JÁ FECHADA" bg={MINT} fg="#fff" size={46} r={-3} icon={<Check s={0.8} bg={NAVY} />} />
    </> : null}
  </>;
};

const S3: React.FC<{map: Props['map']}> = ({map}) => {
  const {t, o, pop, go} = useC();
  const a = o(14.75), b = o(18.35);
  const k = interpolate(t, [a, b], [0, 1], {...clamp, easing: Easing.inOut(Easing.quad)});
  const {len, tot} = useMemo(() => { const len = [0]; for (let i = 1; i < map.route.length; i++) len.push(len[i - 1] + Math.hypot(map.route[i][0] - map.route[i - 1][0], map.route[i][1] - map.route[i - 1][1])); return {len, tot: len[len.length - 1]}; }, [map]);
  const at = (q: number): Pt => { const s = Math.max(0, Math.min(1, q)) * tot; let i = 1; while (i < len.length - 1 && len[i] < s) i++; const f = (s - len[i - 1]) / Math.max(0.001, len[i] - len[i - 1]); const A = map.route[i - 1], B = map.route[i]; return [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f]; };
  const p = at(k), z = interpolate(k, [0, 0.35, 0.7, 1], [1.75, 1.25, 1.35, 2.1], clamp) * (1 + go(o(14.1), o(14.8), 0.25, 0));
  const cam = {x: p[0] + interpolate(k, [0, 1], [-95, 20], clamp), y: p[1] + interpolate(k, [0, 0.5, 1], [-40, 40, 40], clamp)};
  const dir = interpolate(at(k + 0.03)[0] - at(k - 0.03)[0], [-12, 12], [-1, 1], clamp);
  const S = (q: Pt): Pt => [540 + (q[0] - cam.x) * z, 830 + (q[1] - cam.y) * z];
  const [sx, sy] = S(p), mi = S(map.miami), br = S(map.brasil);
  const path = 'M' + map.route.map((q) => q.join(' ')).join('L');
  const arr = o(18.44), luc = o(19.9);
  return <><Bg c="#48A9F5" dots="#5CB6F8" />
    <g transform={`translate(540 830) scale(${z}) translate(${-cam.x} ${-cam.y})`}>
      <g transform="translate(5 7)" fill={NAVY} opacity={0.35}>{map.countries.map((c, i) => <path key={i} d={c.d} />)}</g>
      <g stroke={NAVY} strokeLinejoin="round">{map.countries.map((c, i) => <path key={i} d={c.d} strokeWidth={(c.name === 'Brazil' || c.name.startsWith('United States of') ? 5 : 2.2) / z * 1.4} fill={c.name === 'Brazil' ? YEL : c.name.startsWith('United States of') ? '#fff' : '#BFE3FF'} />)}</g>
      <path d={path} fill="none" stroke={NAVY} strokeWidth={5} strokeDasharray="3 13" strokeLinecap="round" opacity={0.7} />
      <path d={path} fill="none" stroke={NAVY} strokeWidth={13} strokeDasharray={`${tot * k} ${tot * 2}`} strokeLinecap="round" /><path d={path} fill="none" stroke={CORAL} strokeWidth={7} strokeDasharray={`${tot * k} ${tot * 2}`} strokeLinecap="round" />
    </g>
    <G x={br[0]} y={br[1]} s={pop(o(14.5))}><Txt x={0} y={0} size={92} fill={NAVY}>BRASIL</Txt></G>
    {t >= arr - 0.05 ? <G x={mi[0]} y={mi[1]} s={pop(arr)}>{[0, 1].map((i) => { const q = ((t - arr) * 0.9 + i / 2) % 1; return <circle key={i} r={30 + q * 150} fill="none" stroke="#fff" strokeWidth={12} opacity={1 - q} />; })}
      <path d="M0 0 C-22 -52 -78 -84 -78 -146 A78 78 0 1 1 78 -146 C78 -84 22 -52 0 0Z" fill={CORAL} stroke={NAVY} strokeWidth={12} /><circle cy={-146} r={32} fill="#fff" stroke={NAVY} strokeWidth={9} /></G> : null}
    <G x={sx + interpolate(k, [0.9, 1], [0, 105], clamp)} y={sy + Math.sin(t * 6) * 5} s={0.52 * pop(o(14.4))} r={Math.sin(t * 5) * 3}><Ship sx={dir} /></G>
    {t < arr ? <Pill x={540} y={330} at={o(15.3)} text="ÓLEO DE SOJA" size={74} icon={<g transform="translate(4 -4) scale(.6)"><Drum fill="#fff" /></g>} /> : null}
    {t >= arr && t < luc - 0.05 ? <Title y={230} sw={26} lines={[{t: 'MIAMI, EUA', at: arr, max: 150}]} /> : null}
    {t >= luc - 0.05 ? <>{Array.from({length: 14}, (_, i) => { const q = (t - luc - i * 0.025) / 1.1; if (q < 0 || q > 1.4) return null; const g = random(`c${i}`) * 900 - 450; return <G key={i} x={mi[0] + g * q} y={mi[1] - 100 - 900 * q * (1 - q * 0.95) * (0.65 + random(`h${i}`) * 0.5)} s={0.5 + random(`s${i}`) * 0.4} sx={Math.cos(q * 9 + i)}><Coin r={62} /></G>; })}<Title y={215} sw={24} gap={1.04} lines={[{t: 'VOCÊ PARTICIPA', at: luc - 0.05, max: 110}, {t: 'DOS LUCROS', at: luc + 0.12, fill: YEL, max: 150}]} /></> : null}
  </>;
};

const Galley: React.FC = () => { const {t} = useC(); return <g stroke={NAVY} strokeWidth={L} strokeLinejoin="round" strokeLinecap="round"><path d="M0 -30 V-380" strokeWidth={18} /><path d="M-170 -350 H170 Q140 -220 170 -110 H-170 Q-140 -220 -170 -350Z" fill={ICE} /><path d="M-60 -346 Q-44 -220 -60 -112 M60 -346 Q44 -220 60 -112" stroke={CORAL} strokeWidth={30} fill="none" />
  {[-150, -75, 0, 75, 150].map((x) => <path key={x} d="M0 0 L-60 130" transform={`translate(${x} 40) rotate(${Math.sin(t * 7) * 16})`} strokeWidth={13} />)}
  <path d="M-330 -90 Q-290 -20 -230 -14 H230 Q300 -20 310 -120 Q350 -40 270 70 Q240 104 190 104 H-190 Q-290 90 -330 -90Z" fill={WOOD} /><path d="M-262 30 H270" strokeWidth={8} /><circle cx={258} cy={22} r={13} fill="#fff" /></g>; };
const Caravel: React.FC = () => <g stroke={NAVY} strokeWidth={L} strokeLinejoin="round" strokeLinecap="round"><path d="M-120 -40 V-360 M70 -40 V-420" strokeWidth={16} />
  <path d="M-40 -390 H190 Q230 -310 190 -230 H-40 Q0 -310 -40 -390Z M-60 -220 H210 Q250 -140 210 -60 H-60 Q-10 -140 -60 -220Z" fill={ICE} /><path d="M-120 -350 Q-210 -190 -270 -90 H-100 Q-80 -220 -120 -350Z" fill={YEL} /><path d="M70 -420 L150 -446 L70 -470Z" fill={CORAL} />
  <path d="M-310 -110 H-190 V-30 H210 L330 -90 Q310 104 200 104 H-220 Q-300 90 -310 -110Z" fill={WOOD} /><path d="M-300 30 H290" strokeWidth={8} /></g>;

const S4: React.FC = () => {
  const {t, o, pop} = useC();
  const c = [o(20.72), o(21.45), o(22.4)], i = t < c[1] ? 0 : t < c[2] ? 1 : 2;
  const bob = Math.sin(t * 4) * 10, r = Math.sin(t * 3.1) * 3;
  const n = Math.round(interpolate(t, [o(20.75), o(23.5)], [0, 2000], {...clamp, easing: Easing.inOut(Easing.quad)}));
  const bg = [YEL, '#FF9A5C', SKY][i];
  const bump = 1 + (t > o(23.5) ? 0.14 * Math.exp(-(t - o(23.5)) * 7) : 0);
  return <><Bg c={bg} rays={['#FFD658', '#FFAE7A', '#8AD0FF'][i]} cy={1000} />
    <circle cx={820} cy={760} r={92} fill={['#fff', YEL, YEL][i]} stroke={NAVY} strokeWidth={L} />
    <G x={540} y={300}><Txt x={0} y={26} size={74} fill={NAVY}>HÁ MAIS DE</Txt></G>
    <G x={540} y={470} s={bump}><Txt x={0} y={75} size={236} shadow={NAVY} stroke={NAVY} sw={18}>{n.toLocaleString('pt-BR', {useGrouping: 'always'} as never)}</Txt></G>
    <G x={540} y={640} s={pop(o(23.6))}><Txt x={0} y={24} size={104} fill={NAVY}>ANOS</Txt></G>
    <Sea y={1130} front={false} />
    <G x={540} y={1080 + bob} s={(i === 2 ? 1.12 : 1.05) * (0.6 + 0.4 * pop(c[i]))} r={r}>{i === 0 ? <Galley /> : i === 1 ? <Caravel /> : <Ship />}</G>
    <Sea y={1110} back={false} />
  </>;
};

const S5: React.FC = () => {
  const {t, o, pop, go} = useC();
  const dive = go(o(26.3), o(27.1), 0, 1, Easing.inOut(Easing.cubic));
  const cam = interpolate(dive, [0, 1], [0, 690]);
  const W0 = 1150;
  return <><g transform={`translate(0 ${-cam})`}>
    <rect y={-100} width={1080} height={1400} fill={SKY} /><g fill="#fff" stroke={NAVY} strokeWidth={L}><path d="M90 640 q-60 0 -60 -50 q0 -50 60 -46 q20 -60 84 -44 q60 -10 70 46 q60 0 56 48 q-4 46 -60 46Z" transform={`translate(${t * 12 - 300} 0)`} /><path d="M90 640 q-60 0 -60 -50 q0 -50 60 -46 q20 -60 84 -44 q60 -10 70 46 q60 0 56 48 q-4 46 -60 46Z" transform={`translate(${1100 - t * 14} -60) scale(.8 1)`} /></g>
    <Sea y={W0 - 10} front={false} c1="#48A9F5" />
    <path d="M540 720 L640 850 L700 880 L770 1150 H300 L370 950 L440 900 Z" fill="#fff" stroke={NAVY} strokeWidth={12} strokeLinejoin="round" /><path d="M540 720 L560 880 L520 960 L590 1150 H770 L700 880 L640 850Z" fill="#CFE8FA" />
    <rect x={-20} y={W0} width={1120} height={1700} fill={BLUE} /><rect x={-20} y={W0 + 700} width={1120} height={1000} fill={NAVY} opacity={0.45} />
    <path d={`M${230} ${W0} H${850} L${960} ${W0 + 210} L${900} ${W0 + 480} L${760} ${W0 + 760} L${590} ${W0 + 1010} L${470} ${W0 + 990} L${270} ${W0 + 720} L${130} ${W0 + 400} L${140} ${W0 + 170} Z`} fill={ICE} stroke={NAVY} strokeWidth={12} strokeLinejoin="round" />
    <path d={`M${850} ${W0} L${960} ${W0 + 210} L${900} ${W0 + 480} L${760} ${W0 + 760} L${590} ${W0 + 1010} L${650} ${W0 + 620} L${790} ${W0 + 330} L${720} ${W0} Z`} fill="#B9DDF7" />
    <path d={`M-20 ${W0} H1100`} stroke={NAVY} strokeWidth={12} /><path d={`M-20 ${W0 + 13} H1100`} stroke="#fff" strokeWidth={8} opacity={0.7} />
    <G x={540} y={700 + Math.sin(t * 4) * 6} s={pop(o(24.9))}><Coin r={98} /></G>
    <Pill x={540} y={1010} at={o(25.2)} text="RENTABILIDADE" size={56} />
    {dive > 0 ? <><Title y={W0 + 95} gap={1.05} fill={NAVY} shadow="#8CC6F2" lines={[{t: 'MUITO ALÉM', at: o(26.5), max: 94}]} />
      <Pill x={540} y={W0 + 360} at={o(27.2)} text="BLINDAGEM" size={62} bg={YEL} r={-3} /><Pill x={545} y={W0 + 505} at={o(27.7)} text="PROTEÇÃO" size={62} bg="#fff" r={2} /><Pill x={530} y={W0 + 650} at={o(28.25)} text="SUCESSÃO" size={62} bg={MINT} fg="#fff" r={-2} /></> : null}
    {Array.from({length: 9}, (_, i) => { const q = (t * 0.35 + random(`b${i}`)) % 1; const x = random(`x${i}`) > 0.5 ? 960 + random(`y${i}`) * 90 : 30 + random(`y${i}`) * 80; return <circle key={i} cx={x} cy={W0 + 1200 - q * 1150} r={10 + random(`r${i}`) * 14} fill="none" stroke="#fff" strokeWidth={5} opacity={0.6} />; })}
  </g>
  {dive < 0.6 ? <g opacity={1 - dive / 0.6}><Title y={225} fill={NAVY} shadow="#fff" lines={[{t: 'A VERDADEIRA', at: o(25.1), max: 100}, {t: 'VANTAGEM', at: o(25.7), max: 170}]} /></g> : null}
  </>;
};

const SH = [['M0 -330 C-100 -270 -190 -250 -290 -250 V0 H0 Z', -1, -1], ['M0 -330 C100 -270 190 -250 290 -250 V0 H0 Z', 1, -1], ['M-290 0 C-290 190 -160 300 0 370 V0 Z', -1, 1], ['M290 0 C290 190 160 300 0 370 V0 Z', 1, 1]] as const;
const S6: React.FC = () => {
  const {t, o, pop, go} = useC();
  const ats = [o(31.6), o(32.86), o(33.12), o(33.8)], lock = o(34.38), atk = o(36.36);
  const j = o(38.5), e = o(39.4), hit = t >= atk;
  const shake = (h: number) => t > h && t < h + 0.35 ? Math.sin((t - h) * 70) * 12 * (1 - (t - h) / 0.35) : 0;
  const sx = shake(j) - shake(e);
  const proj = (at: number, side: number) => { const k = go(at - 0.55, at, 0, 1, Easing.in(Easing.quad)), b = go(at, at + 0.7, 0, 1); return {x: 540 + side * (interpolate(k, [0, 1], [820, 345]) + b * 480), y: interpolate(k, [0, 1], [560, 800]) + (b > 0 ? -260 * b + 640 * b * b : 0), r: side * (k * 200 + b * 400), show: t > at - 0.55 && b < 1}; };
  const pj = proj(j, -1), pe = proj(e, 1);
  const spin = t * 40;
  return <><Bg c={hit ? NAVY : ICE} rays={hit ? '#063A70' : '#D8ECFD'} cy={860} />
    {!hit ? <G x={540} y={860} s={pop(o(29.6)) * 1.0}><circle r={420} fill={SKY} stroke={NAVY} strokeWidth={L} /><g fill="none" stroke="#fff" strokeWidth={9} opacity={0.9}>{[0, 45, 90, 135].map((q) => <ellipse key={q} rx={Math.abs(Math.cos(((q + spin) * Math.PI) / 180)) * 415} ry={415} />)}<path d="M-415 0 H415 M-355 -215 H355 M-355 215 H355" /></g></G> : null}
    {hit ? [0, 1].map((i) => { const q = (t * 0.7 + i / 2) % 1; return <circle key={i} cx={540} cy={860} r={340 + q * 260} fill="none" stroke={SKY} strokeWidth={12} opacity={1 - q} />; }) : null}
    <g transform={`translate(${540 + sx} 860)`}>{SH.map(([d, dx, dy], i) => { const p = go(ats[i] - 0.25, ats[i], 0, 1, easeIn); return p <= 0 ? null : <path key={i} d={d} transform={`translate(${dx * (1 - p) * 700} ${dy * (1 - p) * 700})`} fill={i % 3 ? BLUE : '#2F8CF2'} stroke={NAVY} strokeWidth={12} strokeLinejoin="round" />; })}
      {t > lock ? <path d="M0 -330 C-100 -270 -190 -250 -290 -250 V0 C-290 190 -160 300 0 370 C160 300 290 190 290 0 V-250 C190 -250 100 -270 0 -330Z" fill="none" stroke={YEL} strokeWidth={24} strokeLinejoin="round" /> : null}
      <G s={0.96 * pop(o(29.15)) * (1 + (t > lock ? 0.15 * Math.exp(-(t - lock) * 8) : 0))} y={-6}><Safe spin={go(lock, lock + 0.5, 0, 180)} /></G></g>
    <Burst x={540} y={860} at={lock} r={520} c={YEL} n={16} /><Burst x={210} y={810} at={j} r={190} c={YEL} /><Burst x={870} y={810} at={e} r={190} c={YEL} />
    {pj.show ? <G x={pj.x} y={pj.y} r={pj.r}><g stroke={NAVY} strokeWidth={L} strokeLinejoin="round"><rect x={-16} y={-10} width={32} height={190} rx={12} fill={WOOD} /><rect x={-90} y={-70} width={180} height={92} rx={14} fill={CORAL} /><path d="M-52 -70 V22 M52 -70 V22" /></g></G> : null}
    {pe.show ? <G x={pe.x} y={pe.y} r={pe.r}><g stroke={NAVY} strokeWidth={L} strokeLinejoin="round"><path d="M-46 -60 V-96 H46 V-60" fill="none" strokeWidth={16} /><rect x={-104} y={-62} width={208} height={150} rx={18} fill={CORAL} /><path d="M-104 6 H104" /><rect x={-20} y={-12} width={40} height={36} fill={YEL} /></g></G> : null}
    {!hit ? (t < ats[0] - 0.1 ? <Title y={215} fill={NAVY} shadow="#fff" lines={[{t: 'SEU CAPITAL', at: o(30.4), max: 120}]} /> : <Title y={205} fill={NAVY} shadow="#fff" lines={[{t: 'BLINDAGEM', at: o(33.8), max: 140}, {t: 'PATRIMONIAL', at: o(34.38), max: 130}]} />) :
      <Title y={205} shadow={DEEP} lines={[{t: 'PROTEGIDO DE', at: atk, max: 90}, {t: 'IMPREVISTOS', at: o(38.0), fill: YEL, max: 140}]} />}
    <Pill x={300} y={1235} at={j} text="JURÍDICOS" size={46} bg="#fff" r={-3} /><Pill x={745} y={1235} at={e} text="EMPRESARIAIS" size={46} bg="#fff" r={3} />
  </>;
};

const S7: React.FC = () => {
  const {t, o, pop, go} = useC();
  const h1 = o(42.54), h2 = o(43.9), X = [235, 545, 840], hs = [1.22, 1.2, 0.88], Y = 1262;
  const a = go(h1 - 0.25, h1 + 0.3, 0, 1, Easing.inOut(Easing.quad)), b = go(h2 - 0.25, h2 + 0.3, 0, 1, Easing.inOut(Easing.quad));
  const kx = X[0] + 95 + (X[1] - X[0]) * a + (X[2] - X[1] - 125) * b, ky = 940 - Math.sin(a * Math.PI) * 190 - Math.sin(b * Math.PI) * 190 - b * 75;
  const jump = Math.abs(Math.sin(Math.max(0, t - h2 - 0.2) * 7)) * 34 * (t > h2 + 0.2 ? 1 : 0);
  return <><Bg c={MINT} rays="#3BD09D" cy={1000} />
    <G x={540} y={860 + go(o(40.75), o(41.3), 800, 0)}><path d="M-440 402 V-60 L0 -330 L440 -60 V402Z" fill="#fff" stroke={NAVY} strokeWidth={14} strokeLinejoin="round" /><path d="M-490 -30 L0 -334 L490 -30" fill="none" stroke={NAVY} strokeWidth={64} strokeLinecap="round" strokeLinejoin="round" /><path d="M-490 -30 L0 -334 L490 -30" fill="none" stroke={YEL} strokeWidth={42} strokeLinecap="round" strokeLinejoin="round" /></G>
    <rect x={-20} y={Y} width={1120} height={700} fill={NAVY} />
    <G x={X[0]} y={Y} s={pop(o(41.2))}><Person kind="avo" h={hs[0]} shirt={BLUE} skin={SKIN[1]} hair="#fff" armUp={0.75 - a * 0.75} /></G>
    <G x={X[1]} y={Y} s={pop(o(41.4))}><Person kind="mae" h={hs[1]} shirt={CORAL} skin={SKIN[2]} hair="#4A2A1A" armUp={0.75 * a * (1 - b)} /></G>
    <G x={X[2]} y={Y - jump} s={pop(o(41.6))}><Person kind="filho" h={hs[2]} shirt={YEL} skin={SKIN[1]} hair="#4A2A1A" armUp={1.65 * b} /></G>
    <G x={kx + 30} y={ky + 15 - jump} s={0.42 * pop(o(41.84))} r={Math.sin(a * Math.PI) * 14 - Math.sin(b * Math.PI) * 14}><Safe /></G>
    <Title y={205} lines={[{t: 'SUCESSÃO', at: h1, max: 150}, {t: 'ÁGIL E SEGURA', at: o(43.4), fill: YEL, max: 120}]} />
  </>;
};

const S8: React.FC = () => {
  const {t, o, pop, go} = useC();
  const hit = o(48.95), open = o(49.5);
  const d = go(hit - 0.22, hit, 0, 1, easeIn), sh = t > hit && t < hit + 0.4 ? Math.sin((t - hit) * 60) * 22 * (1 - (t - hit) / 0.4) : 0;
  const q = pop(o(46.05)), op = go(open, open + 0.45);
  return <><Bg c={t < hit ? NAVY : YEL} rays={t < hit ? '#063A70' : '#FFD658'} cy={900} />
    <g transform={`translate(0 ${sh})`}>
      <rect x={-20} y={1225} width={1120} height={800} fill={t < hit ? DEEP : NAVY} />
      {t < hit ? <><Title y={215} shadow={DEEP} lines={[{t: 'QUAL É A', at: o(47.5), max: 120}, {t: 'GARANTIA?', at: o(47.95), fill: YEL, max: 170}]} />
        <G x={540} y={1190} s={q} r={Math.sin(t * 6) * 6}><Txt x={0} y={0} size={680} fill={YEL} shadow={DEEP}>?</Txt></G></> :
        <Title y={225} fill={NAVY} shadow="#fff" lines={[{t: 'A PRÓPRIA', at: hit, max: 120}, {t: 'MERCADORIA', at: o(49.4), max: 160}]} />}
      {d > 0 ? <G x={540} y={interpolate(d, [0, 1], [-500, 915])}><g stroke={NAVY} strokeWidth={12} strokeLinejoin="round"><rect x={-400} y={-290} width={800} height={600} rx={12} fill={BLUE} /><rect x={-350} y={-240} width={700} height={520} fill={DEEP} /></g>
        {[[-215, 160], [0, 160], [215, 160], [-108, -45], [108, -45]].map(([x, y], i) => <G key={i} x={x} y={y + 22} s={1.32 * (0.7 + 0.3 * pop(open + 0.08 + i * 0.06))}><Drum fill={i % 2 ? '#fff' : YEL} /></G>)}
        {[-1, 1].map((s) => <g key={s} transform={`translate(${s * 350} 20) scale(${s * (1 - op * 1.42)} 1)`} stroke={NAVY} strokeWidth={12} strokeLinejoin="round"><rect x={-350} y={-260} width={350} height={520} fill={SKY} /><path d="M-270 -230 V230 M-190 -230 V230 M-110 -230 V230" strokeWidth={7} opacity={0.5} /><path d="M-310 -200 V200" strokeWidth={14} /></g>)}
      </G> : null}
      <Burst x={540} y={1200} at={hit} r={640} c="#fff" n={18} />
    </g></>;
};

const S9: React.FC = () => {
  const {t, o, pop, go} = useC();
  const p0 = pop(o(50.7));
  const rows: [string, number][] = [['PARTICIPAÇÃO DIRETA', o(52.36)], ['CARGA COM SEGURO', o(54.7)], ['COMPRADOR DEFINIDO', o(55.66)]];
  const put = go(o(50.94), o(51.6), 0, 1, Easing.inOut(Easing.cubic));
  const bar = go(o(51.6), o(56.9), 0.55, 1, Easing.inOut(Easing.quad));
  return <><Bg c={BLUE} dots="#2C87EA" />
    <Title y={205} lines={[{t: 'SEU APORTE', at: o(50.9), max: 130}]} shadow={NAVY} />
    <G x={540} y={850 + (1 - p0) * 900} r={-2 + (1 - p0) * 10}>
      <rect x={-396} y={-436} width={824} height={900} rx={30} fill={NAVY} /><rect x={-412} y={-456} width={824} height={900} rx={30} fill="#fff" stroke={NAVY} strokeWidth={12} />
      <path d="M-412 -300 V-426 Q-412 -456 -382 -456 H382 Q412 -456 412 -426 V-300 Z" fill={NAVY} />
      <G x={-300} y={-378}><Logo w={140} /></G><Txt x={-200} y={-388} size={40} anchor="start">OPERAÇÃO</Txt><Txt x={-200} y={-338} size={34} anchor="start" fill={YEL}>BRASIL → MIAMI</Txt>
      {rows.map(([s, at], i) => { const on = t >= at; return <g key={s} transform={`translate(0 ${-205 + i * 130})`}><rect x={-370} y={-52} width={740} height={106} rx={20} fill={on ? '#DDF7EC' : ICE} stroke={on ? NAVY : '#B9D6EE'} strokeWidth={6} /><circle cx={-312} r={32} fill="#fff" stroke="#B9D6EE" strokeWidth={6} /><G x={-312} s={pop(at) * 1.12}><Check /></G><Txt x={-256} y={16} size={45} w={590} anchor="start" fill={on ? NAVY : '#8FB0CC'}>{s}</Txt></g>; })}
      <Txt x={-370} y={214} size={36} anchor="start" fill={NAVY}>CAPTAÇÃO DO EMBARQUE</Txt>
      <rect x={-370} y={240} width={740} height={76} rx={38} fill={ICE} stroke={NAVY} strokeWidth={9} /><rect x={-362} y={248} width={724 * bar} height={60} rx={30} fill={YEL} />
      <Txt x={0} y={388} size={34} fill={BLUE}>{bar > 0.995 ? 'PRONTO PARA EMBARCAR' : 'AGUARDANDO O FIM DA CAPTAÇÃO'}</Txt>
      {t < o(51.7) ? <G x={interpolate(put, [0, 1], [360, -362 + 724 * 0.55 - 40])} y={interpolate(put, [0, 1], [760, 278]) - Math.sin(put * Math.PI) * 160} s={(1.2 - put * 0.85) * pop(o(50.8))}><Coin r={110} /></G> : null}
    </G>
    <Burst x={540} y={1125} at={o(56.9)} r={430} c={YEL} n={16} />
  </>;
};

const S10: React.FC = () => {
  const {t, o, pop, go} = useC();
  const s0 = o(57.3), low = go(o(57.7), o(59.2), 0, 1, Easing.inOut(Easing.cubic)), on = t >= o(59.2), sail = go(o(60.6), o(63.6), 0, 1, Easing.in(Easing.quad));
  const y = interpolate(low, [0, 1], [560, 931]), bob = Math.sin(t * 4) * 7;
  const seg = o(60.82);
  const hy = on ? interpolate(t, [o(59.4), o(60.1)], [y, -100], {...clamp, easing: easeIn}) : y;
  const hyTop = hy - 60;
  return <><Bg c={SKY} rays="#86CEFF" cy={1000} />
    <circle cx={190} cy={690} r={84} fill={YEL} stroke={NAVY} strokeWidth={L} />
    <g stroke={NAVY} strokeWidth={L} strokeLinejoin="round" transform={`translate(${go(o(60.6), o(62), 0, 1) * 700} 0)`}><path d="M905 1300 V470 H965 V1300Z" fill={CORAL} /><path d="M340 470 H1100 V530 H340Z" fill={CORAL} /><path d="M400 470 L935 432 L1100 460" fill="none" strokeWidth={14} />{[620, 740, 860, 980, 1100].map((q) => <path key={q} d={`M905 ${q} L965 ${q + 70}`} />)}</g>
    <Sea y={1130} front={false} />
    {!on || t < o(60.1) ? <g><path d={`M584 530 V${hyTop}`} stroke={NAVY} strokeWidth={12} /><rect x={534} y={hyTop - 40} width={100} height={40} rx={8} fill={YEL} stroke={NAVY} strokeWidth={L} opacity={hyTop > 560 ? 1 : 0} /></g> : null}
    <G x={540 + sail * -60} y={1000 + bob} s={1.0 + sail * 0.12} r={Math.sin(t * 3) * 1.4}><Ship cargo={0} hero={on ? 1 : 0} smoke={t > o(60.2)} />
      <G x={-30} y={-160} s={pop(o(61.26))}><g transform="translate(96 -170) scale(.46)" ><path d="M0 -330 C-100 -270 -190 -250 -290 -250 V0 C-290 190 -160 300 0 370 C160 300 290 190 290 0 V-250 C190 -250 100 -270 0 -330Z" fill={MINT} stroke={NAVY} strokeWidth={22} strokeLinejoin="round" /><path d="M-120 10 L-30 110 L130 -90" fill="none" stroke="#fff" strokeWidth={56} strokeLinecap="round" strokeLinejoin="round" /></g></G></G>
    {!on ? <G x={584} y={y + 12}><Container w={276} h={104} label="$" ribs={7} /></G> : null}
    <Sea y={1112} back={false} speed={1 + sail} />
    {t < seg - 0.05 ? <Title y={205} fill={NAVY} shadow="#fff" lines={[{t: 'SEU DINHEIRO NA', at: s0 + 0.1, max: 90}, {t: 'ECONOMIA REAL', at: o(59.3), max: 120}]} /> : <Title y={205} fill={NAVY} shadow="#fff" lines={[{t: 'SEGURANÇA JURÍDICA', at: seg, max: 100}, {t: 'INTERNACIONAL', at: o(61.98), max: 120}]} />}
  </>;
};

const S11: React.FC = () => {
  const {t, o} = useC();
  return <><Bg c={CORAL} rays="#FF7768" cy={900} /><rect x={-20} y={1262} width={1120} height={700} fill={NAVY} />
    <Title y={225} lines={[{t: 'PARE.', at: o(63.35), max: 220}]} /><Tower tilt={Math.sin(t * 6) * 8} /></>;
};

const S12: React.FC = () => {
  const {t, o, pop, go} = useC();
  const s0 = o(66.05), click = o(66.75), tap = t > click - 0.1 && t < click + 0.14 ? 0.92 : 1;
  const cx = go(s0 + 0.05, click - 0.05, 1180, 770), cy = go(s0 + 0.05, click - 0.05, 1500, 880);
  const pulse = t > click + 0.6 ? 1 + Math.sin((t - click) * 6) * 0.022 : 1;
  const ship = interpolate(t, [s0, 60], [120, 640]);
  return <><Bg c={NAVY} rays="#063A70" cy={760} />
    <G x={540} y={345} s={pop(s0)}><Logo w={400} /></G><G x={540} y={520} s={pop(s0 + 0.1)}><Txt x={0} y={20} size={62} w={600}>MERIDIAN BLUE</Txt></G>
    {[0, 1].map((i) => { const q = (t - click - i * 0.18) / 0.7; return q > 0 && q < 1 ? <rect key={i} x={540 - 370 - q * 90} y={790 - 95 - q * 90} width={740 + q * 180} height={190 + q * 180} rx={95 + q * 90} fill="none" stroke={YEL} strokeWidth={14} opacity={1 - q} /> : null; })}
    <G x={540} y={790} s={pop(s0 + 0.15) * tap * pulse}><rect x={-358} y={-78} width={740} height={186} rx={93} fill={DEEP} /><rect x={-370} y={-95} width={740} height={186} rx={93} fill={YEL} stroke="#fff" strokeWidth={12} /><Txt x={0} y={33} size={98} fill={NAVY}>SAIBA MAIS</Txt></G>
    <G x={cx} y={cy} s={1.5 * tap * go(o(69.3), o(69.7), 1, 0)}><path d="M0 0 V96 L24 74 L42 114 L62 105 L44 66 H78 Z" fill="#fff" stroke={NAVY} strokeWidth={8} strokeLinejoin="round" /></G>
    <G x={540} y={990} s={pop(o(69.94))}><Txt x={0} y={0} size={60} w={800} fill="#fff">GARANTA SUA VAGA NO</Txt></G><G x={540} y={1085} s={pop(o(71.1))}><Txt x={0} y={0} size={84} w={830} fill={YEL}>PRÓXIMO EMBARQUE</Txt></G>
    <Sea y={1650} front={false} /><G x={ship} y={1628 + Math.sin(t * 4) * 6} s={0.5} r={Math.sin(t * 3) * 2}><Ship /></G><Sea y={1660} back={false} />
    <Txt x={540} y={1262} size={27} font="Inter" weight={600} fill="#BFD9F0">Investimentos envolvem riscos, inclusive de perda do capital.</Txt>
  </>;
};

/** Transição única do vídeo: uma onda sobe, cobre a tela e segue. O corte acontece com a tela coberta. */
const Wave: React.FC<{at: number}> = ({at}) => {
  const {t} = useC();
  const k = (t - at + 0.3) / 0.6;
  if (k <= 0 || k >= 1) return null;
  const e = Easing.inOut(Easing.quad)(k);
  return <>{[[SKY, 0], ['#fff', 150], [BLUE, 260]].map(([c, off], i) => {
    const top = interpolate(e, [0, 1], [2150, -2900]) + Number(off), bot = top + 2500 - Number(off) * 1.4; const s = (i % 2 ? 1 : -1) * 90; let d = `M-60 ${top}`; for (let x = 0; x < 4; x++) d += ` q150 ${x % 2 ? s : -s} 300 0`; d += ` V${bot}`; for (let x = 0; x < 4; x++) d += ` q-150 ${x % 2 ? -s : s} -300 0`;
    return <path key={i} d={d + 'Z'} fill={String(c)} stroke={NAVY} strokeWidth={L} />; })}</>;
};

const Subs: React.FC<{words: Props['timing']['words']}> = ({words}) => {
  const {t, pop} = useC();
  const pages = useMemo(() => paginate(words.map((w) => ({...w, timestampMs: null, confidence: null})), 3, 18), [words]);
  const pg = pages.find((p) => t >= p.start && t < p.end);
  if (!pg) return null;
  const tx = pg.words.map((w) => w.text.toUpperCase().replace(/[.,]$/, '')), gap = 26;
  let size = 76; const meas = (s: number) => tx.reduce((n, w) => n + textWidth(w, F, 400, s), 0) + gap * (tx.length - 1);
  if (meas(size) > 870) size *= 870 / meas(size);
  let x = 540 - meas(size) / 2;
  const p = pop(pg.start);
  return <G x={540} y={1400} s={0.8 + 0.2 * p}><g transform="translate(-540 0)">{tx.map((w, i) => { const ww = textWidth(w, F, 400, size), cx = x + ww / 2; x += ww + gap; const on = t >= pg.words[i].start && t < (pg.words[i + 1]?.start ?? pg.end);
    return <g key={i}>{on ? <rect x={cx - ww / 2 - 13} y={-size * 0.62} width={ww + 26} height={size * 1.2} rx={16} fill={YEL} stroke={NAVY} strokeWidth={8} /> : null}<Txt x={cx} y={size * 0.34} size={size} fill={on ? NAVY : '#fff'} stroke={on ? undefined : NAVY} sw={on ? 0 : 20}>{w}</Txt></g>; })}</g></G>;
};

export default function Meridian({timing, map}: Props) {
  const fonts = useFonts();
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const ctx = useMemo<Ctx>(() => ({
    t,
    o: (x) => { for (const [a, b, n] of timing.segs) { if (x < a) return n; if (x <= b) return n + (x - a) / timing.tempo; } return 59.2; },
    pop: (at) => { const f = (t - at) * fps; return f <= 0 ? 0 : f > 50 ? 1 : spring({frame: f, fps, config: {damping: 12, stiffness: 210, mass: 0.6}}); },
    go: (a, b, from = 0, to = 1, e = easeOut) => interpolate(t, [a, b], [from, to], {...clamp, easing: e}),
  }), [t, fps, timing]);
  if (!fonts) return null;
  const {o} = ctx;
  const cuts = [0, o(7.2), o(14.2), o(20.7), o(24.65), o(29.1), o(40.95), o(45.85), o(50.62), o(57.3), o(63.3), o(65.98), 99];
  const scenes = [<S1 />, <S2 />, <S3 map={map} />, <S4 />, <S5 />, <S6 />, <S7 />, <S8 />, <S9 />, <S10 />, <S11 />, <S12 />];
  const i = cuts.findIndex((c, n) => t >= c && t < cuts[n + 1]);
  return <AbsoluteFill style={{background: NAVY}}><C.Provider value={ctx}><svg width={1080} height={1920} viewBox="0 0 1080 1920">
    {React.cloneElement(scenes[i], {key: i})}
    {[1, 2, 4, 5, 7, 8, 9, 11].map((n) => <Wave key={n} at={cuts[n]} />)}
    <Subs words={timing.words} />
  </svg></C.Provider></AbsoluteFill>;
}
