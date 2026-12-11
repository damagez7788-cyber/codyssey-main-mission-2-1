# 실제 CLI 전체 명령 검증

한 개의 빈 임시 데이터 폴더에서 아래 명령을 순서대로 실행했습니다. 모든 입력은 가상 거래입니다. $ 명령 이후 줄은 실제 출력이며 [exit 0]은 성공입니다. 임시 파일 경로는 표시용 $LAB로 바꿨습니다.

```text
$ python3 -m budget_app -help --data-dir $LAB/data
usage: python3 -m budget_app [-help] [-data-dir DATA_DIR]
                             {add,list,search,summary,budget,category,update,delete,import,export} ...

강준권의 콘솔 가계부

positional arguments:
  {add,list,search,summary,budget,category,update,delete,import,export}

options:
  -help, --help, -h     도움말
  -data-dir, --data-dir DATA_DIR
                        저장 폴더 (기본 ./data)
[exit 0]

$ python3 -m budget_app category add coffee --data-dir $LAB/data
카테고리 add 성공
[exit 0]

$ python3 -m budget_app category list --data-dir $LAB/data
food
transport
rent
salary
etc
coffee
[exit 0]

$ python3 -m budget_app add --data-dir $LAB/data
날짜 YYYY-MM-DD: 타입 income/expense: 카테고리: food, transport, rent, salary, etc, coffee
카테고리: 금액(양수 정수): 메모(선택): 태그(쉼표 구분, 선택): 저장 성공 id=3c75d9cf017b499fbda5e6eea3eacdd0
[exit 0]

$ python3 -m budget_app list --limit 20 --data-dir $LAB/data
2026-12-10 | expense | coffee | 4,500원 | 실습 커피 | 태그: 학습 | id=3c75d9cf017b499fbda5e6eea3eacdd0
[exit 0]

$ python3 -m budget_app search --from 2026-12-01 --to 2026-12-31 --category coffee --type expense --q 커피 --tag 학습 --data-dir $LAB/data
2026-12-10 | expense | coffee | 4,500원 | 실습 커피 | 태그: 학습 | id=3c75d9cf017b499fbda5e6eea3eacdd0
[exit 0]

$ python3 -m budget_app budget set --month 2026-12 --amount 30000 --data-dir $LAB/data
예산 저장 성공
[exit 0]

$ python3 -m budget_app summary --month 2026-12 --top 5 --data-dir $LAB/data
2026-12: 1건
총수입 0원 / 총지출 4,500원 / 잔액 -4,500원
coffee: 4,500원
예산 30,000원 / 사용률 15.0% / 예산 이내
[exit 0]

$ python3 -m budget_app update --id 3c75d9cf017b499fbda5e6eea3eacdd0 --amount 5000 --memo 실습 수정 --data-dir $LAB/data
수정 성공 id=3c75d9cf017b499fbda5e6eea3eacdd0
[exit 0]

$ python3 -m budget_app import --from $LAB/input.csv --data-dir $LAB/data
1건 가져오기 성공
[exit 0]

$ python3 -m budget_app export --out $LAB/output.csv --month 2026-12 --data-dir $LAB/data
2건 내보내기 성공: $LAB/output.csv
[exit 0]

$ python3 -m budget_app delete --id 3c75d9cf017b499fbda5e6eea3eacdd0 --data-dir $LAB/data
삭제 성공 id=3c75d9cf017b499fbda5e6eea3eacdd0
[exit 0]

$ python3 -m budget_app category remove coffee --data-dir $LAB/data
카테고리 remove 성공
[exit 0]

$ python3 -m budget_app list --limit 20 --data-dir $LAB/data
2026-12-08 | income  | salary | 20,000원 | 실습 수입 | 태그: 검증 | id=e501e31144324b639154205f4376cae6
[exit 0]

```
