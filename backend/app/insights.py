"""Filtered market statistics and fixed, chronological model diagnostics."""
from functools import lru_cache

import numpy as np
import pandas as pd

from . import analytics, prediction


def histogram(values, edges, labels):
    counts, _ = np.histogram(values, edges)
    return [dict(name=name, count=int(n)) for name, n in zip(labels, counts)]


def explore(df):
    if df.empty:
        return {'count': 0}
    sales = df.Global_Sales
    q1, median, q3 = sales.quantile([.25, .5, .75])
    fence = q3 + 1.5 * (q3 - q1)
    scores = []
    for col, label, maximum in [('Critic_Score', 'Critics', 100), ('User_Score', 'Players', 10)]:
        pairs = df[[col, 'Global_Sales']].dropna()
        corr = None
        if len(pairs) >= 3 and pairs.nunique().min() > 1:
            corr = round(float(pairs[col].corr(pairs.Global_Sales)), 3)
        bands = []
        for i in range(5):
            low, high = i * maximum / 5, (i + 1) * maximum / 5
            group = pairs.loc[pairs[col].between(low, high, inclusive='both' if i == 4 else 'left'), 'Global_Sales']
            bands.append(dict(name=f'{low:g}–{high:g}', count=len(group),
                              median=float(group.median()) if len(group) else None))
        scores.append(dict(label=label, rated=len(pairs), correlation=corr, bands=bands))
    return dict(count=len(df), mean=float(sales.mean()), median=float(median), fence=float(fence),
                outliers=int((sales > fence).sum()), scores=scores,
                distribution=histogram(sales, [0,.1,.25,.5,1,2,5,np.inf],
                                       ['<0.1','0.1–0.25','0.25–0.5','0.5–1','1–2','2–5','5+']))


def diagnostics(data_path, model_path):
    if not data_path.is_file() or not model_path.is_file():
        raise analytics.ResourceUnavailable('Model diagnostics require both the CSV and trained model.')
    return _evaluate(data_path, data_path.stat().st_mtime_ns, model_path, model_path.stat().st_mtime_ns)


@lru_cache(maxsize=2)
def _evaluate(data_path, data_version, model_path, model_version):
    df = analytics.load_data(data_path).dropna(subset=['Genre', 'Year_of_Release'])
    train = df[df.Year_of_Release.between(1980, 2013)]
    test = df[df.Year_of_Release.between(2014, 2015)]
    if train.empty or test.empty:
        raise analytics.ResourceUnavailable('Both training and test years are required.')
    bundle = prediction.load_bundle(model_path)
    pre, model = bundle['preprocessor'], bundle['model']
    actual = test.Global_Sales.to_numpy()
    estimated = np.expm1(model.predict(pre.transform(test[prediction.FEATURES])))
    residual = actual - estimated
    # Group the dummy columns for each original feature before displaying importance.
    encoder = pre.named_transformers_['categorical']
    widths = [len(values) for values in encoder.categories_] + [1]
    importance = []
    if sum(widths) == len(model.feature_importances_):
        weights = np.split(model.feature_importances_, np.cumsum(widths)[:-1])
        importance = [dict(name=k, value=round(float(w.sum()) * 100, 2))
                      for k, w in zip(prediction.CATEGORICAL + ['Year'], weights)]
    return dict(count=len(test), importance=importance,
                mae=float(np.abs(residual).mean()),
                baseline=float(np.abs(actual - train.Global_Sales.median()).mean()),
                points=[dict(actual=float(x), estimate=float(y)) for x,y in zip(actual, estimated)],
                errors=histogram(residual, [-np.inf,-1,-.5,-.1,.1,.5,1,np.inf],
                                 ['<−1','−1 to −.5','−.5 to −.1','±.1','.1 to .5','.5 to 1','1+']))
