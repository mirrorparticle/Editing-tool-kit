#!/usr/bin/env python3
"""master_youtube.py - the FINAL upload sound (run ONLY when the owner asks for a final/studio master).

  python3 tools/master_youtube.py --voice-raw Voice.wav --voice-studio voice_studio.wav --music Music.wav --sfx Effects.wav --out-dir final/

1. voice_studio.wav comes from tools/studio_voice.py (owner asked: "studio quality ... shouldn't sound different").
   DeepFilterNet delays the voice ~10 ms (476 samples at 48 kHz): measured by cross-correlation and shifted back (lip-sync).
2. Music + effects get the SAME gain the voice got (raw -> studio integrated loudness), so the approved balance stays.
   (video 002: music ~10 dB under the voice while speaking, effects ~16 dB under.)
3. Master for YouTube: gain to -14 LUFS integrated, look-ahead limiter at -1.5 dBFS (4x oversampled) -> true peak < -1 dBTP.
   Writes master.wav (24-bit) + the 3 stems at the final gains (32-bit float: no clipping) for Premiere.
Encode the upload: AAC 320-384 kbps 48 kHz stereo, H.264 high, 30 fps.
"""
import soundfile as sf, numpy as np, subprocess, re, sys
def arg(n): return sys.argv[sys.argv.index("--" + n) + 1]
import os; os.makedirs(arg("out-dir"), exist_ok=True); os.chdir(arg("out-dir"))
def lufs(p_or_x, sr=48000):
    if isinstance(p_or_x,str): p=p_or_x
    else: p='/tmp/_m.wav' if False else 'tmp_meas.wav'; sf.write(p,p_or_x,sr,subtype='FLOAT')
    log=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS",log)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS",log)[-1])
raw,_=sf.read(arg("voice-raw"),dtype="float32"); v,_=sf.read(arg("voice-studio"),dtype="float32")
m,_=sf.read(arg("music"),dtype="float32"); f,_=sf.read(arg("sfx"),dtype="float32")
# alignment check: studio voice vs raw (latency must be 0)
a=48000*300; x=raw[a:a+48000*4,0]; y=v[a-4800:a+48000*4+4800,0]
c=np.correlate(y,x,'valid'); lat=int(np.argmax(c))-4800; print("voice latency samples:", lat)
if lat>0: v=np.concatenate([v[lat:],np.zeros((lat,v.shape[1]),np.float32)])
y=v[a-4800:a+48000*4+4800,0]; print("after fix:", int(np.argmax(np.correlate(y,x,'valid')))-4800)
Lr,_=lufs(raw); Ls,_=lufs(v); g=10**((Ls-Lr)/20)
print(f"voice raw {Lr} -> studio {Ls}: music & effects get the same {Ls-Lr:+.1f} dB")
mix=v+(m+f)*g
I,P=lufs(mix); print("mix before master", I, "LUFS, peak", P)
sf.write("mix_premaster.wav",mix,48000,subtype='FLOAT')
# master: gain to -14 LUFS, transparent look-ahead limiter at -1.5 dBFS (true peak < -1 dBTP)
gain=-14.0-I
subprocess.run(["ffmpeg","-v","error","-y","-i","mix_premaster.wav","-af",
  f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=disabled,aresample=48000",
  "-c:a","pcm_s24le","master.wav"],check=True)
for k in range(3):
    I2,P2=lufs("master.wav"); print("master", I2, "LUFS, true peak", P2)
    if abs(I2+14)<0.15: break
    gain+= -14-I2
    subprocess.run(["ffmpeg","-v","error","-y","-i","mix_premaster.wav","-af",
      f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=disabled,aresample=48000",
      "-c:a","pcm_s24le","master.wav"],check=True)
# stems for Premiere at the same gains
sf.write("Voice (studio).wav",v*10**(gain/20),48000,subtype='FLOAT'); sf.write("Music.wav",m*g*10**(gain/20),48000,subtype='FLOAT'); sf.write("Effects.wav",f*g*10**(gain/20),48000,subtype='FLOAT')
for n in ("Voice (studio).wav","Music.wav","Effects.wav"): print(n, lufs(n))

# balance while the owner speaks (400 ms windows)
w=19200; n=len(v)//w; R=lambda x: 10*np.log10((x[:n*w].reshape(n,w,-1)**2).mean((1,2))+1e-12)
rv,rm,rf=R(v),R(m*g),R(f*g); sp=rv>rv.max()-30
print("while speaking: music %.1f dB under voice (median), effects %.1f dB under" % (np.median(rv[sp]-rm[sp]), np.median((rv-rf)[sp & (rf>-90)])))
pre,_=sf.read("mix_premaster.wav",dtype='float32'); over=np.mean(np.abs(pre*10**(gain/20))>0.84); print("limiter active on %.4f%% of samples" % (100*over))
