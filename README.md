# 파일 기반 콘솔 가계부

강준권 · 코디세이 본과정 2-1.
Python 3.10 이상, 표준 라이브러리만 사용합니다. 이 폴더에서 실행합니다.

## 과제 목표와 확인 위치

아래는 과제에서 연습하는 내용을 구현과 실행 기록에 연결한 설명입니다. 각 항목 끝에서 평가자에게 보여줄 자료를 바로 열 수 있습니다.

### 1. 터미널 명령과 입력 검사

거래 등록·목록·검색·수정·삭제를 명령으로 실행합니다. 금액은 양의 정수인지 확인하고 잘못 입력한 항목은 다시 묻습니다.

**평가자에게 보여줄 곳**

명령 실행 기록에서 거래 등록과 검색 결과를 차례로 보여줍니다. [콘솔 진입점](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/__main__.py) · [명령 실행 기록](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/evidence/cli-all-commands.md?plain=1#L34-L45)

### 2. 파일로 저장하고 한 줄씩 읽기

거래 하나를 JSONL의 한 줄에 저장합니다. 목록과 검색은 필요한 거래를 순서대로 꺼내는 제너레이터를 쓰고, 거래를 수정할 때는 임시 파일에 먼저 쓴 뒤 원본을 교체합니다.

**평가자에게 보여줄 곳**

저장 코드와 재실행한 뒤 거래가 남아 있는 자동 검사 기록을 보여줍니다. [저장 코드](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/repository.py) · [자동 검사](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/evidence/tests.txt)

### 3. 월별 계산과 CSV 교환

월 지출을 합산해 예산 사용률과 초과 여부를 표시합니다. CSV로 여러 거래를 가져올 때는 항목을 모두 검사한 뒤 반영하고, 내보내기는 선택한 기간의 거래를 새 파일에 담습니다.

**평가자에게 보여줄 곳**

월별 요약과 CSV 결과가 찍힌 실행 기록을 보여줍니다. [계산·업무 규칙](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/service.py) · [월별 요약](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/evidence/cli-all-commands.md?plain=1#L47-L56) · [CSV 실행 기록](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/evidence/cli-all-commands.md?plain=1#L62-L68)

## 시작과 명령 해석

[모든 명령군의 연속 실행 및 결과](evidence/cli-all-commands.md)에서 help, add, list, search, summary, budget, category, update, import, export, delete를 하나의 터미널 기록으로 확인할 수 있습니다.

```sh
python3 -m budget_app -help
python3 -m budget_app add
python3 -m budget_app list -limit 20
python3 -m budget_app search -from 2026-12-01 -to 2026-12-31 -category food -type expense -q 식사 -tag 생활
python3 -m budget_app summary -month 2026-12 -top 5
python3 -m budget_app budget set --month 2026-12 --amount 300000
python3 -m budget_app category add coffee
python3 -m budget_app category list
python3 -m budget_app category remove coffee
python3 -m budget_app update --id 거래id --amount 5000 --memo 수정내용
python3 -m budget_app delete --id 거래id
python3 -m budget_app import --from 가져올.csv
python3 -m budget_app export --out 새파일.csv --month 2026-12
python3 -m unittest discover -s tests -v
```

`python3`는 실행기, `-m budget_app`은 이 패키지 실행입니다. `add`는 날짜·타입·분류·금액·메모·태그를 차례로 묻습니다. 잘못 입력한 필드는 다시 묻고 모든 입력 검증 후 한 번에 저장합니다. `list`는 거래일 최신순에서 `-limit` 개까지 한 행씩 읽습니다. `search`는 시작·종료 날짜, 분류, 수입/지출, 메모 키워드, 태그를 조합합니다. `summary`는 월 합계와 지출 분류 TOP N을, `budget set`은 월 예산을 저장합니다. `update`는 **옵션 방식으로 고정**하며 입력한 필드만 바꿉니다. `delete`는 id 하나를 삭제합니다. `import`는 CSV 등록, `export`는 선택 범위를 새 CSV로 만듭니다. 명령 예시의 거래id는 실제 저장 성공 메시지에서 복사합니다.

원문의 단일 하이픈과 예시의 이중 하이픈을 모두 지원합니다. 모든 명령에 `-help/--help`가 있습니다. Windows에서는 Python 실행기 이름에 따라 python을 사용합니다. 마지막 검사 명령의 `discover -s tests`는 테스트 폴더 자동 탐색, `-v`는 상세 출력입니다. `OK`는 검사 통과입니다.

`저장 성공 id=...`는 파일 반영 완료입니다. 수입·지출은 income/expense, 금액은 양의 정수입니다. 없는 id나 잘못된 파일·입력은 원인과 힌트를 보여주고 종료 코드 1, 입력 취소는 130, 정상은 0입니다. 파서의 명령 문법 오류는 argparse 종료 코드 2입니다. Python traceback을 사용자에게 보여주지 않습니다.

## 저장과 구조

| 파일 | 내용 |
|---|---|
| ./data/transactions.jsonl | id,type,date,amount,category,memo,tags 거래 객체, 한 줄 하나 |
| ./data/categories.jsonl | name 카테고리 객체, 한 줄 하나 |
| ./data/budgets.jsonl | month,amount 예산 객체, 한 줄 하나 |

`-data-dir/--data-dir 경로`로 저장 위치를 바꿉니다. 명령 앞·뒤에 지정할 수 있습니다. 파일이 없으면 생성합니다. 카테고리 파일이 비어 있으면 food,transport,rent,salary,etc를 기본 생성합니다. 사용 중인 카테고리는 삭제를 막습니다.

models.py는 데이터 검증·dataclass, repository.py는 JSONL I/O, service.py는 업무 규칙, __main__.py는 입력과 화면을 맡습니다. 거래 목록·검색은 yield 제너레이터이고 전체 파일을 읽어 리스트로 만들지 않습니다. 거래 파일은 (date,id) 내림차순 저장하여 과거 날짜 추가·날짜 수정 뒤에도 스트리밍 최신순을 보존합니다. 같은 날짜의 id 순서는 임의 UUID이므로 입력 시간 순서를 뜻하지 않습니다.

수정·삭제·추가 시 원본을 한 행씩 읽어 같은 폴더 임시 파일에 쓴 뒤 flush/fsync/os.replace로 교체합니다. POSIX에서는 부모 디렉터리도 fsync합니다. Windows에는 같은 방식의 디렉터리 fsync를 적용하지 않으므로 갑작스러운 전원 상실까지 완전한 내구성을 보장하지 않습니다. 중간 오류가 나면 원본은 남습니다. 한 번의 CSV import는 모든 입력 행 검증 후 반영해 일부 행만 등록되는 것을 막습니다. import 데이터만 메모리에 모아 정렬하므로 import 크기만큼 메모리가 필요합니다. 반복 import는 새 id를 발급하므로 같은 거래가 중복 등록될 수 있습니다. 단일 프로세스 사용을 전제로 하며 동시 실행 파일 잠금은 구현하지 않았습니다. 파일을 직접 편집해 거래 정렬을 깨뜨리지 마세요.

공통 friendly_errors 데코레이터가 실제 main에 적용되어 오류·취소를 안내와 종료 코드로 변환합니다. 함수와 핵심 데이터 구조에 타입 힌트를 적용했습니다.

## CSV 스키마

UTF-8, 헤더 필수입니다. 내보내기는 BOM 없는 UTF-8, 가져오기는 UTF-8 BOM도 허용합니다.

| 열 | 필수 | 규칙 |
|---|---|---|
| date | Y | YYYY-MM-DD 실제 날짜 |
| type | Y | income 또는 expense |
| category | Y | 먼저 등록된 분류 |
| amount | Y | 양의 정수 |
| memo | N | 문자열 |
| tags | N | 쉼표로 구분. 쉼표를 포함한 CSV 필드는 인용부호로 감쌈 |

```csv
date,type,category,amount,memo,tags
2026-12-11,expense,food,8000,점심,"생활,식사"
```

export에는 `-month` 또는 `-from`과 `-to` 두 값이 필요합니다. 같은 이름의 파일이 이미 있으면 덮어쓰지 않고 새 이름을 요구합니다. 예산은 양수이고 사용률=지출/예산×100, 초과할 때 경고합니다. 자료가 없는 달도 분명히 표시합니다.

## 검증·학습

실제 자동 검사와 CLI 결과는 evidence에 저장합니다. 검사는 잘못된 값·재입력·저장 후 재실행·최신순·기간 검색·예산·CSV 부분 반영 방지·수정 중 오류 시 원본 보존을 다룹니다.

질문: yield가 목록을 한 번에 읽는 방식과 어떻게 다른가? 수정할 때 임시 파일을 쓰는 이유는? 데코레이터가 CLI와 오류 안내를 어떻게 나누는가? 예산 사용률의 분모와 분자는?

실제 개인 가계부 데이터는 사용하지 않았습니다. 코디세이 공식 평가 요청은 별도 단계입니다. 반복 거래·정기 백업 보너스는 필수 범위에 포함하지 않았습니다.

## 저장 형식 선택과 데이터 증가 시 대응

| 비교 | JSONL | CSV |
| --- | --- | --- |
| 호환성과 타입 | 객체·정수·태그 배열을 그대로 표현. 줄마다 독립 레코드 | 스프레드시트 교환이 쉬움. 숫자와 태그 배열은 스키마에 따라 해석 필요 |
| 스트리밍 | read_jsonl이 한 줄씩 파싱. 앞의 모든 거래를 메모리에 올릴 필요가 없음 | csv 모듈도 행 단위로 순회 가능. 따옴표 때문에 여러 줄에 걸친 필드가 가능 |
| 수정과 원자성 | 줄 길이가 달라져 제자리 수정이 어렵고 전체 재작성 후 교체 | 행 길이 변화도 같은 제약. 임시 파일과 원자적 교체를 적용할 수 있음 |

JSONL은 태그와 금액의 타입을 보존하는 주 저장 형식으로, CSV는 외부 교환용으로 선택했습니다. 원자성은 형식 자체의 성질이 아니라 같은 폴더에 임시 파일을 쓴 뒤 os.replace하는 저장 방식에서 나옵니다. 교체 전 실패 시 기존 파일을 보존합니다. 변환·갱신 전 data 폴더를 별도 백업하고, 새 경로에서 건수와 태그를 확인한 뒤 교체합니다. 쓰기 실패 시 대상 폴더의 쓰기 권한과 여유 공간을 확인하며, 실패한 임시 파일이 남았다면 본 파일이 열리는지 확인한 뒤 정리합니다.

거래 100,000건을 가정하면 순차 검색과 요약의 읽기는 O(n), 수정·삭제의 전체 파일 재작성도 O(n)입니다. read_jsonl은 보통 한 행씩만 유지하지만 정렬이 필요한 결과·CSV 일괄 검증 과정은 대상 행을 보관할 수 있습니다. 개선 순서는 월별 파일·청크 처리 → 디스크를 이용한 외부 정렬 → SQLite로 옮기고 날짜·분류·ID에 인덱스를 두는 것입니다. 실제 병목은 데이터 분포를 고정한 뒤 조회·수정별 시간과 최대 메모리를 재서 결정합니다.

- 명령별 성공 출력은 [실제 콘솔 기록](evidence/cli.txt)을 참고합니다. 종료 0은 정상(조회 결과가 비어도 포함), 1은 처리 실패, 2는 명령 문법 오류, 130은 사용자 중단입니다. 예산 미설정 또는 값이 0인 경우 예산으로 나누지 않습니다.
- CSV 확인용 예시는 export로 만든 budget-export.csv를 사용하며 BOM 없는 UTF-8로 내보냅니다. 파일 수정을 마친 뒤 UTF-8로 저장했는지 확인합니다. 가져오기 오류의 예는 “CSV 2행: 금액은 양의 정수여야 합니다”이며, 행 번호에서 값의 형식을 확인합니다.
- Transaction.create/as_row는 레코드 검증·출력, Repository.stream/replace는 저장, BudgetService.search/summary는 조회·집계, add_category/remove_category는 분류 정책을 담당합니다. 사용 중인 분류는 삭제를 거부합니다. 변경 이력이 필요하면 명령 실행 내역을 별도 보관합니다.
- 권한 오류 시 데이터 폴더 소유·쓰기 권한을 먼저 확인하고, 절대 경로나 쓰기 가능한 연습용 폴더를 지정해 다시 실행합니다. friendly_errors 동작은 test_interactive_retry_and_error_exit에서 확인합니다. 타입 점검 도구를 별도 설치한 환경에서는 python -m mypy budget_app을 실행할 수 있습니다.
