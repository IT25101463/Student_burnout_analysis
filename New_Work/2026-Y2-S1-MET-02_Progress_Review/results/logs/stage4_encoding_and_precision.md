# Stage 4 - Encoding and Precision Decisions

- Gender: fixed one-hot columns Female, Male, Other.
- Main deployment condition: realistic predictors for training and testing.
- Academic reference: full predictors for training and testing.
- Robustness condition: train on full predictors and test on realistic predictors.
- Targets are unchanged; `burnout_score` is not rounded.
- Final CV pipelines must fit encoding inside each fold.
