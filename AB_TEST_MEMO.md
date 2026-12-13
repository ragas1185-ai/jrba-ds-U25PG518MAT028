# A/B Test Decision Memo

## 1. Question
Did the one-page checkout (B) improve conversion compared with the old checkout (A)?

## 2. Was the test fair and big enough?
Run `python abtest.py` after adding the official experiment data. Check the A/B sample counts,
sample-ratio mismatch (SRM), and compare the achieved sample size with the planned sample size.
Do not claim the test was fair until the SRM check is reviewed.

## 3. Results
Insert the conversion, confidence interval, two-sided p-value and Welch revenue-test results
printed by your own program. Do not copy example values from the PDF as if they came from your run.

## 4. Segments
Review all device segments and the Bonferroni-adjusted p-values. A single unadjusted iOS p-value
is not enough to justify a separate decision when three device segments are being checked.

## 5. Recommendation
Make the rollout decision only after the official data has been analysed and the checks above
have been verified. If conversion improves but revenue per visitor is uncertain, monitor both
conversion and revenue per visitor during a controlled rollout.

## 6. Limits
A/B results apply to the tested period and population. Repeatedly checking significance and stopping
as soon as p < 0.05 (“peeking”) can inflate false-positive risk. Revenue per user includes zeros
and may be noisy. Do not infer long-term impact from four weeks alone.
