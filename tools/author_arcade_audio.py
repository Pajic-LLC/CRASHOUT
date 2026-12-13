"""Create the original prototype radio beds and Arcade effects, as 48 kHz mono PCM."""
import argparse
from pathlib import Path
import wave

import numpy as np

RATE = 48000
TAU = 2*np.pi
SOUNDS = {
    "step": 8400,
    "gallery": 8401,
    "cafe": 8402,
    "radio-drift": 8403,
    "radio-citrus": 8404,
    "engine": 8405,
    "side-a": 8407,
}


def tone(t, pitch):
    return np.sin(TAU*pitch*t)


def filtered_noise(length, width, rng):
    return np.convolve(rng.normal(0,1,length),np.ones(width)/np.sqrt(width),mode="same")


def step(rng):
    t = np.arange(round(RATE*.24))/RATE
    scrape = filtered_noise(len(t),9,rng)
    hit = .10*tone(t,86)*np.exp(-27*t) + .18*scrape*np.exp(-19*t)
    toe = .11*scrape*np.where(t<.079,0,np.exp(-32*(t-.079)))
    return (hit + toe)*np.minimum(1,t/.004)


def room(seconds, kind, rng):
    t = np.arange(round(RATE*seconds))/RATE
    base = filtered_noise(len(t),192,rng)
    room_tone = .021*base*(.77+.23*tone(t,.31 if kind=="cafe" else .13))
    if kind == "cafe":
        for start in (1.12, 2.86, 4.1, 5.92):
            phase = np.maximum(0,t-start)
            room_tone += np.where(t>=start,.029*tone(phase,1950)*np.exp(-34*phase),0)
    return room_tone*np.clip(np.minimum(t,seconds-t)*6,0,1)


def station(name, rng):
    fast = name=="citrus"
    beat = .51 if fast else .69
    bars = 8
    seconds = beat*4*bars
    out = np.zeros(round(RATE*seconds))
    roots = (55., 65.406, 49., 58.27) if fast else (49., 58.27, 65.406, 55.)
    for n in range(bars*4):
        start = round(n*beat*RATE)
        length = min(len(out)-start,round(beat*RATE))
        t = np.arange(length)/RATE
        root = roots[n//8]
        bass_env = np.exp(-t*(4 if fast else 3))*np.minimum(1,t/.012)
        bass = (.18*tone(t,root)+.04*tone(t,root*2))*bass_env
        kick = .24*np.sin(TAU*(58*t+3*(1-np.exp(-t*25))))*np.exp(-16*t)
        hat = .055*rng.normal(0,1,length)*np.exp(-63*t)
        pitch = root*(8 if fast else 6)*[1,1.25,1.50,1.125][n%4]
        key = (.12*tone(t,pitch)+.035*tone(t,pitch*2))*np.exp(-t*(7 if fast else 4))*np.minimum(1,t/.026)
        out[start:start+length] += bass + hat + key + kick*(1 if n%2==0 else .43)
    fade = round(.015*RATE)
    out[:fade] *= np.linspace(0,1,fade)
    out[-fade:] *= np.linspace(1,0,fade)
    return out


def listening_bar():
    """Original staccato electric-piano phrase and quiet vinyl crackle."""
    beat=.625
    length=round(16*beat*RATE)
    t=np.arange(length)/RATE
    rng=np.random.default_rng(99171)
    out=filtered_noise(length,6,rng)*.012
    for note,root in enumerate((50,50,50,53,46,46,46,48,48,48,48,50,45,45,45,48)):
        start=round(note*beat*RATE)
        span=min(length-start,round(beat*RATE))
        time=t[:span]
        pluck=np.minimum(1,time/.018)*np.exp(-5.6*time)
        chord=sum(tone(time,440*2**((root+interval-69)/12)) for interval in (0,7,15))
        bass=tone(time,440*2**((root-12-69)/12))
        out[start:start+span]+=(.045*chord+.08*bass)*pluck
    edge=round(.022*RATE)
    out[:edge]*=np.linspace(0,1,edge)
    out[-edge:]*=np.linspace(1,0,edge)
    return out

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    args = parser.parse_args()
    args.directory.mkdir(parents=True,exist_ok=True)
    rng = np.random.default_rng(352)
    t = np.arange(RATE*2)/RATE
    engine = .20*tone(t,42)+.10*tone(t,84)+.045*tone(t,126)
    values = (step(rng),room(8,"gallery",rng),room(7.5,"cafe",rng),
              station("drift",rng),station("citrus",rng),engine,listening_bar())
    for (name,identifier), values in zip(SOUNDS.items(),values,strict=True):
        with wave.open(str(args.directory/f"{name}.wav"),"w") as audio:
            audio.setparams((1,2,RATE,0,"NONE","not compressed"))
            audio.writeframes((np.clip(values,-1,1)*32767).astype("<i2").tobytes())
        (args.directory/f"{name}.vsound").write_text(
            f'vice-sound 1\nc9000000-0000-4000-8000-{identifier:012x} "{name}.wav"\n')


if __name__ == "__main__":
    main()
