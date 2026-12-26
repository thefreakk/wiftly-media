#!/usr/bin/env python3
"""Make a short upbeat instrumental (no voice) with no outside service.
Usage: python3 make_beat.py out.wav [seconds] [seed]
Different seeds give different keys, tempos and patterns."""
import sys, wave, random
import numpy as np

out = sys.argv[1]
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 15
rng = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
SR = 44100
bpm = rng.choice([104, 108, 112, 116])
beat = 60 / bpm
n = int(secs * SR)
mix = np.zeros(n)

def add(sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= n: return
    sig = sig[: n - i]
    mix[i:i + len(sig)] += sig * gain

def env(length, decay):
    t = np.arange(int(length * SR)) / SR
    return t, np.exp(-t * decay)

def kick():
    t, e = env(0.35, 14)
    return np.sin(2 * np.pi * (48 * t + 55 * (1 - np.exp(-t * 30)) / 30)) * e

def clap():
    t, e = env(0.18, 30)
    return np.random.default_rng(3).standard_normal(len(t)) * e * 0.6

def hat():
    t, e = env(0.05, 90)
    x = np.random.default_rng(5).standard_normal(len(t))
    return np.diff(x, prepend=0) * e * 0.35

def pluck(freq, length=0.45):
    t, e = env(length, 7)
    return (np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(4 * np.pi * freq * t) + 0.2 * np.sin(6 * np.pi * freq * t)) * e

def bass(freq, length):
    t, e = env(length, 3)
    return np.tanh(2.5 * np.sin(2 * np.pi * freq * t)) * e

root = rng.choice([196.0, 220.0, 246.94, 261.63])          # G3, A3, B3, C4
prog = rng.choice([[0, 9, 5, 7], [0, 5, 9, 7], [0, 7, 9, 5]])  # I vi IV V style moves
major = [0, 4, 7, 12, 16]
st = lambda s: 2 ** (s / 12)
kick_pat = rng.choice([[0, 1.5, 2, 3.5], [0, 0.75, 2, 2.75], [0, 2, 2.5, 3.5]])
arp = [rng.choice(range(5)) for _ in range(8)]

bars = int(secs / (4 * beat)) + 1
for b in range(bars):
    t0 = b * 4 * beat
    chord = root * st(prog[b % 4])
    for k in kick_pat: add(kick(), t0 + k * beat, 0.9)
    for c in (1, 3): add(clap(), t0 + c * beat, 0.5)
    for h in range(8): add(hat(), t0 + h * beat / 2, 0.5 if h % 2 else 0.3)
    add(bass(chord / 2, 2 * beat), t0, 0.35); add(bass(chord / 2, 1.5 * beat), t0 + 2.5 * beat, 0.3)
    for i, a in enumerate(arp): add(pluck(chord * st(major[a])), t0 + i * beat / 2, 0.22)

fade = int(0.8 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)
mix = np.tanh(mix * 1.2); mix /= max(1e-9, np.abs(mix).max()) / 0.9
with wave.open(out, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
