import inspect
import io
import tempfile
import unittest
from contextlib import redirect_stdout,redirect_stderr
from pathlib import Path
from unittest.mock import patch
from budget_app.models import Transaction
from budget_app.repository import Repository,atomic_write
from budget_app.service import BudgetService
from budget_app.__main__ import main,parser

class LedgerTests(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.folder=Path(self.tmp.name);self.s=BudgetService(Repository(self.folder/'data'))
    def tearDown(self):self.tmp.cleanup()
    def add(self,**kwargs):return self.s.add(**{'date':'2026-12-11','type':'expense','category':'food','amount':100,'memo':'식사','tags':'생활,학습',**kwargs})
    def test_stream_sort_and_persist(self):
        self.add(date='2026-11-01');self.add();self.add(date='2025-01-01')
        other=BudgetService(Repository(self.folder/'data'));self.assertEqual([t.date for t in other.search()],['2026-12-11','2026-11-01','2025-01-01'])
        self.assertTrue(inspect.isgenerator(other.search()));self.assertTrue(inspect.isgenerator(other.repo.stream()))
        self.assertEqual(len(list((self.folder/'data').glob('*.jsonl'))),3)
    def test_validations(self):
        for values in [{'date':'2026-02-30'},{'date':'20261211'},{'type':'oops'},{'amount':0},{'amount':-1},{'amount':'1.5'},{'category':'missing'}]:
            with self.assertRaises(ValueError):self.add(**values)
        self.assertEqual(list(self.s.search()),[])
    def test_update_delete_and_atomic_failure(self):
        a=self.add();self.add(date='2026-12-10');self.s.update(a.id,date='2024-01-01',amount=200)
        self.assertEqual([t.amount for t in self.s.search()],[100,200]);before=self.s.repo.transactions.read_bytes()
        with self.assertRaises(ValueError):self.s.delete('missing')
        self.assertEqual(self.s.repo.transactions.read_bytes(),before)
        def broken():yield {'x':1};raise ValueError('simulated interrupted write')
        with self.assertRaises(ValueError):atomic_write(self.s.repo.transactions,broken())
        self.assertEqual(self.s.repo.transactions.read_bytes(),before);self.s.delete(a.id);self.assertEqual(len(list(self.s.search())),1)
    def test_search_budget_and_used_category(self):
        self.add();self.add(type='income',category='salary',amount=1000)
        self.s.set_budget('2026-12',50);result=self.s.summary('2026-12')
        self.assertIn('잔액 900원',result);self.assertIn('200.0%',result);self.assertIn('초과',result)
        self.assertEqual(len(list(self.s.search(start='2026-12-01',end='2026-12-31',category='food',type='expense',q='식',tag='학습'))),1)
        self.assertIn('데이터 없음',self.s.summary('2025-01'))
        with self.assertRaises(ValueError):self.s.remove_category('food')
        self.s.add_category('new');self.s.remove_category('new')
    def test_import_export_and_no_partial_import(self):
        self.add();out=self.folder/'export.csv';self.assertEqual(self.s.export_csv(out,month='2026-12'),1)
        self.assertEqual(self.s.import_csv(out),1);self.assertEqual(len(list(self.s.search())),2)
        with self.assertRaises(ValueError):self.s.export_csv(out,month='2026-12')
        bad=self.folder/'bad.csv';bad.write_text('date,type,category,amount\n2026-12-01,expense,food,10\n2026-12-01,expense,food,-1\n',encoding='utf-8')
        before=self.s.repo.transactions.read_bytes()
        with self.assertRaises(ValueError):self.s.import_csv(bad)
        self.assertEqual(self.s.repo.transactions.read_bytes(),before)
        with self.assertRaises(ValueError):self.s.export_csv(self.folder/'all.csv')
    def test_interactive_retry_and_error_exit(self):
        output=io.StringIO()
        with patch('builtins.input',side_effect=['bad','2026-12-11','oops','expense','missing','food','0','100','메모','태그']),redirect_stdout(output):
            self.assertEqual(main(['-data-dir',str(self.folder/'cli'),'add']),0)
        self.assertIn('입력 오류',output.getvalue());self.assertIn('저장 성공 id=',output.getvalue())
        error=io.StringIO()
        with redirect_stderr(error):self.assertEqual(main(['delete','--data-dir',str(self.folder/'cli'),'--id','missing']),1)
        self.assertIn('힌트',error.getvalue());self.assertNotIn('Traceback',error.getvalue())
    def test_corrupt_schema_reports_without_traceback(self):
        self.s.repo.transactions.write_text('{"id":"x","type":"expense","date":"2026-12-11","amount":1,"category":"food","memo":[],"tags":[]}'+chr(10),encoding='utf-8')
        error=io.StringIO()
        with redirect_stderr(error):self.assertEqual(main(['list','--data-dir',str(self.folder/'data')]),1)
        self.assertNotIn('Traceback',error.getvalue())
    def test_help_all_commands(self):
        for command in ['add','list','search','summary','budget','category','update','delete','import','export']:
            with redirect_stdout(io.StringIO()),self.assertRaises(SystemExit) as caught:parser().parse_args([command,'-help'])
            self.assertEqual(caught.exception.code,0)
if __name__=='__main__':unittest.main()
