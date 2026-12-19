# whirls

Felt piano and solo violin for [Strudel](https://strudel.cc): each instrument as a pitched sound for the main line, and the same instrument played as percussion to stand in for a drum machine.

```js
await samples('github:KHN190/whirls')

$: note("<[a2,e3,c4] [f2,c3,a3]>").s("felt").release(1)
$: note("a4 [c5 e5] ~ g4").s("arco").attack(.05).release(.6)
$: note("a3 e4 a4 c5").s("pizz")
$: s("bd*2, ~ sd, hh*8").bank("felt")     // or .bank("vln")
```

| sound | what it is | range |
|---|---|---|
| `felt` | Knight upright piano, softest layer, 7 s | c#0 … c7 in whole tones |
| `arco` | violin, bowed with vibrato, soft; starts a quarter of the way into the swell so it speaks on time | g3 … c7 in thirds |
| `arcof` | the same, loud, fast bow attack | g3 … c7 |
| `pizz` | violin pizzicato | g3 … c7 |
| `felt_bd` `felt_sd` | the piano's pedal going down / coming up (4 and 3 takes) | |
| `felt_hh` `felt_oh` `felt_rim` `felt_cl` `felt_cb` | the dampers falling back on the strings, from high to low keys | |
| `vln_bd` `vln_sd` `vln_hh` `vln_cb` `vln_cl` `vln_ma` | knocks on the violin body, col legno, snap pizzicato | |

Pitched sounds are multisampled: Strudel picks the nearest recording and repitches it.

## Levels

Mono, 16 bit, 44.1 kHz. One gain per file, no compression or limiting:

- every pitched note: loudest 400 ms at −20 dBFS RMS
- every percussion hit: loudest 50 ms at −15 dBFS RMS
- nothing peaks above −1 dBFS (the few very short, very high notes that would are a little quieter instead)

So notes of one instrument are even across the keyboard, the instruments sit level with each other, and `bd`/`sd`/`hh` of a bank need no per-sound gain.

## Sources (all CC0)

- Piano: Simon Dalzell (Ivy Audio), *Upright Piano, Knight*, in the [Versilian Community Sample Library](https://github.com/sgossner/VCSL).
- Violin: Versilian Studios, [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE), Solo Violin.
- Violin percussion: PhonosUPF, "violin percussion" (freesound 494657, 494543, 502314, 494546); maronid, "snap-pizz.wav" (freesound 661854), from the 44.1 kHz HQ previews.

`tools/build.py` rebuilds everything from the originals. This set is CC0 too.
