// Narration. Two interchangeable engines behind one interface:
//   - "tts":  browser speech synthesis, paragraph by paragraph (works today, no files needed)
//   - "file": a recorded audio file with per-paragraph timestamps from data/audio.json
// If data/audio.json has an entry for a chapter, the recording is used; otherwise TTS.
import { get, set } from "./store.js";
import { chapter, wiki, narrationText, splitSentences } from "./data.js";

const synth = "speechSynthesis" in window ? window.speechSynthesis : null;
export const ttsSupported = !!synth;

const listeners = { para: new Set(), sentence: new Set(), state: new Set(), chapterchange: new Set() };
export const on = (ev, f) => (listeners[ev].add(f), () => listeners[ev].delete(f));
const emit = (ev, ...a) => listeners[ev].forEach((f) => f(...a));

let ch = 0, items = [], pos = 0, sIdx = 0, state = "stopped", token = 0, sleepTimer = 0, sleepEnd = false, wake = null;
let audio = null;

export const status = () => ({ ch, pos, count: items.length, state, mode: audio ? "file" : "tts", block: items[pos]?.i ?? -1 });

function setState(s) { state = s; emit("state", status()); updateWake(); }
async function updateWake() {
  try {
    if (state === "playing" && "wakeLock" in navigator && !wake) wake = await navigator.wakeLock.request("screen");
    else if (state !== "playing" && wake) { await wake.release(); wake = null; }
  } catch { wake = null; }
}

export function voices() {
  return synth ? synth.getVoices().filter((v) => /^en/i.test(v.lang)).sort((a, b) => a.name.localeCompare(b.name)) : [];
}

function chunkify(text) {
  const sentences = text.match(/[^.!?…]+[.!?…]+["')\]]*\s*|[^.!?…]+$/g) || [text];
  const out = [];
  for (const s of sentences) {
    if (s.length <= 220) { out.push(s.trim()); continue; }
    let cur = "";
    for (const part of s.split(/(?<=[,;:—])\s+/)) {
      if ((cur + " " + part).length > 220 && cur) { out.push(cur.trim()); cur = part; } else cur += " " + part;
    }
    if (cur.trim()) out.push(cur.trim());
  }
  return out.filter(Boolean);
}

/** Prepare a chapter for narration (doesn't start playing). */
export function load(n, startBlock = 0) {
  stopEngines();
  const c = chapter(n); if (!c) return false;
  ch = n;
  const rec = wiki.audio?.[String(n)];
  if (rec?.src) {
    audio = new Audio(rec.src); audio.preload = "metadata";
    const keys = Object.keys(rec.marks).map(Number).sort((a, b) => a - b);
    items = keys.map((i) => ({ i, at: rec.marks[i] }));
    audio.addEventListener("timeupdate", onTime);
    audio.addEventListener("ended", chapterEnded);
  } else {
    audio = null;
    items = [{ i: -1, sents: [`Chapter ${n}. ${c.title}.`] }];
    c.blocks.forEach((b, i) => { if (b.t === "p") items.push({ i, sents: splitSentences(b.x).map(narrationText) }); });
  }
  pos = Math.max(0, items.findIndex((it) => it.i >= startBlock)); sIdx = 0;
  setState("paused");
  emit("para", ch, items[pos]?.i ?? -1);
  return true;
}

function onTime() {
  if (!audio) return;
  let k = 0;
  while (k + 1 < items.length && audio.currentTime >= items[k + 1].at) k++;
  if (k !== pos) { pos = k; emit("para", ch, items[pos].i); }
  emit("state", status());
}

function stopEngines() {
  token++;
  if (synth) synth.cancel();
  if (audio) { audio.pause(); audio.removeEventListener("timeupdate", onTime); audio.removeEventListener("ended", chapterEnded); audio = null; }
}

function speakItem(startS = 0) {
  if (!synth) return;
  const my = ++token;
  synth.cancel();
  const it = items[pos]; if (!it) return;
  sIdx = startS;
  emit("para", ch, it.i);
  const chunks = [];
  it.sents.forEach((t, s) => { if (s >= startS) chunkify(t).forEach((c) => chunks.push({ t: c, s })); });
  let k = 0, lastS = -1;
  const v = voices().find((v) => v.name === get().voice);
  const next = () => {
    if (my !== token) return;
    if (k >= chunks.length) return itemDone();
    const c = chunks[k++];
    if (c.s !== lastS) { lastS = c.s; sIdx = c.s; emit("sentence", ch, it.i, c.s); }
    const u = new SpeechSynthesisUtterance(c.t);
    if (v) u.voice = v;
    u.lang = v?.lang || "en-US";
    u.rate = get().rate;
    u.onend = next;
    u.onerror = (e) => { if (my === token && e.error !== "interrupted" && e.error !== "canceled") next(); };
    synth.speak(u);
  };
  next();
}

function itemDone() {
  if (pos + 1 < items.length) { pos++; sIdx = 0; emit("state", status()); speakItem(0); }
  else chapterEnded();
}

function chapterEnded() {
  const nextCh = chapter(ch + 1);
  if (sleepEnd) { sleepEnd = false; setSleep("0"); stop(); return; }
  if (get().autoadvance && nextCh) {
    const cur = ch;
    load(ch + 1, -1); emit("chapterchange", cur + 1);
    play();
  } else setState("paused");
}

export function play(startS) {
  if (!items.length) return;
  if (audio) audio.play().catch(() => setState("paused")); else speakItem(startS ?? sIdx);
  setState("playing");
}
export function pause() {
  if (audio) audio.pause(); else { token++; synth?.cancel(); }
  setState("paused");
}
export const toggle = () => (state === "playing" ? pause() : play());
export function seek(delta) {
  if (!items.length) return;
  pos = Math.min(items.length - 1, Math.max(0, pos + delta)); sIdx = 0;
  if (audio) audio.currentTime = items[pos].at;
  else if (state === "playing") speakItem(0);
  emit("para", ch, items[pos].i); emit("state", status());
}
export function jumpToBlock(block, s = 0) {
  const k = items.findIndex((it) => it.i >= block);
  if (k >= 0) { pos = k; sIdx = s; if (audio) audio.currentTime = items[k].at; else if (state === "playing") speakItem(s); emit("para", ch, items[pos].i); emit("state", status()); }
}
export function stop() { stopEngines(); items = []; ch = 0; pos = 0; setState("stopped"); }
export function setRate(r) { set({ rate: r }); if (audio) audio.playbackRate = r; else if (state === "playing") speakItem(sIdx); }
export function setSleep(v) {
  clearTimeout(sleepTimer); sleepEnd = v === "end";
  if (v && v !== "0" && v !== "end") sleepTimer = setTimeout(() => { pause(); }, Number(v) * 60000);
}

if ("mediaSession" in navigator) {
  const ms = navigator.mediaSession;
  ms.setActionHandler?.("play", play); ms.setActionHandler?.("pause", pause);
  ms.setActionHandler?.("nexttrack", () => seek(1)); ms.setActionHandler?.("previoustrack", () => seek(-1));
}
