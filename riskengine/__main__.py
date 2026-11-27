"""Low-cost local study commands."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np
from riskengine.data import read_panel,synthetic
from riskengine.study import report,markdown


def main():
    parser=argparse.ArgumentParser(description='Linear portfolio risk and causal forecast diagnostics')
    parser.add_argument('command',choices=['demo','study']);parser.add_argument('--csv',type=Path);parser.add_argument('--weights',help='Comma-separated signed fractional NAV exposures, in CSV asset order')
    parser.add_argument('--output',type=Path,default=Path('runtime/study'));parser.add_argument('--window',type=int,default=252);parser.add_argument('--confidence',type=float,default=.99)
    parser.add_argument('--start',default='2019-01-01');parser.add_argument('--end',default='2025-12-31');parser.add_argument('--source-label',default='user supplied; authenticity unverified');parser.add_argument('--source-url')
    args=parser.parse_args()
    try:
        if args.command=='demo':path=synthetic(args.output/'synthetic.csv')
        elif args.csv:path=args.csv
        else:raise ValueError('study requires --csv; no fabricated fallback is used')
        dates,names,x,provenance=read_panel(path)
        if args.command=='demo':provenance.update(source_kind='synthetic',source_label='fictional correlated returns with volatility regimes; seed 42')
        else:provenance.update(source_label=args.source_label,source_url=args.source_url,authenticity='User-provided source labels are assertions, not verified provenance')
        weights=np.array([float(v) for v in args.weights.split(',')]) if args.weights else np.full(len(names),1/len(names))
        result,records=report(dates,names,x,weights,provenance,args.window,args.confidence,args.start,args.end)
        args.output.mkdir(exist_ok=True,parents=True)
        (args.output/'evaluation.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');(args.output/'RESULTS.md').write_text(markdown(result))
        (args.output/'forecast-audit.json').write_text(json.dumps(records,indent=2,allow_nan=False)+'\n')
        print(markdown(result));print('artifacts:',args.output)
    except (OSError,ValueError,TypeError) as error:parser.exit(2,str(error)+'\n')
if __name__=='__main__':main()
