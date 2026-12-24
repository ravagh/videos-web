import {AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, random, useCurrentFrame, useVideoConfig} from 'remotion';
import {useFonts} from '../lib/fonts';
import {media} from '../lib/media';
import {clamp, easeOut} from '../lib/theme';

export const meta = {width: 1920, height: 1080, fps: 30, seconds: 1696 / 30, defaultProps: {scenes: [], phrases: []}};

type Scene = {src: string; from: number; to: number};
type Phrase = {words: {t: string; s: number}[]; from: number; to: number};

const GOLD = '#F6CD72';
const XF = 0.45; // duração da fusão entre cenas

const Shot = ({scene, index, first}: {scene: Scene; index: number; first: boolean}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = (scene.to - scene.from + XF) * fps;
  const p = interpolate(frame, [0, dur], [0, 1], clamp);
  const opacity = first ? 1 : interpolate(frame, [0, XF * fps], [0, 1], clamp);
  const isImage = /\.jpe?g$/.test(scene.src);
  const scale = isImage ? (index % 2 ? 1.16 - 0.1 * p : 1.06 + 0.1 * p) : 1.02 + 0.04 * p;
  const x = isImage ? (index % 4 < 2 ? 1 : -1) * (p - 0.5) * 30 : 0;
  const style = {width: '100%', height: '100%', objectFit: 'cover' as const, scale: String(scale), translate: `${x}px 0`};
  return (
    <AbsoluteFill style={{opacity}}>
      {isImage ? <Img src={media(scene.src)} style={style} /> : <OffthreadVideo muted src={media(scene.src)} style={style} />}
    </AbsoluteFill>
  );
};

const Snow = () => {
  const t = useCurrentFrame() / 30;
  return (
    <AbsoluteFill>
      {new Array(150).fill(0).map((_, i) => {
        const depth = random(`d${i}`);
        const size = 2.5 + depth * depth * 9;
        const y = ((random(`y${i}`) * 1140 + t * (28 + depth * 75)) % 1140) - 30;
        const x = ((random(`x${i}`) * 1960 + Math.sin(t * (0.5 + depth) + i) * 28 + t * 9) % 1960) - 20;
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: size, height: size, borderRadius: '50%',
          background: 'white', opacity: 0.25 + depth * 0.5, filter: `blur(${depth > 0.82 ? 2 : 0.5}px)`}} />;
      })}
    </AbsoluteFill>
  );
};

// cordão de luzes no topo, piscando devagar
const Lights = () => {
  const t = useCurrentFrame() / 30;
  const colors = ['#FF5A4F', GOLD, '#4FD08A', '#FFF1C9', '#6FB6FF'];
  const sag = (x: number) => 14 + Math.abs(Math.sin((x / 320) * Math.PI)) * 34;
  const path = new Array(193).fill(0).map((_, i) => `${i ? 'L' : 'M'}${i * 10} ${sag(i * 10)}`).join(' ');
  return (
    <svg width={1920} height={130} style={{position: 'absolute', top: 0}}>
      <path d={path} stroke="#12301f" strokeWidth={5} fill="none" />
      {new Array(30).fill(0).map((_, i) => {
        const x = 32 + i * 64;
        const on = 0.62 + 0.38 * Math.sin(t * 3 + i * 1.9);
        const c = colors[i % colors.length];
        return (
          <g key={i} transform={`translate(${x} ${sag(x)})`}>
            <circle cy={17} r={26} fill={c} opacity={0.2 * on} style={{filter: 'blur(9px)'}} />
            <rect x={-5} y={0} width={10} height={9} fill="#2b4b39" />
            <ellipse cy={20} rx={8} ry={12} fill={c} opacity={0.5 + 0.5 * on} />
          </g>
        );
      })}
    </svg>
  );
};

const Subtitle = ({phrase}: {phrase: Phrase}) => {
  const frame = useCurrentFrame();
  const t = phrase.from + frame / 30;
  const fade = Math.min(interpolate(t, [phrase.from, phrase.from + 0.2], [0, 1], clamp), interpolate(t, [phrase.to - 0.15, phrase.to], [1, 0], clamp));
  return (
    <div style={{position: 'absolute', left: 160, right: 160, bottom: 92, textAlign: 'center', opacity: fade,
      fontFamily: 'Playfair Display', fontWeight: 700, fontSize: 62, lineHeight: 1.25,
      textShadow: '0 3px 6px rgba(0,0,0,.95), 0 0 30px rgba(0,0,0,.85)'}}>
      {phrase.words.map((w, i) => {
        const next = phrase.words[i + 1]?.s ?? phrase.to;
        const active = t >= w.s - 0.05 && t < next - 0.05;
        const seen = t >= w.s - 0.05;
        return <span key={i} style={{color: active ? GOLD : '#FFF8EC', opacity: seen ? 1 : 0.72}}>{w.t} </span>;
      })}
    </div>
  );
};

// título grande no alto: entra subindo e sai suave
const Title = ({kicker, main, seconds}: {kicker: string; main: string; seconds: number}) => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  const inn = interpolate(t, [0.1, 0.9], [0, 1], {...clamp, easing: easeOut});
  const out = interpolate(t, [seconds - 0.5, seconds], [1, 0], clamp);
  return (
    <div style={{position: 'absolute', top: 150, width: '100%', textAlign: 'center', opacity: inn * out, translate: `0 ${(1 - inn) * 40}px`,
      textShadow: '0 4px 18px rgba(0,0,0,.9), 0 0 50px rgba(0,0,0,.6)'}}>
      <div style={{fontFamily: 'Montserrat', fontWeight: 700, fontSize: 34, letterSpacing: 14, color: '#FFF8EC', textTransform: 'uppercase'}}>{kicker}</div>
      <div style={{fontFamily: 'Caveat', fontWeight: 700, fontSize: 170, lineHeight: 1.05, color: GOLD}}>{main}</div>
    </div>
  );
};

const Star = ({size}: {size: number}) => (
  <svg width={size} height={size} viewBox="-50 -50 100 100" style={{filter: `drop-shadow(0 0 16px ${GOLD})`}}>
    <path d="M0-46 L11-14 L45-14 L18 6 L28 39 L0 19 L-28 39 L-18 6 L-45-14 L-11-14Z" fill={GOLD} />
  </svg>
);

const EndCard = () => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  const show = (at: number) => interpolate(t, [at, at + 0.7], [0, 1], {...clamp, easing: easeOut});
  const rise = (at: number) => ({opacity: show(at), translate: `0 ${(1 - show(at)) * 36}px`});
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', textAlign: 'center',
      background: `radial-gradient(ellipse at center, rgba(20,4,4,${0.72 * show(0)}) 0%, rgba(20,4,4,${0.5 * show(0)}) 100%)`,
      textShadow: '0 4px 22px rgba(0,0,0,.9)'}}>
      <div style={{...rise(0), rotate: `${(1 - show(0)) * -90}deg`}}><Star size={120} /></div>
      <div style={{...rise(0.15), fontFamily: 'Caveat', fontWeight: 700, fontSize: 250, lineHeight: 1, color: GOLD}}>Feliz Natal</div>
      <div style={{...rise(0.9), fontFamily: 'Playfair Display', fontWeight: 700, fontSize: 74, color: '#FFF8EC', marginTop: 10}}>e um próspero Ano Novo!</div>
      <div style={{...rise(1.5), fontFamily: 'Montserrat', fontWeight: 800, fontSize: 56, letterSpacing: 26, color: GOLD, marginTop: 34, paddingLeft: 26}}>2027</div>
    </AbsoluteFill>
  );
};

export default function Natal({scenes, phrases}: {scenes: Scene[]; phrases: Phrase[]}) {
  const fonts = useFonts();
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  if (!fonts) return null;
  const f = (s: number) => Math.round(s * fps);
  const end = scenes[scenes.length - 1].from;
  const black = Math.max(interpolate(frame, [0, 18], [1, 0], clamp), interpolate(frame, [durationInFrames - 15, durationInFrames - 1], [0, 1], clamp));
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {scenes.map((s, i) => (
        <Sequence key={s.src + i} from={f(s.from)} durationInFrames={f(s.to - s.from + XF)}>
          <Shot scene={s} index={i} first={i === 0} />
        </Sequence>
      ))}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 55%, rgba(25,5,5,.55) 100%)'}} />
      <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(10,2,2,.8) 0%, rgba(10,2,2,.35) 22%, transparent 40%)'}} />
      <Snow />
      <Lights />
      <Sequence from={f(0.2)} durationInFrames={f(3.8)}><Title kicker="Uma mensagem de" main="Natal" seconds={3.8} /></Sequence>
      <Sequence from={f(40.6)} durationInFrames={f(3.3)}><Title kicker="Que venha o" main="Ano Novo" seconds={3.3} /></Sequence>
      {phrases.filter((p) => p.from < end - 0.3).map((p, i) => (
        <Sequence key={i} from={f(p.from)} durationInFrames={f(p.to) - f(p.from)}><Subtitle phrase={p} /></Sequence>
      ))}
      <Sequence from={f(end)}><EndCard /></Sequence>
      <AbsoluteFill style={{background: '#000', opacity: black}} />
    </AbsoluteFill>
  );
}
