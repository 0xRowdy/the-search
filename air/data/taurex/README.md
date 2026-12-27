# Spectra from another program

`spectra.csv` holds seven transmission spectra made with [TauREx](https://github.com/ucl-exoplanets/TauREx3) 3.4.0 by
`make_spectra.py`: depth in ppm for each bin of `air/data/opacity`. `air/model_tests.blood` compares our model with them.

What the comparison covers, and what it does not:

- **One gas:** both programs use the same line lists and the same way of tabling them. TauREx has the full tables (R = 1000,
  sixteen shares) and ours has the small ones, so this tests our code and the shrinking.
- **Mixtures:** TauREx uses cross-sections at R = 15,000, line by line. That tests our assumption that the lines of two gases
  overlap at random.
- **Hot water:** TauREx's own two kinds of table differ by 78 ± 72 ppm for WASP-39 b with water alone. So for the hot mixture,
  only what CO2 and CH4 add comes from the cross-sections.
- **Not covered:** temperature that changes with height, and errors in the line lists, which both programs share.
