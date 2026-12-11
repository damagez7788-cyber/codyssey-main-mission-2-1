"""거래·분류·예산·CSV 업무 규칙."""
from collections import defaultdict
from collections.abc import Iterator
from pathlib import Path
import csv
import os
import tempfile
from .models import Transaction,valid_date,valid_month,positive
from .repository import Repository,read_jsonl,atomic_write

class BudgetService:
    def __init__(self,repo:Repository):self.repo=repo
    def categories(self)->list[str]:return [r['name'] for r in read_jsonl(self.repo.categories)]
    def add_category(self,name:str)->None:
        if not name.strip():raise ValueError('카테고리 이름을 입력해주세요.')
        names=self.categories()
        if name in names:raise ValueError('이미 등록된 카테고리입니다.')
        atomic_write(self.repo.categories,({'name':x} for x in names+[name]))
    def remove_category(self,name:str)->None:
        names=self.categories()
        if name not in names:raise ValueError('없는 카테고리입니다.')
        if any(t.category==name for t in self.repo.stream()):raise ValueError('사용 중인 카테고리는 삭제할 수 없습니다.')
        atomic_write(self.repo.categories,({'name':x} for x in names if x!=name))
    def transaction(self,**values)->Transaction:
        item=Transaction.create(**values)
        if item.category not in self.categories():raise ValueError('없는 카테고리입니다. category add로 먼저 등록해주세요.')
        return item
    def add(self,**values)->Transaction:
        item=self.transaction(**values);self.repo.insert_many([item]);return item
    def search(self,*,start:str|None=None,end:str|None=None,category:str|None=None,type:str|None=None,q:str|None=None,tag:str|None=None,month:str|None=None)->Iterator[Transaction]:
        if start:valid_date(start)
        if end:valid_date(end)
        if start and end and start>end:raise ValueError('시작 날짜가 종료 날짜보다 늦습니다.')
        if month:valid_month(month)
        if type and type not in ('income','expense'):raise ValueError('type은 income 또는 expense여야 합니다.')
        for item in self.repo.stream():
            if start and item.date<start:continue
            if end and item.date>end:continue
            if month and not item.date.startswith(month+'-'):continue
            if category and item.category!=category:continue
            if type and item.type!=type:continue
            if q and q.casefold() not in item.memo.casefold():continue
            if tag and tag not in item.tags:continue
            yield item
    def delete(self,id:str)->None:
        found=False
        def keep():
            nonlocal found
            for item in self.repo.stream():
                if item.id==id:found=True
                else:yield item
            if not found:raise ValueError('없는 거래 id입니다.')
        self.repo.replace(keep())
    def update(self,id:str,**changes)->Transaction:
        original=next((t for t in self.repo.stream() if t.id==id),None)
        if original is None:raise ValueError('없는 거래 id입니다.')
        if not changes:raise ValueError('수정할 옵션을 하나 이상 지정해주세요.')
        values=original.as_row();values['tags']=','.join(original.tags);values.update(changes)
        changed=self.transaction(**values)
        # 날짜가 바뀌어도 정렬을 보존하기 위해 수정 대상 제외 스트림에 새 행을 병합한다.
        import heapq
        others=(t for t in self.repo.stream() if t.id!=id)
        merged=heapq.merge(others,[changed],key=lambda t:(t.date,t.id),reverse=True)
        self.repo.replace(merged);return changed
    def set_budget(self,month:str,amount:str|int)->None:
        valid_month(month);number=positive(amount)
        rows=[r for r in read_jsonl(self.repo.budgets) if r['month']!=month];rows.append({'month':month,'amount':number})
        atomic_write(self.repo.budgets,rows)
    def summary(self,month:str,top:int=5)->str:
        valid_month(month)
        if top<1:raise ValueError('top은 1 이상이어야 합니다.')
        income=expense=count=0;groups=defaultdict(int)
        for item in self.search(month=month):
            count+=1
            if item.type=='income':income+=item.amount
            else:expense+=item.amount;groups[item.category]+=item.amount
        lines=[f'{month}: '+('데이터 없음' if not count else f'{count}건'),f'총수입 {income:,}원 / 총지출 {expense:,}원 / 잔액 {income-expense:,}원']
        for category,total in sorted(groups.items(),key=lambda x:(-x[1],x[0]))[:top]:lines.append(f'{category}: {total:,}원')
        budget=next((r['amount'] for r in read_jsonl(self.repo.budgets) if r['month']==month),None)
        if budget is not None:budget=positive(budget)
        if budget is not None:lines.append(f'예산 {budget:,}원 / 사용률 {expense/budget*100:.1f}%'+(' / 경고: 예산 초과' if expense>budget else ' / 예산 이내'))
        return '\n'.join(lines)
    def import_csv(self,path:Path)->int:
        incoming=[]
        with path.open(encoding='utf-8-sig',newline='') as stream:
            reader=csv.DictReader(stream)
            if not reader.fieldnames or not {'date','type','category','amount'}.issubset(reader.fieldnames):raise ValueError('CSV 헤더에 date,type,category,amount가 필요합니다.')
            for number,row in enumerate(reader,2):
                try:
                    if None in row or any(row.get(k) is None for k in reader.fieldnames):raise ValueError('열 개수가 맞지 않습니다.')
                    incoming.append(self.transaction(date=row['date'],type=row['type'],category=row['category'],amount=row['amount'],memo=row.get('memo',''),tags=row.get('tags','')))
                except (TypeError,ValueError) as error:raise ValueError(f'CSV {number}행: {error}') from error
        self.repo.insert_many(incoming);return len(incoming)
    def export_csv(self,path:Path,**filters)->int:
        if not filters.get('month') and not (filters.get('start') and filters.get('end')):raise ValueError('export는 month 또는 from·to 범위가 필요합니다.')
        if path.exists():raise ValueError('내보낼 파일이 이미 있습니다. 새 파일 이름을 사용해주세요.')
        fd,temp=tempfile.mkstemp(prefix=path.name+'.',suffix='.tmp',dir=path.parent);count=0
        try:
            with os.fdopen(fd,'w',encoding='utf-8',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=['date','type','category','amount','memo','tags']);writer.writeheader()
                for item in self.search(**filters):
                    row=item.as_row();row.pop('id');row['tags']=','.join(item.tags);writer.writerow(row);count+=1
                stream.flush();os.fsync(stream.fileno())
            # 같은 파일시스템에서 이름을 새로 연결하므로 기존 파일을 덮어쓰지 않는다.
            os.link(temp,path)
        finally:
            if os.path.exists(temp):os.unlink(temp)
        return count
