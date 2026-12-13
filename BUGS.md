# BUGS

The six issues below are the six rules stated in the assessment. The original starter code must be
committed unchanged first, and each fix should have its own failing test and `Fix:` commit.

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | pct_change | Wrong percentage denominator | Divides by new value | Divide by old value | Compare 200 → 250 and 250 → 200 with expected values |
| 2 | sample_std | Population rather than sample SD | Divides by n | Divide by n - 1 | Compare with expected sample SD |
| 3 | proportion_ci | Interval too narrow | Divides standard error by n instead of sqrt(n) | Use sqrt(p(1-p)/n) | Compare with expected interval |
| 4 | two_sided_p | Wrong for negative z and one-sided | Uses 1 - CDF(z) | Use 2 * (1 - CDF(abs(z))) | Test positive, negative and zero z |
| 5 | bonferroni | Divides p-values instead of adjusting upward | Uses p/k | Multiply by number of tests and cap at 1 | Compare three p-values with expected adjusted values |
| 6 | mape | Crashes when actual is zero | Divides by every actual value | Skip zero-actual weeks | Test a series containing zero |
