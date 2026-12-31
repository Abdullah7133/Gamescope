# GameScope model — prediction and limitations
Source: https://github.com/Abdullah7133/Gamescope/blob/main/notebooks/04_machine_learning.ipynb

The GameScope model is a Random Forest trained with one-hot encoded platform, genre and publisher plus numeric release year. The model predicts the log1p-transformed target; the inverse expm1 transformation returns an estimate in millions of copies. Regional sales, review scores and counts are not pre-release inputs. Missing years and genres were excluded from model-specific training, while unknown publishers were retained.

Model selection used 2013 validation releases after fitting on 1980–2012 data. The selected configuration was retrained on 1980–2013 and evaluated on reserved 2014–2015 releases. The median baseline is a constant prediction from the training median. MAE measures average absolute error; RMSE emphasizes larger errors; R squared describes improvement in squared error relative to the evaluation mean. A low R squared indicates limited explanatory power, not necessarily a programming error.

Commercial success depends on factors absent from these four inputs. Historical records have unequal observation periods; new platforms and publishers are not reliably represented and tree models do not extrapolate future years well. All predictions should be viewed as approximate historical-data-based estimates. They are not forecasts validated for the contemporary market.
