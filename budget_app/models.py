"""검증 가능한 거래 데이터 계약."""
from dataclasses import dataclass,asdict
from datetime import date as Date
import re
import uuid

def valid_date(value:str)->str:
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',value):raise ValueError('날짜는 YYYY-MM-DD 형식이어야 합니다.')
    Date.fromisoformat(value);return value
def valid_month(value:str)->str:
    if not re.fullmatch(r'\d{4}-\d{2}',value):raise ValueError('월은 YYYY-MM 형식이어야 합니다.')
    valid_date(value+'-01');return value
def positive(value:str|int)->int:
    if isinstance(value,bool) or not re.fullmatch(r'[0-9]+',str(value)):raise ValueError('금액은 양의 정수여야 합니다.')
    result=int(value)
    if result<=0:raise ValueError('금액은 0보다 커야 합니다.')
    return result
def parse_tags(value:str)->list[str]:return list(dict.fromkeys(tag.strip() for tag in value.split(',') if tag.strip()))

@dataclass(frozen=True)
class Transaction:
    """유효한 가계부 거래 한 건과 직렬화할 필드를 보관합니다."""
    id:str
    type:str
    date:str
    amount:int
    category:str
    memo:str
    tags:list[str]
    @classmethod
    def create(cls,*,type:str,date:str,amount:str|int,category:str,memo:str='',tags:str='',id:str|None=None)->'Transaction':
        if type not in ('income','expense'):raise ValueError('type은 income 또는 expense여야 합니다.')
        if not isinstance(category,str) or not isinstance(memo,str) or not isinstance(tags,str):raise ValueError('카테고리·메모·태그는 문자열이어야 합니다.')
        if not category.strip():raise ValueError('카테고리를 지정해주세요.')
        return cls(id or uuid.uuid4().hex,type,valid_date(date),positive(amount),category,memo,parse_tags(tags))
    def as_row(self)->dict:return asdict(self)
