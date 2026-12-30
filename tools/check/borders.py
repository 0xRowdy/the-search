"""Where do the coarse channels of Green Bank's recorder begin in a file, and does its filter do the same in S band as in L band? For issue 208. Reads the
scans themselves and shares no code with the program.

    pip install numpy==2.5.5 h5py==3.16.0 hdf5plugin==7.1.0
    python3 -I borders.py middle FILE 0-307
    python3 -I borders.py noise FILE 200-202

FILE is an HDF5 file or its address on the web: then only the pieces in question are fetched, one after the other with a pause. The numbers are those of
coarse channels, from the first of the file. Only the first spectrum is read.

  middle  the recorder leaves a line in the middle channel of each coarse channel. Its S/N against the 64 channels to each side, and that 1 and 2 channels after
          it, a quarter of a coarse channel in, and 70 channels from its lower edge
  noise   what the fine structure of the noise at both sides of each border between these coarse channels has in common, exactly one coarse channel apart, by the
          distance from the border. If q of the power comes through, that is q / (1 + q)^2: both places hold noise of their own and some of the other's"""
import io, os, sys, time, urllib.request
import h5py, hdf5plugin, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from echoes import MHZ, leak


class Web(io.RawIOBase):
    """A file on the web. What is small comes in blocks that are kept, the rest as it is asked for."""
    BLOCK = 1 << 16

    def __init__(self, url):
        self.url, self.at, self.kept, self.fetched = url, 0, {}, 0
        with self.ask(method="HEAD") as r: self.size = int(r.headers["Content-Length"])

    def ask(self, **how):
        time.sleep(1)
        how["headers"] = {"User-Agent": "curl/8", **how.get("headers", {})}
        return urllib.request.urlopen(urllib.request.Request(self.url, **how), timeout=120)

    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.at

    def seek(self, to, whence=0):
        self.at = to + (0, self.at, self.size)[whence]
        return self.at

    def fetch(self, a, b):
        with self.ask(headers={"Range": f"bytes={a}-{b - 1}"}) as r:
            assert r.status == 206, "this server does not send pieces of a file"
            got = r.read()
        self.fetched += len(got)
        return got

    def readinto(self, out):
        n = min(len(out), self.size - self.at)
        if n <= 0: return 0
        if n > self.BLOCK: got = self.fetch(self.at, self.at + n)
        else:
            k = self.at // self.BLOCK
            if k not in self.kept: self.kept[k] = self.fetch(k * self.BLOCK, min((k + 1) * self.BLOCK, self.size))
            got = self.kept[k][self.at - k * self.BLOCK:][:n]
        out[:len(got)] = got
        self.at += len(got)
        return len(got)


def snr(x, at):
    """How far a channel stands out of the 64 to each side, and whether it is the highest of them."""
    beside = np.r_[x[max(0, at - 64):at], x[at + 1:at + 65]]
    mid = np.median(beside)
    return (x[at] - mid) / (np.quantile(beside, 0.84) - mid), x[at] > beside.max()


def middle(read, coarse, numbers):
    places = {"the middle": coarse // 2, "1 after it": coarse // 2 + 1, "2 after it": coarse // 2 + 2, "a quarter in": coarse // 4, "near the edge": 70}
    seen = {name: [] for name in places}
    for k in numbers:
        x = read(k)
        for name, at in places.items(): seen[name].append(snr(x, at))
    for name, all_ in seen.items():
        s = [v for v, _ in all_]
        print(f"{name:>13}: S/N {min(s):.1f} to {max(s):.1f}, half of them over {np.median(s):.1f}, the highest of 129 in {sum(top for _, top in all_)} of {len(s)}")


def fine(x):
    """Each channel less the mean of 41, in units of the noise's level, and nothing louder than five times the scatter: that would be no noise."""
    n = len(x) // 1024 * 1024
    sums = np.r_[0, np.cumsum(x[:n])]
    y = np.zeros(n)
    y[20:-20] = x[20:n - 20] - (sums[41:] - sums[:-41]) / 41
    y = y.reshape(-1, 1024) / np.median(x[:n].reshape(-1, 1024), 1)[:, None]
    scatter = np.median(abs(y)) / 0.6745
    return np.clip(y, -5 * scatter, 5 * scatter).ravel()


def noise(read, coarse, numbers):
    x = [fine(read(k)) for k in numbers]
    for lo, hi in ((3, 15), (15, 40), (40, 80), (80, 140), (140, 220), (220, 350)):
        a, b = round(lo / 1e3 / MHZ * coarse), round(hi / 1e3 / MHZ * coarse)
        common = []
        for one, two in zip(x, x[1:]):
            # The border between them lies at the end of the first and the start of the second. What is just after it is heard once more at the start of the first.
            for s in (slice(a, b), slice(coarse - b, min(coarse - a, len(one)))):
                common.append((one[s] * two[s]).sum() / np.sqrt((one[s] ** 2).sum() * (two[s] ** 2).sum()))
        q = np.array([leak(m) for m in np.linspace(lo, hi, 30) / 1e3])
        print(f"{lo:4} to {hi:3} kHz: in common {', '.join(f'{c:.3f}' for c in common)}, each to {(b - a) ** -0.5:.3f}. The filter gives {np.mean(q / (1 + q) ** 2):.3f}")


if __name__ == "__main__":
    what, path, numbers = sys.argv[1:]
    web = Web(path) if path.startswith("https://") else None
    with h5py.File(web or path, "r", rdcc_nbytes=16 << 20) as f:
        d, a = f["data"], f["data"].attrs
        coarse = round(MHZ / abs(a["foff"]))
        print(f"telescope {a['telescope_id']}, first channel at {a['fch1']} MHz, {d.shape[2] / coarse:g} coarse channels of {coarse}. "
              f"By its frequency the file begins {a['fch1'] / MHZ % 1 - 0.5:+.4f} of a coarse channel from where one of L band would")
        first, last = map(int, numbers.split("-"))
        {"middle": middle, "noise": noise}[what](lambda k: d[0, 0, k * coarse:(k + 1) * coarse].astype(float), coarse, range(first, last + 1))
    if web: print(f"{web.fetched / 1e6:.1f} MB fetched")
