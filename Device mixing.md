# Device mixing

- Last updated: 2026-12-16

---

In hardware, the expansion audio may be louder or quieter than 2A03, depending on console, cartridge, and how they're mixed.

To quantify this, we use Brad Smith's [NES Audio test](https://github.com/bbbradsmith/nes-audio-tests), in which we compare a full volume 2A03 square vs other chips' square wave output.

All values other than APU1 are calculated as `CHIP_reference = APU1_lvl - CHIP_lvl`.

Calibration values are calculated by `CALIBRATION = REFERENCE_lvl - UNCORRECTED_lvl`

## Survey Mixing

Dn-FamiTracker's baseline "survey" mix is NSFPlay's `mixe` default survey values.

| Reference  / Program version | APU1 (absolute) | APU2 | VRC6 | VRC7  | FDS  | MMC5 | N163          | S5B  |
| ---------------------------- | --------------- | ---- | ---- | ----- | ---- | ---- | ------------- | ---- |
| NESDev `mixe` Reference      | ===             | 0.20 | 0.00 | 11.00 | 7.00 | 0.00 | 11.00 / 19.00 | 1.30 |
| NSFPlay Reference            | ===             | 0.20 | 0.00 | 13.40 | 6.90 | 0.00 | 15.40         | 2.50 |
| Latest (Dn0.5.3.9 beta)      | -33.44          | 0.20 | 0.00 | 13.40 | 6.90 | 0.00 | 15.40         | 2.48 |


## Legacy Mixing

These measurements are based on a multichip module 

These units are in dB RMS, and every non-reference measurement are measured as a delta to APU1.

## Multichip

Dn-FamiTracker's baseline legacy mix is FT 0.5.0 beta 10's mixing.

| Program version         | Notes                                                                                                                                                                   | APU1 (absolute) | APU2 | VRC6 | VRC7    | FDS   | MMC5  | N163 | S5B  |
| ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------- | ---- | ---- | ------- | ----- | ----- | ---- | ---- |
| FT v0.5.0b10            | FT 0.5.0                                                                                                                                                                | -35.83          | 0.53 | 0.10 | 20.59\* | 10.10 | 1.06  | 4.49 | 3.38 |
| 0CC v0.3.14.5           | Hertz's implementation of 5B                                                                                                                                            | -35.83          | 0.53 | 0.10 | 20.59\* | 10.10 | 1.06  | 4.49 | 3.38 |
| j0CC v0.6.3             | No changes                                                                                                                                                              | -35.83          | 0.53 | 0.10 | 20.59\* | 10.10 | 1.06  | 4.49 | 3.38 |
| Dn v0.2.1               | No changes                                                                                                                                                              | -35.83          | 0.53 | 0.10 | 20.59\* | 10.10 | 1.06  | 4.49 | 3.38 |
| Dn v0.3.0.0             | FDS and 2A03 cores replaced, N163 and S5B levels swapped, Blip Buffer replaced with fork                                                                                | -34.60          | 0.32 | 1.32 | 22.99   | 4.96  | -0.16 | 5.20 | 7.10 |
| Dn v0.3.1.0             | N163 and 5B levels fixed, APU2 levels adjusted                                                                                                                          | -34.60          | 0.13 | 1.32 | 23.02   | 4.96  | 0.16  | 3.27 | 4.60 |
| Dn v0.4.0.1             |                                                                                                                                                                         | -34.60          | 0.13 | 1.32 | 23.02   | 4.96  | 0.16  | 3.27 | 4.60 |
| Dn v0.5.0.1             | N163 core replaced                                                                                                                                                      | -34.60          | 0.13 | 1.32 | 22.99   | 4.96  | 0.16  | 3.28 | 4.60 |
| Latest (Dn0.5.3.9 beta) | MMC5, VRC6, and S5B cores replaced, complete shift to refactored CSoundChip API, refactored chip level adjustment in Blip_Synth, and refactored VRC7 sample generation. | -35.74          | 0.53 | 0.05 | 20.59   | 10.10 | 0.00  | 4.50 | 3.37 |

- \*Measurement unstable due to poor OPLL simulation, the waveform is not precisely square; so the measurement is the db RMS measurement of the entire 2 second interval.

## Calibration datapoints

Legacy multichip

| Program version                               | Notes     | APU1 (absolute) | APU2 | VRC6  | VRC7  | FDS  | MMC5 | N163 | S5B  |
| --------------------------------------------- | --------- | --------------- | ---- | ----- | ----- | ---- | ---- | ---- | ---- |
| Latest build (Dn0.5.3.9) (**NO CALIBRATION**) | **DEBUG** | -35.74          | 0.13 | 12.25 | 27.16 | 5.67 | 0.00 | 4.23 | 4.27 |

Survey device multichip

| Reference  / Program version                  | APU1 (absolute) | APU2 | VRC6 | VRC7  | FDS   | MMC5 | N163  | S5B  |
| --------------------------------------------- | --------------- | ---- | ---- | ----- | ----- | ---- | ----- | ---- |
| Latest build (Dn0.5.3.9) (**NO CALIBRATION**) | -33.44          | 0.07 | 4.33 | 23.10 | 23.01 | 0.00 | 31.84 | 4.59 |
