"""Strict local fractional-return input, without provider scraping or imputation."""
import csv
from datetime import date,timedelta
import hashlib
import io
import json
from pathlib import Path
import re
import numpy as np
from riskengine.core import matrix


def read_panel(path):
    path=Path(path)
    if path.stat().st_size>32_000_000:raise ValueError('CSV exceeds 32 MB input limit')
    raw=path.read_bytes();rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))
    if not rows or not 2<=len(rows[0])<=102 or rows[0][0]!='date':raise ValueError('Expected date and named asset columns')
    header=rows[0];names=tuple(n for n in header[1:] if n!='RF')
    if not names or len(set(header))!=len(header) or any(not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,31}',n) or n=='date' for n in names):raise ValueError('Invalid or duplicate column names')
    indices=[header.index(n) for n in names];dates=[];values=[]
    if not 3<=len(rows)<=10001:raise ValueError('Require 2 to 10000 observations')
    for row in rows[1:]:
        if len(row)!=len(header):raise ValueError('CSV row width mismatch')
        d=row[0]
        if date.fromisoformat(d).isoformat()!=d or (dates and d<=dates[-1]):raise ValueError('Dates must be unique and strictly increasing')
        numbers=np.array([float(v) for v in row[1:]])
        if not np.isfinite(numbers).all():raise ValueError('Nonfinite CSV input')
        selected=np.array([float(row[i]) for i in indices])
        if (selected<=-1).any() or (selected>10).any():raise ValueError('Asset returns must be fractional and greater than -1')
        values.append(selected);dates.append(d)
    return tuple(dates),names,matrix(values),dict(path_name=path.name,bytes_sha256=hashlib.sha256(raw).hexdigest(),source_kind='user_supplied_unverified',units='fractional daily arithmetic returns',ignored_columns=['RF'] if 'RF' in header else [])


def synthetic(path,seed=42):
    rng=np.random.default_rng(seed);n=1800;m=10;market=rng.normal(0,.009,n);vol=np.ones(n);vol[700:800]=3;vol[1300:1360]=2
    values=(market[:,None]+rng.normal(0,.007,(n,m)))*vol[:,None]
    values=np.maximum(values,-.8);current=date(2018,1,1);dates=[]
    while len(dates)<n:
        if current.weekday()<5:dates.append(current.isoformat())
        current+=timedelta(days=1)
    stream=io.StringIO();w=csv.writer(stream);w.writerow(['date',*[f'asset_{i}' for i in range(m)]])
    for d,row in zip(dates,values):w.writerow([d,*[format(v,'.17g') for v in row]])
    path=Path(path);path.parent.mkdir(exist_ok=True,parents=True);path.write_text(stream.getvalue());return path
