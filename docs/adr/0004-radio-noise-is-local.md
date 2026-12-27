# 0004: The radio channel measures noise where it is used

turboSETI, the usual tool, takes one noise figure for a whole coarse channel and keeps only the
brightest hit within 784 channels. Its figure includes the receiver's rolloff, so it is typically 3.25
times too large ([Choza et al. 2024](https://arxiv.org/abs/2312.03943)), and a weak tone beside
bright interference is dropped without a word.

We measure the median and the median absolute deviation of every 1,024 channels (about 3 kHz). We widen
steep lines to cover the channels they cross during one spectrum. Instead of dropping what lies near a
bright line, we take the bright line out and search again behind it, up to three times.

Two consequences:

- Our S/N is **not** turboSETI's. The same tone scores several times higher here, so thresholds and
  published S/N values cannot be compared directly.
- turboSETI's method stays in the code (`Method.TurboSeti`, `legacy_noise`) for one purpose: to
  reproduce its published Voyager 1 numbers exactly in `the-search verify`.
