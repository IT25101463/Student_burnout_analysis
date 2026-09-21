# SMOTE Class Balancing Decisions

## Objective

The classification target `risk_level` is severely imbalanced:

- Low: 1,529 observations
- Medium: 447 observations
- High: 24 observations

The High-risk class represents a very small proportion of the dataset.

## Method Selected

SMOTE (Synthetic Minority Over-sampling Technique) was selected to address
class imbalance in the classification training data.

## Train/Test Split

An 80/20 stratified train/test split was used.

The same train/test indices were applied to both the original-precision and
rounded-precision datasets to ensure a fair comparison.

## Scaling

Scaling is completed in the preceding preprocessing stage.

For both the original-precision and rounded-precision branches, the data is
split into training and testing sets using the same stratified 80/20 split.
`StandardScaler` is fitted only on the corresponding training data and then
used to transform the corresponding test data.

This class-balancing notebook loads the already-scaled training and testing
datasets and does not perform scaling again.

## SMOTE Application

SMOTE was applied only to the already-scaled training data.

The test data was not oversampled and remained completely untouched.

The SMOTE configuration used:

- `random_state = 42`
- `k_neighbors = 5`
- default sampling strategy to balance the minority classes with the majority class

The same configuration was applied independently to the original-precision and
rounded-precision training branches.

## Original-Precision Dataset

The original numerical precision was retained before scaling and SMOTE.

## Rounded-Precision Dataset

The rounded numerical version was processed using the same train/test split
and SMOTE procedure.

## Result

Before SMOTE, the training set contained:

- Low: 1,223
- Medium: 358
- High: 19

SMOTE generated synthetic observations for the minority classes so that the
training data contained:

- Low: 1,223
- Medium: 1,223
- High: 1,223

The resulting balanced training set therefore contains 3,669 observations.

The test set remains at 400 observations and is not modified by SMOTE.

## Leakage Prevention

SMOTE was applied after the train/test split and only to the training data.
No information from the test set was used to generate synthetic observations.
