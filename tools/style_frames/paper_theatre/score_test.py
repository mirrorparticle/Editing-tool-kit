#!/usr/bin/env python3
"""score_test.py <out.wav> - drama sound for the 9.5-s paper-theatre test (all synthesized, copyright-free).
Beats: 0 tension drone + heartbeat | 1.3 letter raised (paper + low stab) | 2.2 her shock (swell -> hit)
       4.6 cut to close-up (boom + whoosh), sitar meend = grief | 7.0 freeze to comic panel: tape-stop, thud, then SILENCE."""
import sys, os, numpy as np, wave
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
import sound_kit as k
SR, D = k.SR, 9.5
bus = np.zeros(int(D * SR)); fx = np.zeros(int(D * SR))
def add(b, x, t, g=1.0):
    s = int(t * SR); m = min(len(b) - s, len(x)); b[s:s + m] += x[:m] * g
add(bus, k.pad(("D2", "A2", "F3"), 4.8, 0.5), 0)                        # dark minor drone under the wide shot
add(bus, k.tanpura(("A2", "D3", "D3", "D2"), 2.6, 0.5), 4.55)            # close-up: tanpura + sitar = grief
add(bus, k.sitar("D4", 1.6, 0.5, slide_from="F4"), 5.0); add(bus, k.sitar("C4", 1.4, 0.35, slide_from="D4"), 6.0)
for b in np.arange(0.2, 4.4, 0.75):                                      # heartbeat, speeding up
    add(fx, k.kick(0.35), b); add(fx, k.kick(0.22), b + 0.18)
add(fx, k.whoosh(0.5, 0.25, 200, 1500), 0.2)                            # he slides in on his rod
add(fx, k.paper_tick(0.6), 1.30); add(fx, k.paper_tick(0.4), 1.36)
add(fx, k.stab(("D3", "F3", "Ab3"), 0.45), 1.38)
add(fx, k.reverse_swell(0.7, 0.35), 1.5); add(fx, k.stab(("C#3", "E3", "G3"), 0.55), 2.2)
add(fx, k.whoosh(0.35, 0.3, 800, 6000), 4.3); add(fx, k.boom(1.6, 0.7), 4.6)
add(fx, k.riser(1.0, 0.25), 6.0)
music = bus.copy(); s = int(6.95 * SR)
music[s:] = 0; ts = k.tape_stop(bus[s:s + int(0.6 * SR)], 0.6); music[s:s + len(ts)] += ts   # the music stops on the freeze
add(fx, k.thud(0.9), 7.0); add(fx, k.paper_tick(0.5), 7.02)
add(fx, k.bell(0.18, 1175), 8.2)                                         # one bell under "tomorrow 7 PM", then quiet
mix = k.reverb(music * 0.55 + fx * 0.8, 0.8, 0.15)[:len(bus)]
mix = k.norm(mix, 0.89); st = (k.stereo(mix) * 32767 * 1.41).clip(-32767, 32767).astype(np.int16)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
