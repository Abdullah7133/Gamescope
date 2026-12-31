"""Pandas analytics. Each row represents a game/platform release, not necessarily a unique title."""
import json
from functools import lru_cache
from pathlib import Path
import pandas as pd
import numpy as np

REGIONS = {'NA_Sales':'North America','EU_Sales':'Europe','JP_Sales':'Japan','Other_Sales':'Other'}
CATEGORIES = ['Platform', 'Genre', 'Publisher']
SALES = [*REGIONS, 'Global_Sales']
REQUIRED = ['Name','Platform','Genre','Publisher','Year_of_Release',*SALES]

class ResourceUnavailable(Exception):
    pass

@lru_cache(maxsize=4)
def _read_data(path, modified):
    try:
        df = pd.read_csv(path)
    except (OSError, ValueError) as exc:
        raise ResourceUnavailable('Could not read the cleaned CSV. Run notebook 02 and restart the API.') from exc
    missing = set(REQUIRED) - set(df.columns)
    if missing:
        raise ResourceUnavailable('Cleaned CSV is missing columns: ' + ', '.join(sorted(missing)))
    df = df.copy()
    for col in SALES + ['Year_of_Release']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    if not np.isfinite(df[SALES].to_numpy(dtype=float)).all() or df[SALES].lt(0).any().any():
        raise ResourceUnavailable('Sales columns contain invalid or missing values; regenerate the validated CSV.')
    for col, maximum in [('Critic_Score', 100), ('User_Score', 10)]:
        score = pd.to_numeric(df.get(col, pd.Series(np.nan, index=df.index)), errors='coerce')
        df[col] = score.where(score.between(0, maximum))
    return df

def load_data(path: Path):
    if not path.is_file():
        raise ResourceUnavailable('Cleaned data is missing. Run notebooks/02_data_cleaning.ipynb first.')
    return _read_data(str(path), path.stat().st_mtime_ns)

def valid_years(df):
    return df['Year_of_Release'].between(1980, 2016)

def apply_filters(df, genre=None, platform=None, publisher=None, year_from=None, year_to=None):
    result = df
    for key, value in [('Genre',genre),('Platform',platform),('Publisher',publisher)]:
        if value:
            result = result[result[key].eq(value)]
    if year_from is not None:
        result = result[result['Year_of_Release'].ge(year_from)]
    if year_to is not None:
        result = result[result['Year_of_Release'].le(year_to)]
    return result

def options(df):
    years = df.loc[valid_years(df), 'Year_of_Release']
    return {
        'genres': sorted(df['Genre'].dropna().unique().tolist()),
        'platforms': sorted(df['Platform'].dropna().unique().tolist()),
        'publishers': sorted(df['Publisher'].dropna().unique().tolist()),
        'year_min': int(years.min()) if not years.empty else 1980,
        'year_max': int(years.max()) if not years.empty else 2016,
    }

def records(df):
    return json.loads(df.to_json(orient='records', double_precision=8))

def ranking(df, group, limit=12):
    data = df.dropna(subset=[group])
    if group == 'Publisher':
        data = data[data[group].ne('Unknown')]
    out = data.groupby(group, sort=False)['Global_Sales'].agg(sales='sum', releases='size', median='median')
    if group == 'Publisher':
        out = out.join(data.groupby(group)[list(REGIONS)].sum())
    out = out.sort_values('sales', ascending=False).head(limit).reset_index().rename(columns={group:'name'})
    return records(out)

def overview(df):
    yearly = df.loc[valid_years(df)].groupby('Year_of_Release')['Global_Sales'].agg(sales='sum', releases='size').reset_index()
    yearly['Year_of_Release'] = yearly['Year_of_Release'].astype(int)
    yearly = yearly.rename(columns={'Year_of_Release':'year'})
    regional_genres = df.dropna(subset=['Genre']).groupby('Genre')[list(REGIONS)].sum().reset_index().rename(columns={'Genre':'name'})
    top = df.dropna(subset=['Name']).nlargest(10, 'Global_Sales')[['Name','Platform','Publisher','Global_Sales',*REGIONS]]
    regions = [{'name': name, 'sales': float(df[key].sum())} for key, name in REGIONS.items()]
    return {
        'kpis': {'releases':len(df), 'unique_titles':int(df['Name'].nunique()), 'global_sales':float(df['Global_Sales'].sum()),
                 'platforms':int(df['Platform'].nunique()), 'genres':int(df['Genre'].nunique()),
                 'median_sales':float(df['Global_Sales'].median()) if len(df) else None,
                 'unknown_years':int((~valid_years(df)).sum())},
        'yearly':records(yearly), 'genres':ranking(df,'Genre'), 'platforms':ranking(df,'Platform'),
        'publishers':ranking(df,'Publisher',10), 'regions':regions, 'regional_genres':records(regional_genres),
        'top_games':records(top),
    }

GAME_COLUMNS = ['Critic_Score','User_Score','Name','Platform','Genre','Publisher','Year_of_Release',*SALES]
SORT_COLUMNS = set(GAME_COLUMNS)

def games_page(df, search='', sort='Global_Sales', order='desc', page=1, page_size=20):
    if search:
        needle = search.strip()
        if needle:
            match = df['Name'].astype('string').str.contains(needle, case=False, regex=False, na=False)
            match |= df['Publisher'].astype('string').str.contains(needle, case=False, regex=False, na=False)
            df = df[match]
    df = df.sort_values(sort, ascending=order=='asc', na_position='last', kind='stable')
    total = len(df)
    start = (page-1)*page_size
    return {'items':records(df.iloc[start:start+page_size][GAME_COLUMNS]), 'total':total, 'page':page, 'page_size':page_size}


def analytical_context(df, filters):
    selected = apply_filters(df, **filters)
    summary = overview(selected)
    return {'scope':{k:v for k,v in filters.items() if v is not None and v != ''},
            'releases':summary['kpis']['releases'], 'global_sales':summary['kpis']['global_sales'],
            'median_sales':summary['kpis']['median_sales'], 'top_genres':summary['genres'][:3],
            'top_games':summary['top_games'][:3], 'top_platforms':summary['platforms'][:3], 'top_publishers':summary['publishers'][:3],
            'regions':summary['regions'], 'yearly':summary['yearly'], 'unit':'million copies'}
