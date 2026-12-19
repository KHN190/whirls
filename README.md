# whirls

Felt piano and solo violin for [Strudel](https://strudel.cc).

```js
await samples('github:KHN190/whirls')

$: note("<[a2,e3,c4] [f2,c3,a3]>").s("felt").release(1)
$: note("a4 [c5 e5] ~ g4").s("arco").attack(.05).release(.6)
$: note("a3 e4 a4 c5").s("pizz")
$: s("bd*2, ~ sd, hh*8").bank("felt")     // or .bank("vln")
```

Pitched sounds are multisampled: Strudel picks the nearest recording and repitches it.

## Levels

Mono, 16 bit, 44.1 kHz. Normalized:

- every pitched note: loudest 400 ms at −20 dBFS RMS
- every percussion hit: loudest 50 ms at −15 dBFS RMS
- nothing peaks above −1 dBFS

Notes of one instrument are even across the keyboard.

## Sources (all CC0)

- [Versilian Community Sample Library](https://github.com/sgossner/VCSL).
- [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE), Solo Violin.
- Violin percussion: freesound.

`tools/build.py` rebuilds everything from the originals.
