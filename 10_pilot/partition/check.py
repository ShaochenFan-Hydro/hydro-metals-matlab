"""USGS DOI 10.5066/P9C9549V. Offline comparison of operational fractions."""
from pathlib import Path
import json
import hashlib
import pandas as pd

HERE = Path(__file__).resolve().parent
FILES = {f['name']: f for f in json.loads((HERE/'source.json').read_text(encoding='utf8'))['files']}
KEY = ['site', 'date']


def table(number):
    name = next(n for n in FILES if n.startswith(f'Table_{number}_') and n.endswith('.csv'))
    file = HERE/name
    if hashlib.md5(file.read_bytes()).hexdigest() != FILES[name]['checksum']['value']:
        raise ValueError(name)
    try:
        t = pd.read_csv(file, encoding='utf-8-sig')
    except UnicodeDecodeError:
        t = pd.read_csv(file, encoding='cp1252')
    t = t.rename(columns={'USGS Staion ID': 'site', 'Collection date': 'date'})
    t['date'] = pd.to_datetime(t.date, format='%m/%d/%Y').dt.strftime('%Y-%m-%d')
    t['code'] = t['Sample code'].str.replace(r'(spm|sm|s|wf|wuf)$', '', regex=True)
    return t


def main():
    site, pm, metals, filtered, unfiltered = map(table, (1, 2, 4, 5, 6))
    assert site['Mesh size (µm)'].eq(200).all()
    keys = KEY + ['code']
    s = site[keys+['Station Name', 'Deployment time (minutes)']].merge(
        pm[keys+['Sampler number', 'Particulate matter concentration (µg dry wt./liter)']],
        on=keys, validate='1:1').merge(metals[keys+['Sampler number', 'Cu µg/g']],
        on=keys+['Sampler number'], validate='1:1')
    assert len(s) == len(pm) == len(metals) == len(site) == 41
    s = s.rename(columns={'Particulate matter concentration (µg dry wt./liter)': 'dry_ug_L',
                          'Cu µg/g': 'screen_Cu_ug_g'})
    s['screen_Cu_ug_L'] = s.dry_ug_L*s.screen_Cu_ug_g/1e6
    assert s.screen_Cu_ug_L.gt(0).all()
    days = s.groupby(KEY).agg(station=('Station Name', 'first'), screens=('code', 'size'),
                              mean_dry_ug_L=('dry_ug_L', 'mean'),
                              mean_screen_Cu_ug_g=('screen_Cu_ug_g', 'mean'),
                              mean_screen_Cu_ug_L=('screen_Cu_ug_L', 'mean'))
    for col, df in [('F', filtered), ('U', unfiltered)]:
        water = df.groupby(KEY)['Cu µg/L'].agg(['count','mean','std'])
        assert days.index.equals(water.index) and water['count'].eq(3).all()
        days = days.join(water.add_prefix(col+'_'))
    days['U_minus_F_ug_L'] = days.U_mean-days.F_mean
    master = pd.read_csv(HERE.parents[1]/'05_results/us_pairs.csv')
    days['same_station_in_master'] = days.index.get_level_values('site').isin(master.site)
    days['same_station_day_in_master'] = days.index.isin(master.set_index(KEY).index)
    assert len(days) == 14 and len(master) == 143
    s.to_csv(HERE/'screen_samples.csv', index=False, float_format='%.9g')
    days.to_csv(HERE/'station_days.csv', float_format='%.9g')
    print(days[['screens', 'mean_screen_Cu_ug_L', 'U_minus_F_ug_L',
                'same_station_in_master', 'same_station_day_in_master']].to_string())
    print('Screen Cu and water difference (ug/L)')
    print(days[['mean_screen_Cu_ug_L', 'U_minus_F_ug_L']].agg(['min', 'median', 'max']))


if __name__ == '__main__':
    main()
