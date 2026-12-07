# Team contributions

Six members. Each member owns one preprocessing step, one classifier
and one regressor. Every file a member produced starts with their ID, so
`IT25101463_*` finds all of one person's work.

## Dharshan S (IT25100604)

- **Preprocessing:** data cleaning and domain validation — [`IT25100604_Data_Cleaning.ipynb`](../notebooks/IT25100604_Data_Cleaning.ipynb)
- **Classifier:** XGBoost — [`IT25100604_XGBoost_Classifier.ipynb`](../notebooks/model_training/classification/IT25100604_XGBoost_Classifier.ipynb)
- **Regressor:** Random Forest — [`IT25100604_RandomForest_Regressor.ipynb`](../notebooks/model_training/regression/IT25100604_RandomForest_Regressor.ipynb)
- **Decision log:** [`stage1_data_cleaning_decisions.md`](../results/logs/stage1_data_cleaning_decisions.md)

## Rithika R K (IT25100885)

- **Preprocessing:** IQR outlier review — [`IT25100885_Outlier_Removal.ipynb`](../notebooks/IT25100885_Outlier_Removal.ipynb)
- **Classifier:** LightGBM — [`IT25100885_LightGBM_Classifier.ipynb`](../notebooks/model_training/classification/IT25100885_LightGBM_Classifier.ipynb)
- **Regressor:** Extra Trees — [`IT25100885_ExtraTrees_Regressor.ipynb`](../notebooks/model_training/regression/IT25100885_ExtraTrees_Regressor.ipynb)
- **Decision log:** [`stage2_outlier_decisions.md`](../results/logs/stage2_outlier_decisions.md)

## Marickar A A A (IT25101235)

- **Preprocessing:** feature engineering and leakage-safe feature selection — [`IT25101235_Feature_Engineering.ipynb`](../notebooks/IT25101235_Feature_Engineering.ipynb)
- **Classifier:** Random Forest — [`IT25101235_RandomForest_Classifier.ipynb`](../notebooks/model_training/classification/IT25101235_RandomForest_Classifier.ipynb)
- **Regressor:** Gradient Boosting, **the selected regression model** — [`IT25101235_GradientBoosting_Regressor.ipynb`](../notebooks/model_training/regression/IT25101235_GradientBoosting_Regressor.ipynb)
- **Decision log:** [`stage3_feature_selection.md`](../results/logs/stage3_feature_selection.md)

## Rasheed A A A (IT25101463)

- **Preprocessing:** encoding and realistic input precision — [`IT25101463_Encoding.ipynb`](../notebooks/IT25101463_Encoding.ipynb)
- **Classifier:** Extra Trees, **the selected classification model** — [`IT25101463_ExtraTrees_Classifier.ipynb`](../notebooks/model_training/classification/IT25101463_ExtraTrees_Classifier.ipynb)
- **Regressor:** LightGBM — [`IT25101463_LightGBM_Regressor.ipynb`](../notebooks/model_training/regression/IT25101463_LightGBM_Regressor.ipynb)
- **Decision log:** [`stage4_encoding_and_precision.md`](../results/logs/stage4_encoding_and_precision.md)

## Nivetha R (IT25101414)

- **Preprocessing:** stratified train/test split and scaling — [`IT25101414_Scaling.ipynb`](../notebooks/IT25101414_Scaling.ipynb)
- **Classifier:** SVM — [`IT25101414_SVM_Classifier.ipynb`](../notebooks/model_training/classification/IT25101414_SVM_Classifier.ipynb)
- **Regressor:** XGBoost — [`IT25101414_XGBoost_Regressor.ipynb`](../notebooks/model_training/regression/IT25101414_XGBoost_Regressor.ipynb)
- **Decision logs:** [`stage5_split_and_scaling.md`](../results/logs/stage5_split_and_scaling.md), [`stage5_scaling_decisions.md`](../results/logs/stage5_scaling_decisions.md)

## Jeniviya G A (IT25100689)

- **Preprocessing:** class balancing with SMOTE — [`IT25100689_Class_Balancing.ipynb`](../notebooks/IT25100689_Class_Balancing.ipynb)
- **Classifier:** KNN — [`IT25100689_KNN_Classifier.ipynb`](../notebooks/model_training/classification/IT25100689_KNN_Classifier.ipynb)
- **Regressor:** SVR — [`IT25100689_SVR_Regressor.ipynb`](../notebooks/model_training/regression/IT25100689_SVR_Regressor.ipynb)
- **Decision log:** [`stage6_balancing_decisions.md`](../results/logs/stage6_balancing_decisions.md)

## Shared group work

| Work | Location |
|---|---|
| Integrated preprocessing pipeline | [`group_pipeline.ipynb`](../notebooks/group_pipeline.ipynb) |
| Supplementary EDA | [`Supplementary_EDA_Visualizations.ipynb`](../notebooks/Supplementary_EDA_Visualizations.ipynb) |
| Logistic and Linear Regression baselines | [`notebooks/model_training/baselines/`](../notebooks/model_training/baselines/) |
| Cross-member comparison and final selection | [`Stage9_Group_Model_Comparison.ipynb`](../notebooks/Stage9_Group_Model_Comparison.ipynb) |
| Final report | [`reports/final_report/`](../reports/final_report/) |
| Prediction app | [`app/`](../app/) |
