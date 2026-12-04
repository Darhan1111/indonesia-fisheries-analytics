import pandas as pd
from pathlib import Path

for p in sorted(Path('data/raw/bps').glob('*.xlsx')):
    x = pd.read_excel(p, header=None, dtype=str)
    teks = x.astype(str)
    print('=' * 80)
    print(p.name, '| ukuran:', x.shape)
    print(x.head(6).to_string(max_colwidth=25))
    print('...')
    print(x.tail(4).to_string(max_colwidth=25))
    print('Ada baris INDONESIA :', teks.apply(lambda c: c.str.upper().str.strip().eq('INDONESIA')).any().any())
    print('Jumlah sel \"-\"     :', int((teks == '-').sum().sum()))
    print('Jumlah sel \"…\"     :', int(teks.isin(['…', '...']).sum().sum()))
    print('Papua Selatan ada  :', teks.apply(lambda c: c.str.upper().str.contains('PAPUA SELATAN', na=False)).any().any())
