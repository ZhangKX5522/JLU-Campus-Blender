"""Summer at JLU, 48 bars for one unbroken flight. Optional source.
Piano from Alexander Holm / Salamander Grand Piano V3, CC BY 3.0, via Tone.js.
See docs/Score.md. No sound libraries are needed to encode the supplied WAV.
"""
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import wave
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
RATE, LENGTH = 48000, 156
N = RATE * LENGTH
R = np.random.default_rng(7712)
pi = math.pi
CREDIT = ("Piano samples: Alexander Holm, Salamander Grand Piano v3, via Tone.js. "
          "https://github.com/Tonejs/audio/tree/master/salamander "
          "CC BY 3.0 https://creativecommons.org/licenses/by/3.0/ "
          "Transposed, filtered, enveloped and mixed with synthesized ambience.")


def ticks(seconds):
    return np.arange(round(seconds * RATE)) / RATE


def fade(t, length):
    return np.sin(.5 * pi * np.clip(t / length, 0., 1.)) ** 2


def add(track, start, samples, gain, pan=0.):
    offset = round(start * RATE)
    if offset < 0:
        samples = samples[-offset:]
        offset = 0
    n = min(len(samples), len(track) - offset)
    if n <= 0:
        return
    v = samples[:n] * gain
    track[offset:offset+n, 0] += v * math.sqrt(1 - pan)
    track[offset:offset+n, 1] += v * math.sqrt(1 + pan)


def noise(n, lo, hi, slope=0.):
    hz = np.fft.rfftfreq(n, 1 / RATE)
    shape = np.maximum(hz, lo) ** slope / (1 + (hz / hi) ** 6) / (1 + (lo / (hz + .01)) ** 6)
    y = np.fft.irfft(np.fft.rfft(R.normal(size=n)) * shape, n)
    return y / max(1e-10, y.std())


def room(track, length, gain):
    """Decorrelated early reflections and a gentler, darker diffuse tail."""
    t = ticks(length)
    echo = np.zeros_like(track)
    block = 2 ** 18
    transform = 2 * block
    for ch in (0, 1):
        ir = noise(len(t), 91, 3930, -.3) * np.exp(-t * 6.9 / length) * fade(t - .031, .141)
        ir *= .279 / np.linalg.norm(ir)
        for delay, amp in [(.048,.089),(.104,.072),(.158,.06),(.232,.046),(.325,.027)]:
            ir[round((delay + R.uniform(-.008, .008)) * RATE)] += amp
        fil = np.fft.rfft(ir, transform)
        for pos in range(0, len(track), block):
            frame = track[pos:pos+block]
            x = .74 * frame[:, ch] + .26 * frame[:, 1-ch]
            y = np.fft.irfft(np.fft.rfft(x, transform) * fil, transform)
            count = min(len(track) - pos, transform)
            echo[pos:pos+count, ch] += y[:count]
    track += echo * gain


def piano():
    ffmpeg = os.environ.get("FFMPEG_EXE", "").strip('"') or shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("Optional score rebuild needs FFmpeg on PATH or FFMPEG_EXE.")
    samples = {}
    for p in sorted((ASSETS / "piano").glob("*.mp3")):
        note = (int(p.stem[-1]) + 1) * 12 + {"C": 0, "Ds": 3, "Fs": 6, "A": 9}[p.stem[:-1]]
        data = subprocess.check_output([ffmpeg, "-v", "error", "-i", str(p), "-ac", "1",
                                       "-ar", str(RATE), "-f", "f32le", "-"])
        pcm = np.frombuffer(data, "<f4")[:6 * RATE]
        pcm = pcm / pcm[:round(.47 * RATE)].std()
        soft, bright = np.hanning(32), np.hanning(16)
        samples[note] = (np.convolve(pcm, soft / soft.sum(), "same"),
                         np.convolve(pcm, bright / bright.sum(), "same"))
    if len(samples) != 17:
        raise FileNotFoundError("Expected 17 source samples in assets/piano.")
    return samples


# Bar starts are in seconds. The first flight reprises the descending A-F#-E-D
# motif. Later phrases change the bass, tessitura, subdivision and counterline.
ON = [.52,3.78,7.02,10.28,13.53,16.81,20.10,23.39,26.68,29.95,33.19,36.53,
      40.12,43.43,46.72,49.93,53.12,56.27,59.39,62.51,65.58,68.67,71.74,74.80,
      77.92,81.03,84.10,87.17,90.28,93.36,96.38,99.41,102.47,105.55,108.60,111.74,
      115.03,118.37,121.62,124.81,127.96,131.07,134.14,137.24,140.38,143.59,146.87,150.19]
HARMONY = {
    "G": [43,50,59,62], "D/F#": [42,50,57,62], "Bm": [47,54,62,66],
    "As": [45,52,57,62], "A": [45,52,57,61], "G9": [43,50,59,66],
    "Em": [40,47,55,62], "D": [38,45,54,62], "F#m": [42,49,57,64],
    "D/A": [45,50,57,66], "A/C#": [49,52,57,64], "G/B": [47,50,55,62],
    "D9": [38,45,54,64], "G6": [43,50,59,64], "Bm/A": [45,54,59,62],
}
# Hierarchy within each bar is expressed in quarter notes, including rests.
BARS = [
    # Northwest gate, flag, Dingxin and the track.
    ("G",.69,[(0,69),(.94,66),(1.97,64),(2.94,62)]),
    ("D/F#",.72,[(.36,66),(1.97,69),(2.71,74)]),
    ("Bm",.76,[(0,73),(.98,69),(1.89,66),(3,64)]),
    ("As",.85,[(0,64),(1,69),(2.38,73),(3.32,76)]),
    ("G9",1.,[(0,78),(1.03,76),(1.68,74),(2.64,69),(3.32,71)]),
    ("D/F#",.96,[(0,74),(.78,69),(1.96,66),(3.01,64),(3.49,62)]),
    ("Em",.86,[(0,66),(.99,67),(2,71),(3,74)]),
    ("As",.91,[(0,76),(1,74),(2.05,73),(3.02,69)]),
    ("Bm",.85,[(0,71),(1.04,69),(1.92,66),(3.11,64)]),
    ("G",.82,[(0,62),(.99,66),(1.89,69),(2.61,71),(3.12,74)]),
    ("A",.74,[(0,76),(1.1,73),(2.06,69),(3.11,64)]),
    ("D",.65,[(0,62),(.96,69),(1.66,74)]),
    # Qinghu to Nanyuan. A lower answering voice replaces the flowing treble.
    ("G9",.56,[(.48,71),(2.01,69),(3.05,66)]),
    ("D/F#",.64,[(0,64),(.67,62),(2.02,69)]),
    ("Em",.64,[(.46,67),(1.53,66),(2.03,64),(3,59)]),
    ("F#m",.69,[(0,61),(1.49,64),(2.46,66),(3.4,69)]),
    ("Bm",.76,[(0,71),(1.48,74),(2.53,73),(3.03,69)]),
    ("A",.72,[(0,69),(1.11,64),(2.03,61)]),
    ("G6",.74,[(.47,62),(1,67),(2.01,71),(3.47,69)]),
    ("D/F#",.73,[(0,66),(1.5,62),(2.54,69)]),
    ("Em",.78,[(0,71),(.52,69),(1.04,67),(2.02,64),(3.52,66)]),
    ("Bm",.82,[(0,66),(1,71),(2.62,74),(3.12,73)]),
    ("G9",.82,[(0,71),(1.71,69),(2.48,67),(3,66)]),
    ("As",.85,[(0,64),(1.36,69),(2.12,74),(3,73)]),
    # Eastward ascent. Broken triplets and low bowed notes broaden the sound.
    ("D",.92,[(0,74),(1.51,69),(2,66),(3.33,69)]),
    ("A/C#",.91,[(0,73),(.68,74),(1.34,76),(2.71,73),(3.34,69)]),
    ("Bm",.9,[(0,71),(1.04,74),(2,78),(3.39,76)]),
    ("G",.94,[(0,74),(1.03,71),(2.05,67),(2.72,69),(3.34,71)]),
    ("D/F#",1.04,[(0,74),(1.37,78),(2.08,81),(3.33,78)]),
    ("G9",1.02,[(0,76),(.69,74),(1.36,71),(2.71,74)]),
    ("Bm",.97,[(0,78),(1.12,76),(2.03,74),(3.12,71)]),
    ("A",.93,[(0,73),(.65,74),(1.33,76),(2.63,69)]),
    ("Em",.85,[(0,71),(.67,69),(1.31,67),(2.08,64)]),
    ("F#m",.81,[(.36,66),(1.46,69),(2.67,73),(3.32,69)]),
    ("G",.73,[(0,71),(1.01,74),(2.78,69)]),
    ("As",.65,[(0,64),(1.49,62),(2.95,61)]),
    # Mayflower fountain, tree avenue, turn at the east gate and last look.
    ("G",.51,[(.4,69),(1.65,66),(2.54,64),(3.04,62)]),
    ("D/F#",.48,[(.52,66),(2.04,69)]),
    ("Bm",.57,[(0,71),(1.53,69),(2,66),(3,64)]),
    ("D/A",.65,[(0,62),(1.04,66),(2.04,69),(3.4,74)]),
    ("G6",.73,[(0,76),(1.47,74),(2.01,71),(2.96,67)]),
    ("Em",.78,[(0,66),(.72,67),(1.42,69),(2.1,71),(3.13,74)]),
    ("A",.88,[(0,76),(.98,73),(2,69),(3.13,73)]),
    ("D9",.94,[(0,74),(1.02,76),(1.68,78),(2.69,81)]),
    ("Bm",.9,[(0,78),(1,76),(2,74),(3,69)]),
    ("G9",.76,[(0,71),(1.46,69),(2.05,66),(3.03,62)]),
    ("A",.66,[(0,64),(.97,69),(2.07,73),(3.06,69)]),
    ("D",.63,[(0,62),(.74,69),(1.48,74)]),
]


def music():
    score = np.zeros((N, 2), np.float32)
    notes = piano()
    def key(t, midi, vol, length, pan=None):
        index = min(notes, key=lambda n: abs(n-midi))
        soft, bright = notes[index]
        a = ticks(length)
        rate = 2 ** ((midi - index) / 12)
        strength = np.clip(.98 * vol - .05, .03, .76)
        pcm = soft * (1 - strength) + bright * strength
        x = np.interp(a * RATE * rate, np.arange(len(pcm)), pcm, right=0.)
        env = fade(a, .007) * fade(length - a, min(.55, length * .55))
        if pan is None:
            pan = np.clip((midi - 58) * .013, -.34, .31)
        add(score, t + R.uniform(-.012, .012), x * env, vol, pan)

    def bowed(start, midi, length, vol, pan, low=False):
        a = ticks(length)
        env = fade(a, length * (.25 if low else .34)) * fade(length-a, .39 * length)
        f = 440 * 2 ** ((midi-69)/12)
        voice = np.zeros(len(a))
        for i, spread in enumerate([-.0019, .0016]):
            phi = 2*pi*f*(a*(1+spread) + .000098*np.sin(2*pi*(4.77+.18*i)*a+.71*i)
                           + .00028*np.sin(2*pi*.69*a+1.4*i))
            voice += (np.sin(phi) + (.38 if low else .21) * np.sin(2*phi+.83)
                      + .127*np.cos(3*phi-.3) + .077*np.sin(4*phi+.07)
                      + .042*np.sin(5*phi+1.2) + .026*np.sin(7*phi))
        voice *= .5 + .027 * np.sin(2*pi*1.42*a+pan)
        add(score, start, voice * env, vol, pan)

    def glint(start, midi, gain, pan):
        a = ticks(2.9)
        p = 2*pi*440*2**((midi-69)/12)*a
        tone = (np.sin(p)*np.exp(-1.88*a) + .17*np.sin(2.022*p)*np.exp(-4*a)
                + .063*np.sin(3.69*p)*np.exp(-5.5*a))
        add(score, start, tone * fade(a, .004) * fade(2.9-a,.54), gain, pan)

    assert len(ON) == len(BARS) == 48
    for n, (symbol, gain, lead) in enumerate(BARS):
        chord, start = HARMONY[symbol], ON[n]
        span = ON[n+1]-start if n<47 else 3.7
        beat = span / 4
        if n in (0, 1, 11, 12, 13, 34, 35, 36, 37, 38, 46, 47):
            pattern = [(0,0,.46),(.51,1,.266),(1.02,2,.243),(1.56,3,.18)]
        elif 14 <= n <= 23:
            pattern = [(0,0,.42),(.56,1,.2),(1.02,2,.23),(1.47,3,.17),(2.53,1,.21),(3.05,2,.155)]
        elif 24 <= n <= 31:
            pattern = [(0,0,.45),(.66,1,.243),(1.33,2,.217),(2,3,.22),
                       (2.66,2,.195),(3.33,1,.18)]
        else:
            pattern = [(0,0,.47),(.51,1,.25),(1.01,2,.235),(1.54,3,.18),
                       (2.02,1,.187),(2.51,2,.18),(3.04,3,.155)]
        for dt, part, velocity in pattern:
            key(start + dt*beat, chord[part], gain*velocity*R.uniform(.96,1.04),
                (5.3 if n == 47 else span+.24) - dt*beat*.81)
        for j, (pos, midi) in enumerate(lead):
            strike = start + pos*beat + .028
            hold = (lead[j+1][0]-pos)*beat+.68 if j+1<len(lead) else span-pos*beat+1.07
            key(strike, midi, gain*(.784 if j==0 else R.uniform(.48,.661)), 4.07 if n==47 else min(hold, 3.02))
            if j == 0 and n in (4,5,9,17,22,24,26,28,29,30,31,43,44):
                key(strike+.029, midi-12, gain*.173, 2.21, -.18)
            if j == 0 and n in (4,11,17,22,24,27,29,34,36,38,43,47):
                glint(strike+.062, midi+12, .191*gain, (-1)**n*.43)
        if n and n not in (12,36,37):
            for j, m in enumerate((chord[0]+12, chord[2], chord[3]+12)):
                intensity = .249 if (n<=3 or 8<=n<=16 or n>32) else .344
                bowed(start-.459+j*.071, m, span+1.58, gain*intensity, [-.39,.32,.57][j])
        if 14<=n<=34 or 40<=n<=46:
            bass = chord[0] if chord[0]>=42 else chord[0]+12
            bowed(start+.11, bass, span+.92, .361*gain, -.21, True)
        if n in (14,16,18,20,22,24,26,28,30,32,34,39,41,43,45):
            response = (chord[2],chord[3]) if n%4 else (chord[3],chord[2])
            for i, m in enumerate(response):
                bowed(start+.28+1.7*i, m, 2.32, gain*.251, .12, True)
    room(score, 4.14, .82)
    score /= score.std()
    return score


def campus_air():
    outdoor = np.zeros((N, 2), np.float32)
    # Half-overlapped, equal-power windows vary the wind without periodic loops.
    for start in range(-6, LENGTH, 6):
        t = ticks(12)
        u = start + t
        direction = np.sin(pi*t/12)
        gust = .68 + .105*np.sin(u*.77) + .134*np.sin(u*.31+.4)
        near = np.interp(u, [0,5,14,30,38,45,53,77,88,103,117,123,131,144,156],
                         [.91,1,.27,.23,.82,.42,.31,.37,.3,.45,.74,.91,.33,.83,.77])
        for ch in (0,1):
            wind = .48*noise(len(t),72,917,-.79) + .148*noise(len(t),349,5314,-.48)
            leaves = noise(len(t),2660,6750,-.15) * (.118+.034*np.sin(12*u + .7*np.sin(4*t+ch)))
            bed = (wind*gust*(.59+.54*near) + leaves*near) * direction
            lo = max(0, -start*RATE)
            hi = min(len(t), N-start*RATE)
            outdoor[start*RATE+lo:start*RATE+hi,ch] += bed[lo:hi]
    # Two birds in opposing tree lines and more distant answers.
    calls = [(.88,-.57,.95),(2.5,-.39,1.03),(6.3,.57,.87),(9.5,.41,.91),
             (33.03,-.47,.84),(34.61,-.33,.88),(39.78,.59,1.01),(43.19,.73,.9),
             (54,-.59,.86),(66.4,.61,.88),(79.44,-.43,.82),(91.7,.59,1.06),
             (105.93,-.34,.91),(109.67,-.48,.86),(117.82,.48,.87),(122.08,.57,.93),
             (124.82,-.36,.84),(127.07,-.54,.77),(142.24,.67,.98),(144.4,.51,.94),
             (150.78,-.39,.89),(152.75,-.57,.91)]
    for k,(start,pan,ratio) in enumerate(calls):
        if k%3:
            notes = [(0,2310,3200,.149),(.19,3080,2260,.116),(.36,2290,2960,.192)]
        else:
            notes = [(0,2840,2030,.218),(.274,2220,2490,.141),(.54,2380,1910,.18)]
        gain = .18 if 48<start<100 else .47
        for delay,lo,hi,duration in notes:
            a = ticks(duration)
            u = a/duration
            frequency = (lo*(1-u)+hi*u+112*np.sin(2*pi*u)+37*np.sin(12*pi*u))*ratio
            phase = np.cumsum(frequency)*(2*pi/RATE)
            x = (np.sin(phase)+.091*np.sin(phase*2))*np.sin(pi*u)**1.51
            add(outdoor,start+delay,x,gain*R.uniform(.77,1.07),pan)
    # A turning freewheel, movement of the cloth, distant court rebounds.
    for on,pan in [(2.58,.52),(5.67,-.56),(125.7,.34),(145.21,-.61)]:
        for j in range(31):
            a = ticks(.032)
            x = noise(len(a),1110,6680)*np.exp(-a*145)*fade(a,.0007)
            add(outdoor,on+.028*j+.00013*j*j,x,.28*np.sin(pi*j/31),pan*(1-j/20))
    for on in (9.7,10.42,11.18,11.51):
        a = ticks(.37)
        x = noise(len(a),117,2172,-.51)*np.sin(pi*a/.37)**3
        add(outdoor,on,x,.183,R.uniform(-.46,.48))
    for on,pan in [(26.17,.43),(26.63,.41),(27.12,.39),(28.63,-.19),(29.19,-.12),(29.74,.06)]:
        a = ticks(.264)
        x = (np.sin(2*pi*(118*a-39*a**2))+.64*noise(len(a),143,745))*np.exp(-23*a)*fade(a,.003)
        add(outdoor,on,x,1.13,pan)
    # Two shoreline passages, with a little high-frequency spray over rising ripples.
    for on,span,amount in ((34.21,7.68,1.), (101.4,5.67,.54)):
        for _ in range(71):
            duration = R.uniform(.24,.71)
            offset = R.uniform(0.,span)
            a = ticks(duration)
            x = noise(len(a),603,3459,-.29)*np.sin(pi*a/duration)**2
            add(outdoor,on+offset,x,amount*R.uniform(.058,.141)*np.sin(pi*offset/span),R.uniform(-.87,.87))
    # Mayflower Plaza. The body of the fountain crosses the field from left
    # to right. Transient drops are dispersed around the moving sound source.
    width = 15.2
    a = ticks(width)
    contour = fade(a,5.2)*fade(width-a,5.32)
    for ch in (0,1):
        distance = np.interp(a,[0.,4.,7.7,11.4,15.2],
                             [.49,.93,1.09,.63,.4] if not ch else [.4,.58,.89,1.06,.52])
        weight = .84+.094*np.sin(2.8*a+ch)+.046*np.sin(9*a+1.08)
        jet = .31*noise(len(a),320,4260,-.33)+.111*noise(len(a),2600,8860,-.46)
        start = round(109.3 * RATE)
        outdoor[start:start+len(a),ch] += jet*contour*weight*distance
    for _ in range(520):
        offset = R.uniform(.17,width-.5)
        volume = R.uniform(.063,.43)*np.sin(pi*offset/width)**1.3
        pan = np.clip(R.uniform(-.64,.64)+.48*(offset/width-.5),-.89,.89)
        freq = 550 * 2 ** R.uniform(.05,2.78)
        a = ticks(.161)
        phase = 2*pi*freq*(a+.14*a*(1-np.exp(-a*61)))
        x = (.36*np.sin(phase)+.64*noise(len(a),980,7400,-.49))*fade(a,.0008)*np.exp(-a*R.uniform(41,98))
        add(outdoor,109.3+offset,x,volume,pan)
    # Soft pass-by on Qianjin Avenue, held below the bird calls.
    for start,pan in [(132.4,-.8),(137.1,.71),(141,.69)]:
        a = ticks(3.55)
        burst = noise(len(a),100,1820,-.79)*np.sin(pi*a/3.55)**2
        add(outdoor,start,burst,.222,pan)
    room(outdoor,1.23,.39)
    return outdoor


def write_mix(mix):
    path = ASSETS / "score.wav"
    # A restrained, soft-knee peak stage leaves headroom for AAC transcoding.
    peak = np.max(np.abs(mix))
    mix = np.tanh(mix * (.979 / peak))
    mix *= (.84 / np.max(np.abs(mix)))
    with wave.open(str(path), "wb") as out:
        out.setparams((2,2,RATE,0,"NONE","not compressed"))
        for i in range(0, N, RATE):
            part = mix[i:i+RATE]
            dither = (R.random(part.shape) - R.random(part.shape)) * .52
            out.writeframesraw(np.round(part*32767 + dither).astype("<i2").tobytes())
    # Carry sample provenance with the WAV, even if separated from the folder.
    comment = CREDIT.encode("ascii") + b"\0"
    if len(comment) % 2:
        comment += b"\0"
    meta = b"INFOICMT" + struct.pack("<I",len(comment)) + comment
    with path.open("r+b") as out:
        out.seek(0, 2)
        out.write(b"LIST" + struct.pack("<I",len(meta)) + meta)
        size = out.tell()
        out.seek(4)
        out.write(struct.pack("<I",size-8))
    print("Written",path, "samples/channel", N, "peak dBFS", round(20*np.log10(np.max(np.abs(mix))),2))


if __name__ == "__main__":
    print("Performing the score...",flush=True)
    signal = music()*.096
    print("Mixing site cues...",flush=True)
    signal += campus_air()*.025
    for k in range(LENGTH):
        a = k+ticks(1)
        signal[k*RATE:(k+1)*RATE] *= (fade(a,.57)*fade(LENGTH-a,2.41))[:,None]
    write_mix(signal)
