"""Makes SIMULATED scenes with hidden signals. Nothing in them is telescope data.

    python3 scene.py SEED FOLDER           one scene, and its answers in FOLDER.csv beside it

A scene is one coarse channel of a Green Bank cadence: six scans, 1.on.fil to 6.off.fil, in turn on the target and beside it.
Hidden signals are there only on the target. Decoys come from the same function with the same strengths, but are heard elsewhere
too. So nothing but the pointing tells the two apart. Where the numbers come from: docs/research/19-scoring-a-search-for-hidden-signals.md."""
import csv, hashlib, os, struct, sys
from dataclasses import dataclass, field
import numpy as np

CHANS, SPECTRA, DT, DF = 1 << 20, 16, 18.253611008, 2.7939677238464355      # one coarse channel; seconds; Hz
FCH1 = 1414.5                                                               # MHz, centre of the first channel; frequency falls with channel
ON = np.array([1, 0, 1, 0, 1, 0], bool)
T = SPECTRA * DT
SUMMED = 51                                                                 # transforms of 0.358 s in one spectrum: DT * DF
DOF = 4 * SUMMED                                                            # real and imaginary part, two polarisations
KINDS = ("thin", "wide", "pulsed")
ODD = ("strong", "slow", "fitful")                                          # outside the ranges below on purpose, see `draw` and `hidden`
EACH, DECOYS = 12, 1                                                        # hidden signals and decoys of each kind in a scene
WEAKEST, STRONGEST = 6.0, 60.0                                              # S/N, see `Tone.snr`
FASTEST, SLOWEST = 4.0, 0.02                                                # Hz/s
BEND = 1.2e-5                                                               # Hz/s^2: the most that the turning Earth bends a track at 1.4 GHz
NEXT = 320, 365                                                             # s from the start of one scan to that of the next; 324 to 359 in three real cadences


def stream(secret, label):
    """A random stream of its own for each purpose. Knowing one says nothing about another."""
    return np.random.Generator(np.random.PCG64DXSM(int.from_bytes(hashlib.sha256(secret + label.encode()).digest(), "big")))


def times(secret):
    """When each scan starts, in whole seconds after the first. Every scene has its own times. They are in the headers."""
    return np.r_[0, stream(secret, "times").integers(*NEXT, 5, endpoint=True).cumsum()].astype(float)


@dataclass
class Tone:
    kind: str
    at: float                       # Hz above the lowest channel, when the first scan starts
    drift: float                    # Hz/s, then
    starts: np.ndarray              # s, of the six scans
    bend: float = 0.0               # Hz/s^2
    width: float = 0.0              # Hz. 0 is a pure tone, anything else is noise of that width
    period: float = 0.0             # s. 0 is always on
    duty: float = 1.0
    phase: float = 0.0
    gain: np.ndarray = field(default_factory=lambda: np.ones(6))            # strength in each scan. 0 is off
    snr: float = 0.0                # what a filter that knows the tone would measure in all scans of the target together
    level: float = 0.0              # power when on, in units of the noise in one channel

    def place(self, t):
        return self.at + self.drift * t + self.bend * t * t / 2

    def spread(self, scan, reach=6):
        """The share of the tone's power in the channels around it: (spectrum, first channel), and shares[spectrum, channel]."""
        n = SUMMED if self.width == 0 else 9
        t = self.starts[scan] + (np.arange(SPECTRA)[:, None] + (np.arange(n) + 0.5) / n) * DT
        k = CHANS - 1 - self.place(t) / DF                                  # channel, a real number
        on = np.ones_like(t) if self.period == 0 else ((t / self.period + self.phase) % 1 < self.duty) * 1.0
        half = self.width / DF / 2
        first = np.floor(k.min(1) - half).astype(int) - reach
        c = first[:, None, None] + np.arange(int(np.ceil(np.ptp(k, 1).max() + 2 * half)) + 2 * reach + 2)
        if half == 0: share = np.sinc(c - k[..., None]) ** 2                # a tone in a transform without a window
        else: share = np.clip(np.minimum(c + 0.5, k[..., None] + half) - np.maximum(c - 0.5, k[..., None] - half), 0, 1) / (2 * half)
        return first, (share * on[..., None]).mean(1)

    def loud(self, scans=ON):
        """What a filter that knows the tone would measure in these scans together, for a `level` of 1. Noise in one sample is sqrt(2 / DOF) of its level, and the
        best filter has S/N = sqrt(sum of (signal / noise)^2)."""
        return np.sqrt(sum(((self.gain[i] * self.spread(i)[1]) ** 2).sum() for i in np.flatnonzero(scans)) * DOF / 2)

    def set_strength(self, snr, scans=ON): self.snr, self.level = snr, snr / self.loud(scans)


def log_between(rng, lo, hi, n=None): return np.exp(rng.uniform(np.log(lo), np.log(hi), n))


def twinkle(rng, much):
    """The strength in each of six scans, on average 1. `much` is its standard deviation: near 0 if the gas between the stars scatters little, 1 if it scatters
    much, and then the strengths are spread exponentially (Brzycki et al. 2023, arXiv:2307.08793, equation 4). The steps in between, a gamma distribution, are our choice."""
    much = max(much, 0.01)
    return rng.gamma(much ** -2, much ** 2, 6)


def draw(rng, kind, starts):
    """Any tone, hidden or not. The caller says in which scans it is on."""
    while True:
        tone = Tone(kind, rng.uniform(0, CHANS * DF), rng.choice([-1, 1]) * log_between(rng, SLOWEST, FASTEST), starts, rng.uniform(-BEND, BEND))
        if kind == "wide": tone.width = log_between(rng, 10, 300)
        if kind == "pulsed": tone.period, tone.duty, tone.phase = log_between(rng, 40, 300), rng.uniform(0.1, 0.5), rng.uniform()
        if kind == "slow": tone.drift /= 5
        tone.gain = twinkle(rng, 2 if kind == "fitful" else rng.uniform())
        ends = tone.place(np.array([0, starts[-1] + T]))
        seen = all(tone.spread(i, 0)[1].sum() > 0 for i in range(6))        # a pulse has to fall into every scan
        if ends.min() > 1000 and ends.max() < CHANS * DF - 1000 and seen: return tone


def hidden(rng, starts, kinds=KINDS):
    out = []
    for kind in kinds:
        for i in range(EACH):                                               # one in each twelfth of the range of strengths, so that luck decides less
            tone = draw(rng, kind, starts)
            tone.gain[~ON] = 0
            tone.set_strength((STRONGEST if kind == "strong" else WEAKEST) * (STRONGEST / WEAKEST) ** ((i + rng.uniform()) / EACH))
            out.append(tone)
    return out


def decoys(rng, starts):
    """Like `hidden` in everything but where they are heard. By chance one could be all but silent beside the target, and then nobody could tell. So its strengths
    there, and only there, are drawn again until it is at least half as loud as on the target."""
    out = []
    for kind in KINDS:
        for i in range(DECOYS):
            tone = draw(rng, kind, starts)
            pattern = np.ones(6, bool)
            if rng.uniform() < 0.3:
                while pattern.all() or not pattern[ON].any() or not pattern[~ON].any(): pattern = rng.uniform(size=6) < 0.5
            tone.gain[~pattern] = 0
            while tone.loud(~ON) < tone.loud() / 2: tone.gain[~ON] = (twinkle(rng, rng.uniform()) * pattern)[~ON]
            tone.set_strength(WEAKEST * (STRONGEST / WEAKEST) ** ((i + rng.uniform()) / DECOYS))
            out.append(tone)
    return out


def crowd(rng):
    """How many others there are: half of the scenes have none, a fifth have 8 or more, a tenth 27 or more, and none has more than 300. So the plain search finds about
    as many transmitters here as in 72 real channels (NUMBERS.md, "How busy a scene is")."""
    return min(300, int((1 / max(rng.uniform(), 1e-9) - 1) ** 1.5))          # n or more in 1 of 1 + n^(2/3) scenes


def others(rng, starts):
    """Everything else that transmits."""
    out = []
    for _ in range(crowd(rng)):
        tone = draw(rng, rng.choice(KINDS, p=[0.8, 0.1, 0.1]), starts)
        if rng.uniform() < 0.6: tone.drift = tone.bend = 0.0
        if rng.uniform() < 0.1: tone.gain *= rng.uniform(size=6) < 0.5      # comes and goes by itself, and by chance as a hidden signal does
        if not tone.gain.any(): continue
        tone.set_strength(min(6 / rng.uniform(), 1e5), tone.gain > 0)       # N(>S) falls as 1/S
        out.append(tone)
    return out


def level(rng):
    """Noise level of each channel: the shape of a coarse channel, ripples, and now and then a step or a hump."""
    x = (np.arange(CHANS) + 0.5) / CHANS
    edge = np.clip(np.minimum(x, 1 - x) / 0.12, 0, 1)
    y = 0.5 + 0.5 * edge * edge * (3 - 2 * edge)
    for n in (1, 2, 3, 5): y *= 1 + 0.02 * np.sin(2 * np.pi * (n * x + rng.uniform())) * rng.uniform()
    if rng.uniform() < 0.2: y *= 1 + rng.uniform(0.05, 0.25) * (x > rng.uniform(0.05, 0.95))
    if rng.uniform() < 0.2: y *= 1 + rng.uniform(0.1, 0.5) * np.exp(-0.5 * ((x - rng.uniform()) / rng.uniform(0.01, 0.05)) ** 2)
    return y


def excess(rng, tones, scan, blocks, centre=5):
    """Power above the noise in each sample: of pure tones, and of transmitters that are noise themselves."""
    pure, noisy = np.zeros((2, SPECTRA, CHANS))
    rows = np.arange(SPECTRA)[:, None]
    for tone in tones:
        if tone.gain[scan] == 0: continue
        bright = tone.level * tone.gain[scan]
        first, share = tone.spread(scan, 6 if tone.width else int(np.clip(np.sqrt(bright * 5), 6, 1500)))
        c = first[:, None] + np.arange(share.shape[1])
        ok = (c >= 0) & (c < CHANS)
        np.add.at(noisy if tone.width else pure, (np.broadcast_to(rows, c.shape)[ok], c[ok]), (bright * share)[ok])
    pure[:, CHANS // 2] += centre                                           # the receiver's own line in the middle
    for lo, wide, high in blocks: noisy[:, lo:lo + wide] += high * rng.uniform(0.5, 1, (SPECTRA, 1))
    return pure, noisy


def sample(noise, pure, noisy, level):
    """What the receiver measures: chi squared, and the last of its DOF parts carries the tone."""
    y = 2 * noise.standard_gamma((DOF - 1) / 2, pure.shape)
    y += (noise.standard_normal(pure.shape) + np.sqrt(DOF * pure / (1 + noisy))) ** 2
    return y * (1 + noisy) / DOF * level


def scans(secret, tones):
    """The six scans, float32[spectrum, channel]. Everything is drawn and computed in float64. The last line rounds, and nothing else does."""
    rng = stream(secret, "band")
    shape = level(rng)
    blocks = [(int(rng.uniform(0, CHANS)), int(log_between(rng, 4e3, 4e4)), log_between(rng, 0.03, 1)) for _ in range(rng.poisson(0.5))]
    for i in range(6):
        noise = stream(secret, f"noise {i}")
        pure, noisy = excess(stream(secret, f"blocks {i}"), tones, i, blocks)
        own = shape * (1 + 0.003 * noise.standard_normal())                 # from one scan to the next all levels change a little
        yield (sample(noise, pure, noisy, own) * 2.0 ** 33).astype("<f4")   # about the numbers in a real file


def header(i, start):
    def text(s): return struct.pack("<i", len(s)) + s.encode()
    out = text("HEADER_START")
    for k, v in (("telescope_id", 6), ("nchans", CHANS), ("nbits", 32), ("nifs", 1), ("data_type", 1)): out += text(k) + struct.pack("<i", v)
    for k, v in (("tstart", 59000 + start / 86400), ("tsamp", DT), ("fch1", FCH1), ("foff", -DF / 1e6), ("src_raj", 0 if ON[i] else 100.0), ("src_dej", 0)):
        out += text(k) + struct.pack("<d", v)
    return out + text("source_name") + text("TARGET" if ON[i] else "ELSEWHERE") + text("HEADER_END")


def names(folder): return [os.path.join(folder, f"{i + 1}.{'on' if ON[i] else 'off'}.fil") for i in range(6)]


def tones_of(secret, kinds=KINDS):
    """The hidden signals, and all other transmitters. The decoys come first among these."""
    rng, starts = stream(secret, "interference"), times(secret)
    return hidden(stream(secret, "hidden"), starts, kinds), decoys(rng, starts) + others(rng, starts)


def save(folder, starts, scans):
    """Writes the six files. All of them get the same time."""
    os.makedirs(folder, exist_ok=True)
    for i, (path, start, y) in enumerate(zip(names(folder), starts, scans)):
        with open(path, "wb") as f: f.write(header(i, start)); y.tofile(f)
        os.utime(path, (0, 0))


def write(secret, folder, kinds=KINDS):
    """Makes a scene and returns its hidden signals. They are nowhere in the folder."""
    answers, rest = tones_of(secret, kinds)
    save(folder, times(secret), scans(secret, answers + rest))
    return answers


def rows(answers):
    """The answers as score.py reads them."""
    return [dict(kind=a.kind, freq_mhz=f"{mhz(a.at):.9f}", drift_hz_s=f"{a.drift:.6f}", width_hz=f"{a.width:.1f}", period_s=f"{a.period:.1f}", duty=f"{a.duty:.2f}",
                 snr=f"{a.snr:.2f}") for a in answers]


def save_answers(path, answers):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, rows(answers)[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows(answers))


def mhz(hz): return FCH1 - (CHANS - 1) * DF / 1e6 + hz / 1e6


if __name__ == "__main__":
    save_answers(sys.argv[2].rstrip("/") + ".csv", write(sys.argv[1].encode(), sys.argv[2]))
