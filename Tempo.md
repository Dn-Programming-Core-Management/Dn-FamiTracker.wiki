# Tempo

- Last updated: 2026-08-27

---

The tempo system consists of three components: the Module Tempo, the Engine Speed, and the Tick Speed. This allows FamiTracker to replicate any given tempo BPM, for a given engine speed. If you want a tick-based tempo, set BPM to 150 (or set the BPM mode to Fixed in 0CC-FT and its derivatives).

Grooves are sequenced Tick Speed values that update upon every new row. This may be thought of as an "Fxx macro". Grooves were added in 0CC-FamiTracker 0.3.4. To enable Grooves, set the Speed mode to Grooves. Groove processing is composed of two parts: the Groove Index and the Groove Position. The Groove index selects which groove to use, and the Groove position indicates what current part of the groove to index.

The Engine Speed dictates the playback speed of the module. By default it is set to the region engine speed, which is 60 Hz for NTSC and 50 Hz for PAL. As of writing, this is defined by a whole integer, and not the actual video refresh rate of the NTSC/PAL NES. The NSF specification defines the playback rate as a period of microseconds for PAL and NTSC separately. Accurate VSync-based engine speed was later added in FT 0.5.0 beta 10, where the tempo system was overhauled to use the NSF spec's microsecond-based engine speed instead of integer Hertz.

Some hardware NSF players do not support changing the engine speed, being at a fixed 60.10/50.01 Hz NMI  due to it being the only constant and convenient timing source the NES has. If your exported NSF has a specified custom engine speed, it may be played faster or slower than expected on these NSF players.

FamiTracker's tempo system is ticked upon every engine tick. The main tempo system uses a timer with three parts: the Accumulator, the Remainder (Modulus), and the Decrement. This allows any errors in timing to cancel out over time, although when using tempo values that result in a non-integer Tick Speed, the unevenness in ticks per row ("tempo aliasing") may be audible.

## Calculating tempo

Due to the accumulator-based timers, these equations are only an approximation. The actual BPM may be different or fluctuate from row to row.

To obtain the tick speed of a groove, take the average of all speed values in a given groove. For example, the tick speed of a groove `6, 7` is `6.5`.

$$
\begin{align}
	\text{Engine Speed Divider (ticks/minute)}&=\text{Engine Speed} \times \text{60 seconds}\\
	\text{Unfixed Tick Speed}&=\text{Engine Speed Divider}\div\text{Module Tempo}\div24\times\text{Tick Speed}\\
	\text{Fixed Tempo BPM}&=\text{Engine Speed Divider}\div4\div\text{Tick Speed}\\
	\text{Unfixed Tempo BPM}&={6\times\text{Module Tempo}}\div{\text{Tick Speed}}\\
	\\
	\text{Where:}\\
		\text{Engine Speed}&=\text{Rate of driver calls per second, in Hertz (default: 60 Hz)}\\
		\text{Module Tempo}&=\text{Target tempo (default: $2.5 \times$Engine Speed; 150 BPM in most cases)}\\
		\text{Tick Speed}&=\text{Average ticks per row (default: 6)}\\
\end{align}
$$

### Unfixed Tempo BPM

The unfixed tempo mode will *approximate the target BPM*, regardless of engine speed. This is done in practice by a closed feedback of the remainder.

The final tempo will be equivalent to the Module Tempo, as long as the Tick Speed is set to 6.

$$
\begin{align}
	\text{Unfixed Tempo BPM}&=\text{Engine Speed Divider}\div4\div\text{Unfixed Tick Speed}\\
	&=\text{Engine Speed Divider}\div4\div(\text{Engine Speed Divider}\div\text{Module Tempo}\div24\times\text{Tick Speed})\\
	&=\frac{\text{Engine Speed Divider}\div4}{\text{Engine Speed Divider}\div\text{Module Tempo}\div24\times\text{Tick Speed}}\\
	&=\frac{\frac{\text{Engine Speed Divider}}4}{\frac{\frac{\text{Engine Speed Divider}}{\text{Module Tempo}}}{24}\times\text{Tick Speed}}\\
	&={\frac{\text{Engine Speed Divider}}{\cancel{4}}}\times \frac{\cancel{24}}{\frac{\text{Engine Speed Divider}\times\text{Tick Speed}}{\text{Module Tempo}}}\\
	&=\frac{\text{Engine Speed Divider}\times 6}{\frac{\text{Engine Speed Divider}\times\text{Tick Speed}}{\text{Module Tempo}}}\\
	&=\frac{\cancel{\text{Engine Speed Divider}}\times 6}1\times{\frac{\text{Module Tempo}}{\cancel{\text{Engine Speed Divider}}\times\text{Tick Speed}}}\\
	&=\frac{6\times\text{Module Tempo}}{\text{Tick Speed}}\\
	&\boxed{={6\times\text{Module Tempo}}\div{\text{Tick Speed}}}\\
\end{align}
$$

### Magic number 24

Why is the module tempo being divided by 24?

In older trackers such as Fasttracker 2, the tempo system does not use any floating point precision, instead using an accumulator-based timing system. As there are 4 rows per beat, and 6 ticks per row, the system operated on tempo units of $6\times4=24$ ticks per second.[^1]

This means for a default speed of 6 ticks per row, at a tick rate of 60Hz/50Hz (video framerate) and 4 rows per quarter note beat:

$$
\begin{align}
  \frac{\text{6 ticks}}{\text{1 row}}\times \frac{\text{4 rows}}{\text{beat}}&=\frac{\text{24 ticks}}{\text{1 beat}} \\
  \frac{\text{60 ticks}}{\text{1 second}}\times \frac{\text{1 beat}}{\text{24 ticks}}\times \frac{\text{60 seconds}}{\text{1 minute}}&=\frac{\text{150 beats}}{\text{minute}} \\
  &=150\ \text{BPM (NTSC)} \\
 \\
  \frac{\text{50 ticks}}{\text{1 second}}\times \frac{\text{1 beat}}{\text{24 ticks}}\times \frac{\text{60 seconds}}{\text{1 minute}}&=\frac{\text{125 beats}}{\text{minute}} \\
  &=125\ \text{BPM (PAL)}
\end{align}
$$

This is why, with the assumption that FamiTracker's default tempo is 150 BPM and default speed of 6 ticks per row, the 4 rows per beat is implicit with the factor of 24 ticks per beat. Breaking this assumption by modifying the tempo setting *and* speed setting will result in the tempo unintuitively changing.

### Rounding errors?

In the program however, tempo is calculated with an unsigned integer accumulator that has a precision of only 16 bits.

Let's take for example this pseudocode:

```cpp
uint8_t Module_Tempo = 151;
uint8_t Tick_Speed = 5;
uint8_t Engine_Speed = 60;
```

The Region Speed Divider, Accumulator, Decrement, and Remainder are initialized upon tempo setup.

```cpp
int16_t Engine_Speed_Divider = Engine_Speed * 60;
int16_t Accumulator = 0;
int16_t Decrement = Module_Tempo * 24 / Tick_Speed; // 724
int16_t Remainder = Module_Tempo * 24 % Tick_Speed; // 4
```

The Engine Speed Divider is truncated due to its integer data type, though as of writing, microsecond-based engine speed has not been implemented yet.

The Decrement has been truncated from `724.8` to `724` due to the integer data types being used. This is compensated with the Remainder, where it corrects for the truncation error upon reset.

Upon each tick, if the Accumulator is negative or zero, it is reset:

```cpp
if (Accumulator <= 0)
	Accumulator += Engine_Speed_Divider - Remainder; // 3600 - 4
```

It is also decremented upon every engine tick:

```cpp
Accumulator -= Decrement; // - 724
```

This algorithm approximates the equation earlier of $\text{Unfixed Tick Speed}$, but with a slightly different form as $\text{Engine Speed Divider}\div(\text{Module Tempo}\times24\div\text{Tick Speed})$.

Due to the integer types being used, there is a running error that accumulates over time, corrected by the decrement upon reset, and can produce long groove sequences. In this case, A Module Tempo of 151 BPM, a tick speed of 5 ticks per row, and an Engine Speed of 60Hz will yield a groove length of 181 entries:

<details>

<summary>Table of simulated ticks per row</summary>

```plaintext
row count       ticks per row   accumulator before reset
0               5               -24
1               5               -48
2               5               -72
3               5               -96
4               5               -120
5               5               -144
6               5               -168
7               5               -192
8               5               -216
9               5               -240
10              5               -264
11              5               -288
12              5               -312
13              5               -336
14              5               -360
15              5               -384
16              5               -408
17              5               -432
18              5               -456
19              5               -480
20              5               -504
21              5               -528
22              5               -552
23              5               -576
24              5               -600
25              5               -624
26              5               -648
27              5               -672
28              5               -696
29              5               -720
30              4               -20
31              5               -44
32              5               -68
33              5               -92
34              5               -116
35              5               -140
36              5               -164
37              5               -188
38              5               -212
39              5               -236
40              5               -260
41              5               -284
42              5               -308
43              5               -332
44              5               -356
45              5               -380
46              5               -404
47              5               -428
48              5               -452
49              5               -476
50              5               -500
51              5               -524
52              5               -548
53              5               -572
54              5               -596
55              5               -620
56              5               -644
57              5               -668
58              5               -692
59              5               -716
60              4               -16
61              5               -40
62              5               -64
63              5               -88
64              5               -112
65              5               -136
66              5               -160
67              5               -184
68              5               -208
69              5               -232
70              5               -256
71              5               -280
72              5               -304
73              5               -328
74              5               -352
75              5               -376
76              5               -400
77              5               -424
78              5               -448
79              5               -472
80              5               -496
81              5               -520
82              5               -544
83              5               -568
84              5               -592
85              5               -616
86              5               -640
87              5               -664
88              5               -688
89              5               -712
90              4               -12
91              5               -36
92              5               -60
93              5               -84
94              5               -108
95              5               -132
96              5               -156
97              5               -180
98              5               -204
99              5               -228
100             5               -252
101             5               -276
102             5               -300
103             5               -324
104             5               -348
105             5               -372
106             5               -396
107             5               -420
108             5               -444
109             5               -468
110             5               -492
111             5               -516
112             5               -540
113             5               -564
114             5               -588
115             5               -612
116             5               -636
117             5               -660
118             5               -684
119             5               -708
120             4               -8
121             5               -32
122             5               -56
123             5               -80
124             5               -104
125             5               -128
126             5               -152
127             5               -176
128             5               -200
129             5               -224
130             5               -248
131             5               -272
132             5               -296
133             5               -320
134             5               -344
135             5               -368
136             5               -392
137             5               -416
138             5               -440
139             5               -464
140             5               -488
141             5               -512
142             5               -536
143             5               -560
144             5               -584
145             5               -608
146             5               -632
147             5               -656
148             5               -680
149             5               -704
150             4               -4
151             5               -28
152             5               -52
153             5               -76
154             5               -100
155             5               -124
156             5               -148
157             5               -172
158             5               -196
159             5               -220
160             5               -244
161             5               -268
162             5               -292
163             5               -316
164             5               -340
165             5               -364
166             5               -388
167             5               -412
168             5               -436
169             5               -460
170             5               -484
171             5               -508
172             5               -532
173             5               -556
174             5               -580
175             5               -604
176             5               -628
177             5               -652
178             5               -676
179             5               -700
180             4               0
```

</details>

The table was generated using a Python implementation of FT's algorithm. It is under the GPL 2.0 license due to it heavily referencing FT's tracker code. [`tempo_simulation.py`](tempo_simulation.py)

 *TODO: Provide an equation*

Note that there is also further audio sample deviance in the tracker sound driver itself (`blip_buffer`). Currently it is unknown where the source of this sample deviance originates.

### FT's average BPM

The algorithm for calculating the average BPM in a module is in `CSoundGen::GetAverageBPM()`:

```cpp
float CSoundGen::GetAverageBPM() const		// // // 050B
{
	float BPMtot = 0.f;
	float TickTot = 0.f;
	for (int i = 0; i < AVERAGE_BPM_SIZE; ++i)
		BPMtot += m_fBPMCacheValue[i] * m_iBPMCacheTicks[i];
	for (const auto &x : m_iBPMCacheTicks)
		TickTot += x;
	return static_cast<float>(BPMtot / TickTot);
}
```

$$
\begin{align}
  \text{Averaged BPM}&=\frac{\text{TicksPerMinute}}{\text{Total ticks}} \\
  \text{TicksPerMinute}&=\sum^n_{i=1}\text{BPM}_{i}\cdot \text{TR}_{i}\\
  \text{Total ticks}&=\sum^n_{i=1}\text{TR}_{i}\\
   \\
  \text{Where:} \\
  n&=\text{Sample size of 24 rows (constant)} \\
  \text{BPM}&=\text{Cached Unfixed Tempo BPM, sampled per row} \\
  \text{TR}&=\text{Cached tick count, sampled per row} 
\end{align}
$$
 
However, this just cancels out the tick count per row, leaving the ideal BPM to be averaged. This therefore does not calculate the real BPM based on average tick speed.

### Row highlights

The row highlights of a module affects the resulting displayed tempo in the tracker's status bar. The default values of 6 ticks per row and 150 beats per minute have an implicit assumed 4 rows per beat, which correspondingly is the default 1st row highlight value. The 2nd row highlight value does not affect the tempo calculation and only merely serves to additionally mark where a measure ends.

In the tracker, `CSoundGen::GetCurrentBPM()` calculates the current instantaneous or averaged BPM of a playing module. They do this by factoring out the 4 rows per beat:

$$
\begin{align}
  \text{Current BPM}&=\frac{\text{Tempo BPM}\times4}{\text{Highlight length}}
\end{align}
$$

Of course, the default 1st row highlight length is 4. If the 1st row highlight is set to zero, it will default to 4, resulting in the current BPM being equivalent to the internal tempo BPM.

## Tracker algorithm implementation

See [The Tracker player update sequence](Tracker_player_update_sequence.md) to see the entire update sequence.

First, in `CSoundGen::BeginPlayer`, the tempo is initialized in `CSoundGen::ResetTempo`:

- Initialize the Accumulator to 0
- Fetch the saved Tick Speed/Groove Index, Module Tempo, and Groove Position from the module document
- If the Tick Speed and Tempo has been updated during playback (for example, grooves or `Fxx` commands), fetch the latest global state of those. (`CSoundGen::ApplyGlobalTempoState`)
	- If grooves are not enabled (Groove Position < 0), set Groove Index to -1
	- Else, Set Groove Index and Groove Position from current channel state
- Then, Setup the Decrement and Remainder `CSoundGen::SetupSpeed`:
	- If, we are in fixed tempo mode (`m_iTempo == 0`), set Decrement to 1 and Remainder to 0.
	- Else, set Decrement and Remainder:
		- `Decrement = Module_Tempo * 24 / Tick_Speed`
		- `Remainder = Module_Tempo * 24 % Tick_Speed`

The tempo is then updated during each playback tick in `CSoundGen::OnIdle()`:

- `CSoundGen::RunFrame`: First, if the Accumulator <= 0:
	- If grooves are enabled (Groove Index != -1 and current groove is not NULL):
		- Set Tick Speed to the value found at the Groove Position of the current Groove Index.
		- Setup the Decrement and Remainder again in `CSoundGen::SetupSpeed` (see above for algorithm)
		- Increment Groove Position for next row
	- read a row, enable row updates and cache the current BPM tick rate (for average BPM)
- Then read note data and global effects
	- process groove, tempo, and BPM effects and update Module Tempo, Tick Speed, Groove Index, and Groove Position if applicable.
- `CSoundGen::UpdatePlayer()`: If playing,
	- `CheckControl()` (not relevant, handles pattern jumping)
	- If Accumulator <= 0
		- If Module Tempo is nonzero, increment Accumulator with Tick Speed subtracted with Remainder
		- Else, increment Accumulator with Engine Speed multiplied by 60 (i.e. the Engine Speed Divider), subtracted with Remainder
		- C++ pseudocode: `Accumulator += (Module_Tempo ? EngineSpeedDivider : Tick_Speed) - Remainder;`
	- Decrement Accumulator with Decrement

## NSF driver algorithm implementation

The NSF driver's tempo system works much the same as the tracker's.

Groove Position however, is a little more complicated. It is an index into the Groove Table, which contains all the groove patterns of the module. The groove table also contains the return index for the Groove Position, so when the end of a groove is encountered, that gets written into the Groove Position variable.

See [The NSF driver update sequence](NSF-driver-update-sequence.md) to see the entire update sequence.

The relevant variables in the NSF driver are different in name.

```
var_Tempo_Dec = Engine Speed Divider
var_Tempo_Count = Decrement
```

The tempo is initialized:
- the Accumulator is initialized to 0 through RAM initialization.
- `ft_load_song`
	- Load NTSC/PAL Speed Divider (Engine Speed Divider, set to 3600) and store in `var_Tempo_Dec`
	- `ft_load_track`
		- Load Groove Index and Groove Position
		- Load track Module Tempo and Tick Speed
- Calculate speed counter (`ft_calculate_speed`)
	- If we are in fixed tempo mode (`Module_Tempo == 0`), set Decrement to 1 and Remainder to 0.
	- Else,
		- Decrement = Module Tempo \* 24 / Tick Speed
		- Remainder = Module Tempo \* 24 \% Tick Speed
- The Accumulator is initialized to 0

Upon every engine tick:

- First, the Accumulator is checked if it's less than or equal to 0
	- if so, trigger a new row update
	- then restore speed for incoming tempo tick (`ft_restore_speed`)
		- If we are in fixed tempo mode (`Module_Tempo == 0`)
			- Set Accumulator to current Tick Speed (`ft_fetch_speed`)
				- if Tick Speed setting is zero, fetch the value found at the Groove Position of the current Groove Index.
		- Else
			- Accumulator += Region Speed Divider
			- Accumulator -= Remainder
	- If Groove Position != 0,
		- Calculate speed counter (see above for algorithm)
		- Increment Groove Position
			- If we reached the end of the current Groove table (`Groove Position == 0`), set Groove Position to the beginning
- Then, clock the tempo accumulator
	- Calculate speed counter (see above for algorithm)
	- Then Accumulator -= Decrement

[^1]: https://wiki.openmpt.org/Manual:_Song_Properties#Classic_Tempo_Mode