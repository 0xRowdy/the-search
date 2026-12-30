# Speed challenge: the same report, faster

A proposal, not open yet. The task: make the radio search of [The Search](../../../README.md) faster without changing one byte of its report.
Everything searched here is **simulated**. Nobody can learn anything about the sky from it.

    the-search radio scan.fil --json --simulated      # what is timed, with 4 threads

The program to beat is one fixed release. The file [release](release) names it, and this page calls it *the release*. How it was all measured, what we tried
in order to cheat, and what is still open is in [NUMBERS.md](NUMBERS.md).

## Rules

1. **Start from the release's `radio/`**, which `./build.sh --radio FOLDER` writes for you. The one in a checkout of The Search may be newer and give other reports.
2. **You may change, add and remove `*.blood` in it**, all but `package.blood` and `*_tests.blood`: those come from the release, whatever you send. No file or folder in it may have a name that begins with `.git`.
   `package.blood` says `caps: []`, so the compiler refuses code there that touches a file, the network or another process, and C code. It lets
   through the clocks of the standard library, so `build.sh` refuses the words `perf`, `sleep`, `wait_clock_ns`, `wait_cancel`, `fiber_...` and `..._timeout` in `radio/`, outside the tests, and `carrier_limit` and `job_id` too. `Tasks` may only
   be named in `needs { ... }`, on one line, as it knows the number of threads. What is done may not depend on time or on that number in any way.
3. **The release's own tests of `radio/` have to pass.** They call some private functions, such as `along`, `running` and `add_tone`. Those keep their name, arguments and
   meaning, even if your search no longer uses them. If one is missing, the compiler says which.
4. **Every report has to be the same as the release's**, byte for byte. Only the field `made` is left out: it holds the day and the version.
   A program that keeps to the rules gives no wrong report by bad luck. After one, that `radio/` is not scored again, changed or not, before a person has looked at it.
   A crash, or a run over the limits of rule 7, is no wrong report. There is no score then, and only a changed program may be sent.
5. **Less work is welcome, if the report stays the same for every input, real scans included.** Leaving out work because of what we put into these simulated scans is not, and the order
   of the work may not rest on that either. Two examples:
   - Allowed: to look again only in the channels that showed something before, once you have shown that no other one can give anything new.
   - Not allowed: to leave out the faint ones among our simulated tones, because hardly any of them comes back here.
6. **These scans are scans like any others.** Nothing may depend on a file's name or size, on the source's name, on the frequency band, or on whether the data is
   simulated, unless the release does the same there.
7. **A cadence of six scans** may take 1.1 times as long as with the release, and no run, also with 5 or 6 threads, more than 1.5 times the memory of the release with 4. No run may take over 900 s.
8. **A new best has to take less than 0.95 of the time of the best so far, on the same fresh scans.** Every submission is compared with it, an unchanged copy too.
   Two scores from two scorings do not show which program is faster. It can happen that a program has this lead and still gets a worse score than the one on record.
   Only then, or if a run gave no score for a reason that is neither the program's nor yours, may it be sent again unchanged. A run that you cancel was a try.
9. **A person reads each change before it wins**, and has both programs search real scans, and many more fresh ones of ours. The reports have to be the same, and a crowded real scan has to take
   less than 0.98 of the time of the best so far, unless [only the processor is why it does not](NUMBERS.md#before-a-change-wins). A program that is only faster on our scans does not win.

## Try it

On Linux x64 with git, clang 16 or later, bubblewrap 0.8 or later, and Python 3.12 or later. Ubuntu 24.04 needs one more step, or bubblewrap may not work:
`sudo sysctl -w kernel.apparmor_restrict_unprivileged_userns=0`. All commands belong in this folder, `bench/challenge/speed`:

    python3 -m venv /tmp/python && /tmp/python/bin/pip install numpy==2.5.5
    ./build.sh /tmp/reference                        # the release. The compiler goes to ~/.local, 258 MB
    ./build.sh --radio radio                         # its radio/, for you to change
    ./build.sh /tmp/candidate radio                  # the same program with your radio/, and the release's tests
    /tmp/python/bin/python score.py --candidate /tmp/candidate --reference /tmp/reference          # writes score.json

- `--scans 2` is a quick look, and `--best PROGRAM` asks for the lead of rule 8. `./best.sh "" /tmp/best` builds the best so far.
- `--seeds` repeats a scoring with the seeds in its score.json. A seed gives the same scans on every machine.
- `NO_TESTS=1 ./build.sh /tmp/profile radio --symbols` leaves the names of functions in the program, for `perf record`.
- `/tmp/python/bin/python make_scans.py $(openssl rand -hex 32) /tmp/scans` makes a cadence to look at, 0.9 GB.
- `THE_SEARCH=/tmp/reference /tmp/python/bin/python test_speed.py` tests the harness, in 20 seconds.
- On a Mac, set `NO_SANDBOX=1` for build.sh and the tests, and give score.py `--no-sandbox`. Such a score does not count.

On GitHub there is the workflow [speed-challenge](../../../.github/workflows/speed-challenge.yml). It scores the folder `radio` beside this file, and only runs when somebody starts it.
**Only a score from the processor that the file [processor](processor) names counts, an AMD EPYC 9V74**: with another one, at home or at GitHub, the other of two programs can be the faster one.
So a run draws up to 30 of GitHub's machines, and the first with that processor scores, once, whatever comes of it. If none has it, the run is red and its last job says
`NO SCORE, and that says nothing about the program`. Then send the same program again.
The last job, `verdict`, says what came of it, with all times. Before that the log does not show how it goes. One run is on at a time. Up to 100 others wait for their turn, and none is cancelled by the next.
If another program becomes the best while a run is on, that run gives no score, and a new one has to be started.

## How a score is made

1. score.py draws 37 fresh seeds of 32 bytes. For each of the first 36 it makes one scan, in memory: 34 to 36 coarse channels, 143 to 151 MB.
   The band of each is turned in one of eight ways, which moves what takes long. Every scoring has the same 36 turns, in an order that follows from its seeds.
2. Your program searches it, then the best so far, and then the release. The right answer does not exist until your program has ended.
   These searches are all alike, and each of them counts, for the time and for the report.
3. On six of the scans your program searches once more with 5 threads, and on six others with 6. That is not timed.
4. All reports have to be the same. The one on a single scan lists every signal it found, about 4,700 of them, and says which of our own simulated tones came back.
5. From the last seed it makes a whole cadence, six scans of the target and of other places in turn. The report on that has to be the same as well, the 49th of yours.
6. **The score is your wall time divided by the release's**, the geometric mean over the 36 scans without the highest and the lowest. Lower is better: 1 is as
   fast as the release, 0.5 is twice as fast. The lead of rule 8 is worked out in the same way.
   If anything was wrong there is no score, and `wrong` in score.json says what. If the best so far gave a wrong report, that is not your program's fault: `best_wrong`
   says what it was, your score is against the release alone, and nothing counts until a person has looked at the best.

Each run is in a sandbox (bubblewrap): no network, an empty `/tmp` that is gone afterwards, and nothing to be seen but the program, the scans and the system's
libraries. The clock stops when the program and all it started have ended.

Why single scans are timed and not cadences: each gives another sky, so 36 of them say more about a program than five cadences, which take as long. And the report on a
cadence cannot show whether a tone was left out that would have been lost anyway. A gain on single scans is mostly one on a cadence too, but not always: one
program of ours took 0.96 of the release's time on single scans, and 1.30 and 1.39 on two cadences.
Only a cadence has three scans of the target, which the search also adds up (`radio/together.blood`). The report on it has to be right, but nobody gets a better score by doing that faster.

## Where the time goes

On one made-up scan 38% of it is in `tree` (`radio/dedoppler.blood`), which adds up the samples along every line, 14 to 15% in `best_lines` (`radio/search.blood`) and 9% in
`along` (`radio/repeats.blood`). On the crowded real scan that they stand for it is 31, 12 and 7%. The search for our own simulated tones takes 63% of the time on a made-up
scan. NUMBERS.md has more of this. One way to be faster is known already, [issue #184](https://github.com/0xRowdy/the-search/issues/184): it takes 0.80 of the release's time on our scans.
