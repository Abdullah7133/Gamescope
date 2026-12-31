"""Load the exact notebook-exported model; never train from API requests."""
from functools import lru_cache
import logging
import joblib
import numpy as np
import pandas as pd
import sklearn
from .analytics import ResourceUnavailable

FEATURES = ['Platform','Genre','Year_of_Release','Publisher']
CATEGORICAL = ['Genre','Platform','Publisher']
LIMITATION = 'Historical model trained through 2013 and tested on 2014–2015 releases. Estimates are in millions of copies, not guaranteed forecasts or revenue. New platforms, publishers and market conditions may be poorly represented.'

@lru_cache(maxsize=3)
def _load_bundle(path, modified):
    try:
        bundle = joblib.load(path)  # Only the locally generated, trusted artifact.
        required = {'model','preprocessor','features','target_transform','sklearn_version'}
        if not required.issubset(bundle) or bundle['features'] != FEATURES or bundle['target_transform'] != 'log1p':
            raise ValueError('Unexpected model bundle schema')
        if bundle['sklearn_version'] != sklearn.__version__:
            raise ResourceUnavailable(f"Model was saved with scikit-learn {bundle['sklearn_version']}; API uses {sklearn.__version__}. Match versions or regenerate the model in the API environment.")
        return bundle
    except ResourceUnavailable:
        raise
    except Exception as exc:
        logging.getLogger(__name__).warning('Cannot load model: %s', exc)
        raise ResourceUnavailable('Unable to load the trusted model bundle. Run notebook 04 and check dependency versions.') from exc

def load_bundle(path):
    if not path.is_file():
        raise ResourceUnavailable('Model artifact not found. Run notebooks/04_machine_learning.ipynb through export.')
    return _load_bundle(str(path), path.stat().st_mtime_ns)

def get_model_options(bundle):
    enc = bundle['preprocessor'].named_transformers_['categorical']
    categories = {name:[str(v) for v in values] for name,values in zip(CATEGORICAL,enc.categories_)}
    return {'platforms':categories['Platform'], 'genres':categories['Genre'], 'publishers':categories['Publisher'],
            'training_year_min':1980,'training_year_max':2013,'test_year_max':2015, 'limitation':LIMITATION}

def predict(bundle, platform, genre, publisher, year):
    options = get_model_options(bundle)
    warnings = []
    for label, value, key in [('Platform',platform,'platforms'),('Genre',genre,'genres'),('Publisher',publisher,'publishers')]:
        if value not in options[key]:
            warnings.append(f'{label} {value!r} was unseen during training; its one-hot encoding is all zeros.')
    if year > 2013 or year < 1980:
        warnings.append('Year is outside the training period; tree models do not reliably extrapolate long-term trends.')
    if year > 2015:
        warnings.append('Year is beyond the held-out test period. This is an unvalidated historical-model estimate.')
    raw = pd.DataFrame([{'Platform':platform, 'Genre':genre, 'Publisher':publisher, 'Year_of_Release':year}], columns=FEATURES)
    encoded = bundle['preprocessor'].transform(raw)
    sales = float(np.expm1(bundle['model'].predict(encoded)[0]))
    if not np.isfinite(sales):
        raise ResourceUnavailable('The model returned a non-finite prediction.')
    return {'estimated_sales_millions':max(0.0,sales), 'estimated_copies':round(max(0.0,sales)*1_000_000),
            'input':{'platform':platform,'genre':genre,'publisher':publisher,'year':year},'warnings':warnings,'limitation':LIMITATION}
