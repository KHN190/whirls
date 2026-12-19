#!/usr/bin/env python3
"""Build the whirls sample set: python3 tools/build.py <dir with piano/, violin/, fs/ and didg/ originals> <repo root>

Everything is mono, 16 bit, 44.1 kHz. Levels (see level()): every pitched note has the same loudest-400-ms RMS, every
percussion hit the same loudest-50-ms RMS, and nothing peaks above -1 dBFS. No compression, no limiting: one gain per file.
"""
import sys, os, re, json, glob
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfiltfilt

SRC, OUT = sys.argv[1:3]
SR = 44100
PITCHED_RMS, HIT_RMS, PEAK = -20.0, -15.0, -1.0
db = lambda x: 20 * np.log10(max(x, 1e-9))

def load(path):
    x, sr = sf.read(path, dtype='float64', always_2d=True)
    x = x.mean(axis=1)
    if sr != SR: x = resample_poly(x, SR, sr)
    return x - x.mean()

def env(x, ms=10):
    n = int(SR * ms / 1000); k = np.ones(n) / n
    return np.sqrt(np.convolve(x * x, k, 'same'))

def onset(x, frac=.02, pre=.004):
    e = env(x, 5); i = int(np.argmax(e > e.max() * frac))
    return max(i - int(pre * SR), 0)

def fades(x, a_ms, f_s):
    a = int(SR * a_ms / 1000); f = min(int(SR * f_s), len(x))
    x = x.copy(); x[:a] *= np.linspace(0, 1, a); x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
    return x

def win_rms(x, win_s):
    n = min(int(SR * win_s), len(x)); c = np.cumsum(np.concatenate([[0], x * x]))
    return np.sqrt(((c[n:] - c[:-n]) / n).max())

def level(x, target, win_s):
    g = 10 ** ((target - db(win_rms(x, win_s))) / 20)
    g = min(g, 10 ** (PEAK / 20) / np.abs(x).max())      # the peak ceiling wins over the loudness target
    return x * g

REPORT = []
def write(rel, x, kind):
    p = os.path.join(OUT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    sf.write(p, x, SR, subtype='PCM_16')
    REPORT.append((rel, len(x) / SR, db(np.abs(x).max()), db(win_rms(x, .4 if kind == 'p' else .05))))

NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def midi(name):   # VCSL/VSCO octave numbers: C4 = 60, sharps written 's'
    m = re.match(r'([A-G])(s?)(-?\d)$', name); return NOTE[m[1]] + (1 if m[2] else 0) + 12 * (int(m[3]) + 1)
def key(m): return ['c', 'cs', 'd', 'ds', 'e', 'f', 'fs', 'g', 'gs', 'a', 'as', 'b'][m % 12] + str(m // 12 - 1)

J = {}
def pitched(name, files, cut, a_ms=2, f_s=1.2, start=None, lowpass=None):
    J[name] = {}
    for m, path in sorted(files.items()):
        x = load(path)
        x = x[(start or onset)(x):][:int(cut * SR)]
        if lowpass: x = sosfiltfilt(butter(2, lowpass, 'low', fs=SR, output='sos'), x)
        x = level(fades(x, a_ms, f_s), PITCHED_RMS, .4)
        rel = f'{name}/{key(m)}.wav'; write(rel, x, 'p'); J[name][key(m)] = rel

def hits(name, items):
    J[name] = []
    for i, (x, cut, f_s) in enumerate(items):
        x = x[onset(x, .05, .002):][:int(cut * SR)]
        x = level(fades(x, 1, f_s), HIT_RMS, .05)
        rel = f'{name.replace("_", "/")}{i}.wav'; write(rel, x, 'h'); J[name].append(rel)

# ── felt: the Knight upright, softest layer. A0 … C7 in whole tones
P = lambda n: os.path.join(SRC, 'piano', n)
piano = {}
for f in glob.glob(P('Player_vl1_rr1_*.wav')):
    n = re.search(r'rr1_(.+)\.wav', f)[1]
    if '-1' not in n: piano[midi(n)] = f
pitched('felt', piano, 7.0, 2, 2.0)
# the same piano as a drum kit: pedal down = kick, pedal up = snare, the dampers falling back = hats, low thumps = cowbell / claves
ped = lambda k, i: load(P(f'Player_Ped{k}_00{i}.wav'))
rel = lambda n: load(P(f'Player_rel_rr1_{n}.wav'))
hits('felt_bd', [(ped('On', i), .45, .25) for i in range(4)])
hits('felt_sd', [(ped('Off', i), .35, .2) for i in range(3)])   # the fourth take starts with a long creak
hits('felt_hh', [(rel(n), .12, .08) for n in ('A4', 'Cs5', 'F5', 'A5')])
hits('felt_oh', [(rel(n), .5, .3) for n in ('A4', 'F5')])
hits('felt_cb', [(rel(n), .6, .35) for n in ('A0', 'Ds1')])
hits('felt_cl', [(rel(n), .25, .15) for n in ('A2', 'Ds3')])
hits('felt_rim', [(rel(n), .15, .1) for n in ('A3', 'Ds4')])

# ── violin (VSCO 2 CE solo violin): arco with vibrato soft and loud, pizzicato
V = lambda n: os.path.join(SRC, 'violin', n)
def vfiles(pat, alt=None):
    d = {}
    for f in glob.glob(V(pat)):
        d[midi(re.search(r'_([A-G]\d)_', f)[1])] = f
    if alt:
        for f in glob.glob(V(alt)): d.setdefault(midi(re.search(r'_([A-G]\d)_', f)[1]), f)
    return d
def swell_start(x):   # a soft bow swells in slowly: start a quarter of the way up, so that the note speaks on time
    e = env(x, 30); return int(np.argmax(e > e.max() * .25))
pitched('arco', vfiles('LLVln_ArcoVib_*_p.wav'), 6.0, 25, 1.5, swell_start)
pitched('arcof', vfiles('LLVln_ArcoVib_*_f.wav'), 6.0, 6, 1.5)
pitched('pizz', vfiles('LLVln_Pizz_*_p_RR1.wav', 'LLVln_Pizz_*_f*.wav'), 1.6, 1, .5)
# violin played as percussion (PhonosUPF "violin percussion", maronid "snap-pizz": freesound HQ previews, 44.1 kHz)
fs = lambda i, t0=0.0: load(os.path.join(SRC, 'fs', f'{i}.wav'))[int(t0 * SR):]
hits('vln_bd', [(fs(494657), .4, .15)])            # a knock on the body
hits('vln_sd', [(fs(494543), .3, .12)])            # slap
hits('vln_hh', [(fs(502314, .08), .12, .06)])      # bright col legno
hits('vln_cb', [(fs(494546, .75), .3, .12)])       # col legno battuto
hits('vln_cl', [(fs(661854), .3, .12)])            # snap pizzicato
hits('vln_ma', [(fs(494546, 2.3)[:int(.3 * SR)], .3, .08)])   # col legno roll

# ── didgeridoo (VCSL): one tube, so one drone (C#2) and its overblown notes (G#2 bark, E3 and E4 toots)
G = lambda n: load(os.path.join(SRC, 'didg', f'Didgeridoo1_{n}.wav'))
def tune(x, m):   # resample so that the note sits exactly on midi note m (measured on its loudest 150 ms, within ±2 semitones)
    n = int(.15 * SR); c = np.cumsum(x * x); i = int(np.argmax(c[n:] - c[:-n]))
    S = np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n), 1 << 17)); ac = np.fft.irfft(S * S)   # autocorrelation
    f = 440 * 2 ** ((m - 69) / 12); lo, hi = int(SR / f / 1.12), int(SR / f * 1.12)
    r = (lo + int(np.argmax(ac[lo:hi]))) * f / SR
    return resample_poly(x, 4800, int(round(r * 4800)))
def sl(x, t, d): return x[max(int((t - .004) * SR), 0):int((t + d) * SR)]
def keyed(name, items, a_ms, f_s):
    J[name] = {}
    for m, x in items:
        x = level(fades(tune(x, m), a_ms, f_s), PITCHED_RMS, .4)
        rel = f'{name}/{key(m)}.wav'; write(rel, x, 'p'); J[name][key(m)] = rel
p5, p6 = G('Phrase5_Main'), G('Phrase6_Main')
keyed('didg', [(37, G('Sus2_Main')[int(.5 * SR):int(8.5 * SR)])], 40, 2.0)
keyed('toot', [(44, G('Bark1_Main_rr3')), (52, sl(p6, 9.55, .45)), (64, sl(p5, 4.89, .5))], 2, .15)
hits('didg_bd', [(G('Tap1_Main_rr16'), .25, .1), (sl(p5, 2.19, .5), .4, .2), (sl(p5, 9.73, .8), .5, .3)])
hits('didg_sd', [(G('Bark1_Main_rr3'), .4, .15), (sl(p5, .61, .6), .4, .15), (sl(p5, 9.18, .55), .4, .15)])
hits('didg_hh', [(sl(p6, t, .15), .12, .06) for t in (2.69, 3.67, 3.98, 6.64)])
hits('didg_cb', [(G('Short1_Main_rr2'), .35, .12), (sl(p6, 4.13, .47), .4, .15), (sl(p6, 8.16, .47), .4, .15)])
hits('didg_fx', [(G('BarkDown2_Main'), 2.1, .5)])
J['didg_loop'] = []   # whole phrases, for slice / chop / striate
for i, n in enumerate((1, 3, 5, 6, 8)):
    rel = f'didg/loop{i}.wav'; write(rel, level(fades(G(f'Phrase{n}_Main'), 5, .1), PITCHED_RMS, .4), 'p'); J['didg_loop'].append(rel)

J = {'_base': 'https://raw.githubusercontent.com/KHN190/whirls/main/', **J}
json.dump(J, open(os.path.join(OUT, 'strudel.json'), 'w'), indent=1)
tot = 0
for rel_, d, pk, r in REPORT:
    tot += os.path.getsize(os.path.join(OUT, rel_)); print(f'{rel_:22s} {d:5.2f}s  peak {pk:6.1f}  rms {r:6.1f}')
print('FILES', len(REPORT), 'MB', round(tot / 1e6, 1))
