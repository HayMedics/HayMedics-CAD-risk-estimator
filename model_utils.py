"""Custom transformer + feature engineering used by the saved model.
This MUST be importable so joblib can reload the model on the server."""
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin


def engineer(d):
    """Stateless clinical feature engineering. DataFrame in -> DataFrame out."""
    d = d.copy()
    d["age_sex_interaction"] = d["age"] * d["sex"]
    d["bp_map"] = d["trestbps"]
    d["framingham_points"] = (0.04*d["age"] + 6*d["sex"] + 0.01*d["chol"]
                              + 0.02*d["trestbps"] - 0.03*45)
    d["metabolic_syndrome"] = (d["fbs"].fillna(0)
                               + (d["trestbps"] >= 130).astype(int)
                               + (d["chol"] >= 240).astype(int))
    d["hr_reserve"] = (220 - d["age"]) - d["thalach"]
    d["high_risk_ett"] = (((d["oldpeak"] >= 2) & (d["slope"] == 0)
                           & (d["exang"] == 1))).astype(int)
    bins = [-np.inf, 120, 130, 140, 180, np.inf]
    d["bp_category"] = pd.cut(d["trestbps"], bins=bins, labels=[0,1,2,3,4]).astype(int)
    d["trestbps_outlier"] = (d["trestbps"] > 180).astype(int)
    d["chol_outlier"]     = (d["chol"] > 400).astype(int)
    d["thalach_outlier"]  = (d["thalach"] < 80).astype(int)
    return d


class Winsorizer(BaseEstimator, TransformerMixin):
    """IQR winsorization (capping_method='iqr', tail='both', fold=1.5)."""
    def __init__(self, fold=1.5):
        self.fold = fold
    def fit(self, X, y=None):
        X = pd.DataFrame(X); self.cols_ = X.columns
        q1 = X.quantile(0.25); q3 = X.quantile(0.75); iqr = q3 - q1
        self.lo_ = q1 - self.fold*iqr; self.hi_ = q3 + self.fold*iqr
        return self
    def transform(self, X):
        X = pd.DataFrame(X, columns=self.cols_)
        return X.clip(lower=self.lo_, upper=self.hi_, axis=1)
    def get_feature_names_out(self, names=None):
        return np.asarray(self.cols_)
