# 21. Six faint, lone lines, and how many come up where the star cannot be the sender

The radio search of the release [results-5](https://github.com/0xRowdy/the-search/releases/tag/results-5) adds the
three scans of a star up, and lists 100 of the tones that only this sum shows for each of its five searches. We looked
at all 500 in the raw scans. Nearly all are interference. Six are faint, lone lines that are there only in the scans
of the star. Here is how many such lines come up with the roles of the scans swapped, so that the star cannot be the
sender. Done on 2026-12-30 by one AI agent. A second one checked it with its own code ([its
review](https://github.com/0xRowdy/the-search/pull/221#issuecomment-8221601118)), and what it found wrong is mended
here.

**In short.** At the star six, with the roles swapped two, and two more that are less sure. Chance alone easily makes
a difference like that. So that there are six is no sign of a sender at the star.

## The six

1151.983011 MHz (Ross 128), 1385.110114, 1439.952967 and 1913.988527 MHz (Barnard's star), and 1124.999813 and
1499.984493 MHz (Lalande 21185). They have S/N 8.3 to 18.0 in the sum, and none drifts by more than 0.07 Hz/s. Two of
them lie just below 1125 and 1500 MHz, where all six scans have a very strong line. We do not know who sends them.

## With the roles swapped

We made the same lists for tones heard only beside the star, again 100 for each search. The program that sorts them is
[lone_lines.py](../../tools/check/lone_lines.py).

| Search | Listed on each side | The program, at the star | The program, roles swapped | By eye, at the star | By eye, roles swapped |
|---|---:|---:|---:|---:|---:|
| Ross 128 | 100 | 2 | 3 | 1 | 1, and 1 unsure |
| Wolf 359 | 100 | 0 | 0 | 0 | 0 |
| Lalande 21185 | 100 | 1 | 0 | 2 | 0, and 1 unsure |
| Barnard's star, 1.1 to 1.9 GHz | 100 | 4 | 4 | 2 | 0 |
| Barnard's star, 1.8 to 2.7 GHz | 100 | 3 | 1 | 1 | 1 |
| **All** | **500** | **10** | **8** | **6** | **2, and 2 unsure** |

- **The two** are 1439.989105 MHz (search of Ross 128) and 2259.546267 MHz (Barnard's star).
- **The two less sure ones:** 1359.998842 MHz (Lalande 21185) has a strong line 1.2 kHz to each side, and 1442.833254
  MHz (Ross 128) lies among many other faint lines.
- **How large a difference would show?** With four beside the star, it would have taken 13 at the star to call it more
  than chance (Fisher's exact test, p below 0.05, as if no tone had to do with another).

## How we compared them

- **The same fixed limits for both kinds of tones.** The program puts aside bursts, echoes, combs (lines at equal
  distances) and what is there in the other scans too. With loose limits it left 59, the six among them: 25 at the
  star and 34 with the roles swapped. We looked at pictures of these, mixed and without names. The other 466 swapped
  tones we did not look at one by one. The reviewer measured all 1,000 with a program of their own and found no
  further lone line.
- **The program alone leaves 10 at the star and 8 with the roles swapped.** It is coarser than looking. Six of those
  10 we know to be interference, and two of our six it leaves out, because louder lines are close by. With other
  limits it leaves 6 to 15 at the star and 6 to 14 with the roles swapped.

## What that does not say

- **Who sends any one of the six.** One unusual line among them would not show in this comparison.
- **The comparison is not quite even.** The three scans of the star all point at one place, but in four of the five
  searches the three beside it point at three different places. Some interference depends on where the telescope
  points, and can come back more easily where it points at the same place.

## A line where nobody may send

1424.790929 MHz (Lalande 21185) lies in a band that is kept free of senders, and the report calls it not fully
checked. By hand we found what it is: one of many lines 1 kHz apart that wander together, and they are in all six
scans.
