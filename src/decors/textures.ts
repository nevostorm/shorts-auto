import * as THREE from "three";
import { random } from "remotion";

// Textures procédurales (dessinées en code) : aucun fichier externe, rendu identique partout.

const cache = new Map<string, THREE.CanvasTexture>();

const creer = (cle: string, l: number, h: number, dessin: (g: CanvasRenderingContext2D) => void, repet: [number, number]) => {
  const k = `${cle}-${repet.join("x")}`;
  const existante = cache.get(k);
  if (existante) return existante;
  const c = document.createElement("canvas");
  c.width = l;
  c.height = h;
  dessin(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(repet[0], repet[1]);
  t.anisotropy = 8;
  cache.set(k, t);
  return t;
};

/** Parquet à lames décalées. */
export const parquet = (repet: [number, number], teinte = "#c8945e") =>
  creer(`parquet${teinte}`, 512, 512, (g) => {
    const base = new THREE.Color(teinte);
    for (let r = 0; r < 8; r++) {
      const dec = (r % 2) * 128;
      for (let i = -1; i < 3; i++) {
        const v = 0.88 + random(`pq${r}${i}`) * 0.2;
        g.fillStyle = `#${base.clone().multiplyScalar(v).getHexString()}`;
        g.fillRect(i * 256 + dec, r * 64, 256, 64);
      }
      g.fillStyle = "rgba(0,0,0,0.18)";
      g.fillRect(0, r * 64, 512, 2);
      for (let i = -1; i < 3; i++) g.fillRect(i * 256 + dec, r * 64, 2, 64);
    }
  }, repet);

/** Carrelage en damier. */
export const damier = (repet: [number, number], a = "#f2f2f0", b = "#2f3440") =>
  creer(`damier${a}${b}`, 256, 256, (g) => {
    for (let x = 0; x < 2; x++)
      for (let y = 0; y < 2; y++) {
        g.fillStyle = (x + y) % 2 ? b : a;
        g.fillRect(x * 128, y * 128, 128, 128);
      }
    g.strokeStyle = "rgba(0,0,0,0.12)";
    g.lineWidth = 3;
    g.strokeRect(0, 0, 256, 256);
    g.strokeRect(0, 0, 128, 128);
    g.strokeRect(128, 128, 128, 128);
  }, repet);

/** Carrelage uni à joints. */
export const carrelage = (repet: [number, number], teinte = "#e9e4da") =>
  creer(`carrelage${teinte}`, 256, 256, (g) => {
    g.fillStyle = teinte;
    g.fillRect(0, 0, 256, 256);
    g.strokeStyle = "rgba(0,0,0,0.13)";
    g.lineWidth = 4;
    g.strokeRect(0, 0, 256, 256);
  }, repet);

/** Pavés de place publique. */
export const paves = (repet: [number, number], teinte = "#c9c2b5") =>
  creer(`paves${teinte}`, 512, 512, (g) => {
    const base = new THREE.Color(teinte);
    g.fillStyle = "#8f887c";
    g.fillRect(0, 0, 512, 512);
    for (let r = 0; r < 8; r++)
      for (let i = -1; i < 9; i++) {
        const v = 0.9 + random(`pv${r}${i}`) * 0.16;
        g.fillStyle = `#${base.clone().multiplyScalar(v).getHexString()}`;
        g.fillRect(i * 64 + (r % 2) * 32 + 3, r * 64 + 3, 58, 58);
      }
  }, repet);

/** Bitume légèrement granuleux. */
export const bitume = (repet: [number, number], teinte = "#5a5f68") =>
  creer(`bitume${teinte}`, 256, 256, (g) => {
    g.fillStyle = teinte;
    g.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 900; i++) {
      const v = random(`bt${i}`);
      g.fillStyle = v > 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.07)";
      g.fillRect(random(`bx${i}`) * 256, random(`by${i}`) * 256, 3, 3);
    }
  }, repet);

/** Moquette (chambre, cinéma). */
export const moquette = (repet: [number, number], teinte = "#7d3b3b") =>
  creer(`moquette${teinte}`, 128, 128, (g) => {
    g.fillStyle = teinte;
    g.fillRect(0, 0, 128, 128);
    for (let i = 0; i < 500; i++) {
      g.fillStyle = random(`mq${i}`) > 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.08)";
      g.fillRect(random(`mx${i}`) * 128, random(`my${i}`) * 128, 2, 2);
    }
  }, repet);
