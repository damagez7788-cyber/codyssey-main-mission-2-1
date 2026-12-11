"""명령행 인터페이스. 오류를 사용자 안내와 종료 코드로 바꾸는 데코레이터를 적용."""
import argparse
from functools import wraps
from itertools import islice
from pathlib import Path
import sys
from .models import valid_date,valid_month,positive,parse_tags
from .repository import Repository
from .service import BudgetService

def friendly_errors(function):
    @wraps(function)
    def wrapped(*args,**kwargs):
        try:return function(*args,**kwargs)
        except (KeyboardInterrupt,EOFError):print('입력을 취소했습니다. 저장 전 입력은 반영하지 않았습니다.',file=sys.stderr);return 130
        except (ValueError,OSError,KeyError,TypeError) as error:
            print(f'오류: {error}\n힌트: -help로 형식을 보고 저장 경로·권한·입력 파일을 확인해주세요.',file=sys.stderr);return 1
    return wrapped

def options(parser):
    parser.add_argument('-help','--help','-h',action='help',help='도움말')
    parser.add_argument('-data-dir','--data-dir',default=argparse.SUPPRESS,help='저장 폴더 (기본 ./data)')
    return parser
def add_option(parser,name,**kwargs):parser.add_argument('-'+name,'--'+name,**kwargs)
def parser():
    p=options(argparse.ArgumentParser(description='강준권의 콘솔 가계부',add_help=False));sub=p.add_subparsers(dest='command',required=True)
    def make(name):return options(sub.add_parser(name,add_help=False))
    make('add');ls=make('list');add_option(ls,'limit',type=int,default=20)
    search=make('search')
    for key in ['from','to','category','type','q','tag']:add_option(search,key,dest='start' if key=='from' else 'end' if key=='to' else key)
    summary=make('summary');add_option(summary,'month',required=True);add_option(summary,'top',type=int,default=5)
    budget=make('budget');budget.add_argument('action',choices=['set']);add_option(budget,'month',required=True);add_option(budget,'amount',required=True)
    category=make('category');category.add_argument('action',choices=['add','list','remove']);category.add_argument('name',nargs='?')
    update=make('update');add_option(update,'id',required=True)
    for key in ['date','type','category','amount','memo','tags']:add_option(update,key)
    delete=make('delete');add_option(delete,'id',required=True)
    imp=make('import');add_option(imp,'from',dest='source',required=True)
    exp=make('export');add_option(exp,'out',required=True)
    for key in ['month','from','to']:add_option(exp,key,dest='start' if key=='from' else 'end' if key=='to' else key)
    return p
def ask(prompt,validator):
    while True:
        value=input(prompt).strip()
        try:validator(value);return value
        except ValueError as error:print(f'입력 오류: {error} 다시 입력해주세요.')
def print_transaction(item):print(f'{item.date} | {item.type:7} | {item.category} | {item.amount:,}원 | {item.memo} | 태그: {",".join(item.tags)} | id={item.id}')

@friendly_errors
def main(argv=None):
    args=parser().parse_args(argv);service=BudgetService(Repository(Path(getattr(args,'data_dir','./data'))));cmd=args.command
    if cmd=='add':
        date=ask('날짜 YYYY-MM-DD: ',valid_date)
        def validate_type(value):
            if value not in ('income','expense'):raise ValueError('income 또는 expense를 입력해주세요.')
        type=ask('타입 income/expense: ',validate_type)
        print('카테고리: '+', '.join(service.categories()))
        def validate_category(value):
            if value not in service.categories():raise ValueError('등록된 카테고리를 선택해주세요.')
        category=ask('카테고리: ',validate_category);amount=ask('금액(양수 정수): ',positive)
        memo=input('메모(선택): ');tags=input('태그(쉼표 구분, 선택): ')
        item=service.add(date=date,type=type,category=category,amount=amount,memo=memo,tags=tags);print('저장 성공 id='+item.id)
    elif cmd in ('list','search'):
        if cmd=='list' and args.limit<1:raise ValueError('limit은 1 이상이어야 합니다.')
        filters={k:getattr(args,k) for k in ['start','end','category','type','q','tag']} if cmd=='search' else {}
        stream=service.search(**filters);count=0
        for item in (islice(stream,args.limit) if cmd=='list' else stream):print_transaction(item);count+=1
        if not count:print('데이터 없음')
    elif cmd=='summary':print(service.summary(args.month,args.top))
    elif cmd=='budget':service.set_budget(args.month,args.amount);print('예산 저장 성공')
    elif cmd=='category':
        if args.action=='list':print('\n'.join(service.categories()) or '카테고리 없음')
        else:
            if args.name is None:raise ValueError('카테고리 이름을 지정해주세요.')
            if args.action=='add':service.add_category(args.name)
            else:service.remove_category(args.name)
            print('카테고리 '+args.action+' 성공')
    elif cmd=='update':
        changes={k:getattr(args,k) for k in ['date','type','category','amount','memo','tags'] if getattr(args,k) is not None}
        item=service.update(args.id,**changes);print('수정 성공 id='+item.id)
    elif cmd=='delete':service.delete(args.id);print('삭제 성공 id='+args.id)
    elif cmd=='import':print(f'{service.import_csv(Path(args.source))}건 가져오기 성공')
    elif cmd=='export':
        count=service.export_csv(Path(args.out),month=args.month,start=args.start,end=args.end);print(f'{count}건 내보내기 성공: {args.out}')
    return 0
if __name__=='__main__':sys.exit(main())
