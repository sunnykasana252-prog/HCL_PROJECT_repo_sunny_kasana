# Insights Summary (all figures from executed outputs)
1. **Imbalance:** 49 frauds in 28,471 rows (0.1721%). A do-nothing model is 99.83% 'accurate', so accuracy is not used for judging the rules.
2. **Overall performance at threshold 40:** 1,226 flagged; TP=31, FP=1,195, FN=18; precision 2.53%, recall 63.27%, F1 4.86%.
3. **Best rule:** Statistical Outlier catches all 31 true positives of the system and has 4.98% precision. The score threshold of 40 means the outlier rule alone is enough to raise a flag, so overall results are essentially the outlier rule's results.
4. **Weak rules:** Velocity (0.05%) and High Value (0.21%) have precision at or below the 0.1721% base rate; in this dataset fraud is not concentrated in high amounts (the $500+ tier has 0 frauds).
5. **Midnight:** fraud rate is 0.505% in hours 00-05 vs 0.142% otherwise (about 3.6x higher, but only 12 frauds, so treat as indicative).
6. **Risk bands:** fraud rate rises with band: Low 0.071%, Medium 0.571%, High 1.431%, Critical 12.5%. The Critical band has only 8 rows.
7. **Hours with most fraud:** hour 2 (6), hour 7 (6), hour 11 (5).
8. **Recommendation:** use the outlier score as the primary signal, review the velocity cohort definition (needs a real card ID), and tune the flag threshold using a held-out set.

> **Time-axis caveat:** the ULB dataset only provides `Time` = seconds since the first transaction. The project assumes the first transaction occurred at 00:00 on a reference date (2023-09-01), so 'midnight' means 'hours 00-05 of the dataset clock', not verified real-world local time.
