import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from riskengine.data import read_panel


class InputAndCliTests(unittest.TestCase):
    def test_panel_and_malformed_inputs(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'returns.csv';p.write_text('date,RF,A,B\n2020-01-02,.0001,.01,-.02\n2020-01-03,.0001,.02,.01\n')
            dates,names,x,meta=read_panel(p);self.assertEqual(names,('A','B'));self.assertEqual(meta['ignored_columns'],['RF']);self.assertEqual(x[0,1],-.02)
            for text in ['date,A,A\n2020-01-01,0,0\n2020-01-02,0,0\n','date,A\n2020-01-02,0\n2020-01-01,0\n','date,A\n2020-01-01,nan\n2020-01-02,0\n','date,A\n2020-01-01,-1\n2020-01-02,0\n','date,A\n2020-01-01,0,1\n2020-01-02,0\n']:
                p.write_text(text)
                with self.assertRaises(ValueError):read_panel(p)

    def test_complete_offline_cli_demo(self):
        with tempfile.TemporaryDirectory() as folder:
            command=[sys.executable,'-m','riskengine','demo','--output',folder]
            result=subprocess.run(command,capture_output=True,text=True,timeout=30)
            self.assertEqual(result.returncode,0,result.stderr);root=Path(folder)
            report=json.loads((root/'evaluation.json').read_text());self.assertEqual(report['provenance']['source_kind'],'synthetic');self.assertEqual(set(report['evaluation']['models']),{'historical','sample_gaussian','ewma_gaussian'})
            self.assertGreater(report['evaluation']['observations'],1000);self.assertTrue((root/'RESULTS.md').exists())
            audit=json.loads((root/'forecast-audit.json').read_text());self.assertTrue(all(r['training_end']<r['outcome_index'] for r in audit))
            failed=subprocess.run([sys.executable,'-m','riskengine','study'],capture_output=True,text=True);self.assertEqual(failed.returncode,2);self.assertIn('requires --csv',failed.stderr)
