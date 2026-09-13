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

StandardScaler was fitted using the training data only and then used to
transform both the training and testing data.

## SMOTE Application

SMOTE was applied only to the training data.

The test data was not oversampled.

The SMOTE configuration used:

- random_state = 42
- k_neighbors = 5
- default sampling strategy to balance minority classes with the majority class

## Original-Precision Dataset

The original numerical precision was retained before scaling and SMOTE.

## Rounded-Precision Dataset

The rounded numerical version was processed using the same train/test split
and SMOTE procedure.

## Result

SMOTE increased the representation of the minority classes in the training
data so that all three `risk_level` classes had equal representation.

The test set remained unchanged and therefore provides an unbiased dataset
for later model evaluation.

## Leakage Prevention

SMOTE was applied after the train/test split and only to the training data.
No information from the test set was used to generate synthetic observations.
