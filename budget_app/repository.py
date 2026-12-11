"""JSONL 제너레이터와 임시 파일 원자적 교체. 거래는 날짜·id 내림차순 저장."""
from collections.abc import Iterable,Iterator
from pathlib import Path
import heapq
import json
import os
import tempfile
from .models import Transaction

def read_jsonl(path:Path)->Iterator[dict]:
    with path.open(encoding='utf-8') as stream:
        for number,line in enumerate(stream,1):
            if not line.strip():continue
            try:row=json.loads(line)
            except json.JSONDecodeError as error:raise ValueError(f'{path.name} {number}행 JSON 손상. 백업을 확인해주세요.') from error
            if not isinstance(row,dict):raise ValueError(f'{path.name} {number}행은 JSON 객체여야 합니다.')
            yield row

def atomic_write(path:Path,rows:Iterable[dict])->None:
    fd,temp=tempfile.mkstemp(prefix=path.name+'.',suffix='.tmp',dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8',newline='\n') as stream:
            for row in rows:stream.write(json.dumps(row,ensure_ascii=False)+'\n')
            stream.flush();os.fsync(stream.fileno())
        os.replace(temp,path)
        if os.name=='posix':
            directory=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
            try:os.fsync(directory)
            finally:os.close(directory)
    finally:
        if os.path.exists(temp):os.unlink(temp)

class Repository:
    """거래·분류·예산 JSONL 파일의 읽기와 안전한 저장을 담당합니다."""
    def __init__(self,folder:Path):
        folder.mkdir(parents=True,exist_ok=True);self.folder=folder
        self.transactions=folder/'transactions.jsonl';self.categories=folder/'categories.jsonl';self.budgets=folder/'budgets.jsonl'
        for path in [self.transactions,self.categories,self.budgets]:
            if not path.exists():path.touch(exist_ok=False)
        if self.categories.stat().st_size==0:atomic_write(self.categories,({'name':x} for x in ['food','transport','rent','salary','etc']))
    def stream(self)->Iterator[Transaction]:
        for row in read_jsonl(self.transactions):
            try:
                if not isinstance(row['id'],str) or not row['id']:raise ValueError('id 누락')
                tags=row.get('tags',[])
                if not isinstance(tags,list) or any(not isinstance(t,str) for t in tags):raise ValueError('tags 형식 오류')
                yield Transaction.create(id=row['id'],type=row['type'],date=row['date'],amount=row['amount'],category=row['category'],memo=row.get('memo',''),tags=','.join(tags))
            except (TypeError,KeyError,ValueError) as error:raise ValueError('거래 파일 형식 오류. 백업·필드 형식을 확인해주세요.') from error
    def insert_many(self,items:Iterable[Transaction])->None:
        # 가져올 새 거래만 정렬하고 기존 파일은 한 행씩 병합한다.
        incoming=sorted(items,key=lambda t:(t.date,t.id),reverse=True)
        ids={t.id for t in incoming}
        if len(ids)!=len(incoming):raise ValueError('중복 거래 id입니다.')
        def existing():
            for item in self.stream():
                if item.id in ids:raise ValueError('이미 저장된 거래 id입니다.')
                yield item
        merged=heapq.merge(existing(),incoming,key=lambda t:(t.date,t.id),reverse=True)
        atomic_write(self.transactions,(item.as_row() for item in merged))
    def replace(self,items:Iterable[Transaction])->None:atomic_write(self.transactions,(t.as_row() for t in items))
