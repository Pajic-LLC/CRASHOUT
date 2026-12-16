"""CRASHOUT instrumental masters. All musical data and voices are authored here.
No input recordings, sampled instruments, imported MIDI or network resources.
Times are sixteenths and pitches are MIDI note numbers. Solo lines use offsets
from the tonic. Each score runs 8 bars including a bridge and a turnaround.
"""
from functools import lru_cache

import numpy as np

RATE = 48000
TAU = 2*np.pi

# BPM, tonic, chords (bass and voicing), kick, snare, bass syncopation,
# melodic question, answer, bridge. A rest is represented by omitted events.
SCORES = {
    "drift": (96, 62,  # After the Drawbridge
        ((38, (53, 57, 60, 64)), (34, (53, 57, 60, 62)),
         (41, (52, 57, 60, 67)), (36, (52, 55, 58, 62))),
        (0, 7, 10), (4, 12), (0, 6, 11),
        ((2, 7, 5), (7, 10, 2), (10, 12, 6), (19, 5, 3), (23, 2, 7)),
        ((0, 0, 6), (8, 3, 2), (11, 5, 7), (20, 2, 2), (23, -2, 6)),
        ((1, 12, 9), (11, 7, 4), (17, 5, 3), (22, 3, 3), (26, 2, 5))),
    "citrus": (108, 60,  # Paper Parasol
        ((36, (52, 55, 59, 62)), (40, (50, 55, 59, 64)),
         (33, (52, 55, 60, 64)), (41, (52, 57, 60, 65))),
        (0, 8), (3, 6, 11, 14), (0, 5, 8, 14),
        ((0, 12, 2), (3, 16, 2), (6, 14, 3), (11, 7, 4),
         (16, 11, 2), (19, 7, 2), (22, 4, 3), (28, 2, 3)),
        ((1, 4, 3), (6, 9, 4), (11, 12, 2), (14, 16, 3),
         (19, 12, 2), (22, 9, 2), (25, 7, 2), (28, 5, 4)),
        ((0, 19, 6), (7, 16, 5), (14, 14, 2), (19, 16, 4), (24, 12, 8))),
    "relay": (128, 64,  # Causeway Relay
        ((40, (55, 59, 62, 66)), (36, (55, 59, 64, 67)),
         (33, (55, 60, 64, 69)), (38, (54, 57, 62, 64))),
        (0, 4, 8, 12), (4, 12), (2, 6, 10, 14),
        ((2, 3, 2), (5, 7, 2), (8, 10, 2), (11, 14, 4),
         (18, 12, 2), (21, 7, 6), (28, 3, 2)),
        ((2, 5, 2), (5, 7, 2), (8, 12, 2), (11, 15, 4),
         (18, 14, 2), (21, 10, 3), (26, 7, 2), (30, 2, 2)),
        ((0, 7, 12), (14, 3, 7), (22, 2, 5), (28, 0, 4))),
    "marea": (116, 57,  # Window Seat
        ((33, (55, 60, 64, 71)), (38, (54, 60, 64, 69)),
         (31, (54, 59, 62, 69)), (36, (52, 59, 62, 67))),
        (0, 6, 8, 13), (4, 12), (0, 3, 7, 10, 14),
        ((3, 12, 4), (8, 7, 2), (11, 10, 5), (16, 9, 5),
         (22, 5, 2), (25, 2, 2), (28, 0, 4)),
        ((0, -2, 2), (3, 2, 4), (8, 5, 2), (11, 9, 4), (16, 7, 6),
         (24, 3, 3), (28, 2, 4)),
        ((2, 0, 2), (5, 3, 3), (10, 7, 3), (14, 10, 5), (21, 9, 8))),
}


def station(name):
    bpm, tonic, chords, kick, snare, bass, question, answer, bridge = SCORES[name]
    step = RATE*15/bpm
    out = np.zeros(round(8*16*step))
    rng = np.random.default_rng(813+bpm)

    @lru_cache(maxsize=128)
    def voice(kind, note, length):
        t = np.arange(round(step*length))/RATE
        phase = TAU*440*2**((note-69)/12)*t
        if kind == "kick":
            v = np.sin(TAU*(53*t+3.8*(1-np.exp(-35*t))))*np.exp(-10*t)
        elif kind == "snare":
            v = (.48*rng.normal(size=len(t)) + np.sin(TAU*185*t))*np.exp(-20*t)
        elif kind == "hat":
            v = np.diff(rng.normal(size=len(t)+1))*np.exp(-48*t)
        elif kind == "bass":
            v = np.tanh(1.6*np.sin(phase)+.32*np.sin(2*phase))*np.exp(-2*t)
        elif kind == "keys":
            v = np.sin(phase+.85*np.sin(2*phase)*np.exp(-7*t))*np.exp(-3*t)
        elif name == "drift":
            v = np.sin(phase+.19*np.sin(TAU*5.3*t))+.17*np.sin(2*phase)
            v *= np.minimum(t/.048, 1)*np.exp(-1.8*t)
        elif name == "citrus":
            v = (np.sin(phase)+.46*np.sin(2.02*phase)*np.exp(-15*t))*np.exp(-6*t)
        elif name == "relay":
            v = sum(np.sin(h*phase)*np.exp(-h*t*4)/h for h in range(1, 8))
        else:
            v = np.sin(phase+2*np.sin(3*phase)*np.exp(-11*t))*np.exp(-4*t)
        return v*np.minimum(1,t/.003)*np.minimum(1,t[::-1]/.028)

    def play(at, kind, gain, note=60, length=3):
        start = round(at*step)
        samples = voice(kind, note, length)
        count = min(len(samples), len(out)-start)
        if count > 0:
            out[start:start+count] += samples[:count]*gain

    for index, bar in enumerate((4, 5, 6, 7, 16, 17, 26, 27)):
        origin = index*16
        breakdown = 16 <= bar < 20
        root, chord = chords[(bar+(2 if 16 <= bar < 24 else 0))%4]
        punches = {"drift": (0, 10), "citrus": (3, 6, 12),
                   "relay": (2, 6, 10, 14), "marea": (0, 3, 7, 11)}[name]
        for at in ((0,) if breakdown else punches):
            for i, pitch in enumerate(chord):
                play(origin+at+i*.039, "keys", .072, pitch, 14 if breakdown else 5)
        if not breakdown and bar >= 2:
            for at in kick:
                play(origin+at, "kick", .44)
            for at in snare:
                play(origin+at+.05, "snare", .21)
            for i, at in enumerate(bass):
                end = bass[i+1] if i+1<len(bass) else 16
                jump = 12 if i and (bar+i)%4 == 0 else 0
                play(origin+at, "bass", .26, root+jump, end-at)
        for at in range(0, 16, 4 if breakdown else 2):
            swing = .19 if at%4 and name in ("drift", "marea") else 0
            play(origin+at+swing, "hat", .019 if at%4==0 else .038)
        if bar%8 == 7:
            for at in (13, 14, 15):
                play(origin+at, "snare", .043*(at-11))
        if bar%2 == 0 and 4 <= bar < 30:
            phrase = bridge if 16 <= bar < 24 else question if bar%4 == 0 else answer
            for at, offset, length in phrase:
                pitch = tonic+offset
                play(origin+at, "lead", .18, pitch, length)
                play(origin+at+3, "lead", .044, pitch, length)
                if bar >= 24:
                    play(origin+at, "lead", .061, pitch-12, length)
    fade = np.linspace(0, 1, RATE//100)
    out[:len(fade)] *= fade
    out[-len(fade):] *= fade[::-1]
    return .84*np.tanh(out*(.16/np.sqrt(np.mean(out*out))))
