# The texts for the project on Zooniverse

For the first pilot of [ADR 0008](../../../docs/adr/0008-a-small-volunteer-pilot.md). [steps.md](steps.md) says where each one goes. Copy only what is inside a box.

## 1. Project name

```
Stars That Dim
```

## 2. Short description

```
Some stars lose a part of their light for a few hours. Tell us what shape that has.
```

## 3. Introduction

```
Our program found stars that lose a part of their light for a few hours. It used public data of the Roman Space Telescope. It can find such dips, but it cannot say what they look like. You can.

**You look at one picture and answer one question.** You need no training. Do as many as you like.

**Each dip most likely has an ordinary reason**, so do not expect anything spectacular. A, B and C all occur. This is a small first round with 120 pictures. It tests us and our question, not you.

**Some pictures are SIMULATED.** We made them, so we know the answer. They show how far we can trust the answers about the others. When the round is over, we tell you which ones they were.

AI agents help us to write our programs, and they wrote these texts. The answers that we count come from people.

**Please log in before you begin.** We can only count answers from people with an account.
```

## 4. Research

```
## What we want to find out

A star can lose light for a few hours for many reasons. A second star can pass in front of it, or the star itself swells and shrinks. The shape of the dip helps to tell which.

Our program finds dips, but it cannot tell their shapes. Whoever writes a program that can has to test it on real, faint dips whose shape people agree on. Hardly any list has them.

**That is what your answers give.** Five people look at each picture. If at least four of them say the same, we call it a judged picture. Whoever writes a program that tells the shapes apart can then test it on these pictures.

## Who we are, and what this has to do with life

The Search is an open project that looks for signs of life in public telescope data. Nobody has found any so far, and we have not either. A strange dip would not be a sign of life. Most strange things in the sky turn out to have an ordinary reason, and so we have to know the ordinary things well.

Everything is public: [the program, the data and what we found](https://github.com/0xRowdy/the-search). **Please do not look for the pictures there while the round is running.** Then your answer would say what stands in our lists, and we want to know what you see.

## What happens with your answers

- Our program's results do not change because of a vote. What you say goes into a test for new programs.
- We publish how often people were right about the pictures whose answer we know, also if it goes badly.
- We publish the light of half of the judged pictures as numbers, with the answers. The other half we keep back, to test new programs on pictures that their authors have not seen. **We publish no names, and nothing about who said what.** Zooniverse gives us the login name with each answer. We need it only to count each person once.

## Where the pictures come from

The Roman Space Telescope looked at a part of the Large Magellanic Cloud, a small galaxy next to ours, 145 times in 21 hours. Each picture shows how bright one star was each time.

*This work is based in part on observations made with the NASA Nancy Grace Roman Space Telescope. Roman is supported by NASA's Science Mission Directorate. The data were obtained from the Mikulski Archive for Space Telescopes at the Space Telescope Science Institute, which is operated by the Association of Universities for Research in Astronomy, Inc., under NASA contract NAS5-26555 for Roman. These observations are associated with the Commissioning Program, PID 1018. Which stars were known before comes from the OGLE Collection of Variable Stars (pairs of stars: Glowacki et al. 2024, Acta Astronomica 74, 241; RR Lyrae stars: Soszyński et al. 2016, Acta Astronomica 66, 131, and 2019, 69, 87).*
```

## 5. FAQ

```
## Was my answer right?

We tell nobody during the round, because then you would look at the next pictures in another way. When the round is over, we publish what was shown in each picture.

## I am not sure. What now?

If you lean clearly to one choice, choose it. If it is a coin toss, choose "I cannot tell". That helps too: it tells us that the picture or our question is not good enough.

## Can I find something new?

Do not expect it. If people agree that a dip is lopsided or has two bottoms, one of us looks at it more closely. That is all it means.

## Why is the scale different in each picture?

Some dips take a third of the light, others a twentieth. Each picture is drawn so that you see as much as possible.

## How long does it take?

We guess half a minute for each picture. There are 120, but nobody has to do them all.

## Why should I not talk about single pictures?

If you know what others said, five answers are no longer five. Please wait until the round is over.

## What does AI do here?

The Search is developed with the help of AI agents. They wrote the program that found the dips, the scripts that draw the pictures and count the answers, and these texts. The answers that we count come from people. We use them to test programs. We also publish them, so others may use them to teach a program.
```

## 6. The question

Main text:

```
**What does the light of this star do?**

**First look left, at all 21 hours.** Does the light go up and down all the time (B), or is there one dip?

**Only if there is one dip, look right.** Blue is its lowest part, grey the mirror image. If they lie on each other, both sides are the same (A). If they lie apart, the dip is lopsided (C). Are there two bottoms? Then choose C.
```

The four choices, in this order, letter by letter. The script that counts the votes looks for exactly these.

```
A. One dip with one bottom, the same on both sides
```

```
B. It goes up and down all the time
```

```
C. One dip of another shape: lopsided, or with two bottoms
```

```
I cannot tell
```

Help text:

```
**First look left.** Is there no stretch where the light stays the same or drifts slowly? Then choose **B**, even if you see only one full low part.

If one low part is much deeper than all others, that is one dip, even if the light wobbles beside it. **Only then look right.**

- Blue and grey lie on each other, with one bottom, pointed or flat: **A**.
- They lie apart: **C**. On one side about five blue points in a row are then all above or all below grey, and their bars do not reach it. A few points apart is normal.
- Two bottoms with a hill between them: **C**, even if blue and grey lie on each other. The hill has at least three points in a row and is at least one and a half whole bars high.

**Stray points and gaps are normal.** The bars show how uncertain each point is. A small arrow at the edge is a point outside of the picture.

**If you lean clearly to one choice, choose it.** If it is a coin toss, choose **I cannot tell**.
```

## 7. The tutorial

Eight steps. A picture belongs to steps 2 to 7. It is in the folder `explain`.

Step 1, no picture:

```
# Welcome

You will see how bright one star was during 21 hours. **Tell us what its light does.**

The choices A, B and C all occur. Some pictures are SIMULATED. This round tests us and our question, not you.

Here are two examples of each choice.
```

Step 2, picture `A1.png`:

```
**A. One dip with one bottom, the same on both sides**

This one is SIMULATED. **First look left:** the light stays the same, drops once and comes back. So there is one dip.

**Then look right.** The grey points are the mirror image of the blue ones. They lie on each other, so both sides are the same. The bottom can be pointed or flat.
```

Step 3, picture `A2.png`:

```
**A again, while the light drifts**

This is a real star. Its light also rises and falls slowly, but there is one clear dip. So look right: both sides are the same.
```

Step 4, picture `B1.png`:

```
**B. It goes up and down all the time**

This is a real star. There is no stretch in which its light stays the same.

For B only the left side matters. Do not look right: there you see just one of the low parts.
```

Step 5, picture `B2.png`:

```
**B again, on a fainter star**

This one is SIMULATED: we let a faint star go up and down as a brighter one does.
```

Step 6, picture `C1.png`:

```
**C. One dip of another shape: lopsided**

This one is SIMULATED, but real stars can do this too. The light drops fast and comes back slowly. On the right blue and grey lie apart.

It can also be the other way round.
```

Step 7, picture `C2.png`:

```
**C. One dip of another shape: with two bottoms**

This one is SIMULATED, but real stars can do this too. Several points in a row form a hill in the middle of the dip, much higher than the bars are long. Here blue and grey lie on each other, but it is not A, because it has two bottoms.
```

Step 8, no picture:

```
# Now you

First left, and right only if there is one dip. If it is a coin toss, choose "I cannot tell". Then click "Done", not "Done & Talk".

**Are you logged in?** We can only count answers from people with an account.

You find these examples again under "Tutorial", next to the question. Thank you for helping!
```

## 8. A message to the people you ask

For you to change as you like. Send it to one person at a time.

```
Would you like to help me with something about stars? It takes as long as you want, half a minute for each picture.

You see how bright a star was during 21 hours, and you say what its light does: one dip, up and down all the time, or something else. You need to know nothing about astronomy.

Each dip most likely has an ordinary reason, so do not expect anything spectacular. It is a first test, of us and of our question, not of you. Some pictures are SIMULATED, so that we can see how well it works.

You need an account at zooniverse.org. That is free, and you give them an email address. Please log in before you begin, or your answers do not count. We publish the answers without names.

Please do not pass the link on for now, and do not talk with others about single pictures until the round is over.

Here it is: [link]
```

## 9. When it is over

Under About, Results. The numbers come from `result.md`, which `count.py` writes.

```
## Thank you!

[number] people gave [number] answers.

- Of the 45 pictures whose answer we knew (37 SIMULATED, 8 real), [number] got the right answer from at least four of five people.
- Of the 75 open dips, [number] now have an answer that at least four of five people gave.

[What each picture was, and all numbers](link)

This publication uses data generated via the Zooniverse.org platform, development of which is funded by generous support, including from the National Science Foundation, NASA, the Institute of Museum and Library Services, UKRI, a Global Impact Award from Google, and the Alfred P. Sloan Foundation.
```
