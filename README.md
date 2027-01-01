# 파일 기반 콘솔 가계부

강준권 · 코디세이 본과정 2-1.
Python 3.10 이상, 표준 라이브러리만 사용합니다. 이 폴더에서 실행합니다.

## CSV 가져오기와 내보내기

[가져온 파일 열기 · input.csv](evidence/input.csv)　|　[내보낸 파일 열기 · output.csv](evidence/output.csv)　|　[실행 기록 보기](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/evidence/cli-all-commands.md?plain=1#L62-L68)

가상 거래로 예시를 다시 실행했습니다. **가져온 파일에는 수입 20,000원 한 건**이 있습니다. 장부에는 커피값을 4,500원에서 5,000원으로 고쳐 둔 상태였습니다. 12월 거래를 내보내면 **수입과 커피값 두 건**이 함께 저장됩니다. 두 파일에서 첫 줄은 항목 이름입니다.

## 과제 목표와 확인 위치

커피 한 잔에 쓴 **4,500원**을 가계부에 적고 다시 찾아보는 과정으로 다섯 가지 목표를 설명합니다. 인용문은 코디세이의 과제 목표이고, 실행 기록에 나온 거래는 실습용입니다.

### 1. 파일 기반 저장과 CRUD · 검색 · 요약 · 입출력

> 파일 기반 저장(JSONL/CSV)으로 데이터를 영구 저장하고, CRUD/검색/요약/입출력을 구현할 수 있다.

**가계부를 닫아도 기록이 남는 이유**

프로그램이 실행되는 동안만 기억한 내용은 프로그램을 끄면 사라집니다. 그래서 거래를 등록할 때 컴퓨터에 파일로 남기고, 다음에 실행하면 그 파일을 다시 읽습니다. 이렇게 프로그램을 종료한 뒤에도 기록을 보관하는 것을 **영구 저장**이라고 합니다.

- **JSONL**은 거래 한 건을 한 줄에 적는 파일 형식입니다. 가계부는 거래를 `transactions.jsonl`에 저장합니다. 거래마다 고유 번호(`id`)를 붙여 같은 날 같은 가격의 커피를 두 번 사도 한 건만 골라 고칠 수 있습니다.
- **CSV**는 날짜, 분류, 금액 같은 항목을 쉼표로 구분하는 파일 형식입니다. 엑셀에서도 표로 열 수 있어 다른 프로그램과 기록을 주고받을 때 사용합니다. 파일에서 가계부로 가져오면 **입력**, 가계부에서 파일로 내보내면 **출력**입니다.

**실행 기록 따라가기**

등록(Create), 조회(Read), 수정(Update), 삭제(Delete)의 첫 글자를 모으면 **CRUD**입니다. 아래는 실제로 명령을 실행한 순서입니다.

| 하는 일 | 명령 | 실행 기록에서 확인할 내용 |
|---|---|---|
| 등록하고 조회하기 | `add` → `list` | 저장할 때 발급한 번호가 커피값 4,500원 옆에 다시 나옵니다. |
| 검색하기 | `search` | 12월 지출 중 분류가 coffee이고 메모에 ‘커피’가 들어가며 ‘학습’ 태그가 붙은 거래를 찾습니다. |
| 예산을 정하고 요약하기 | `budget set` → `summary` | 4,500원 ÷ 30,000원 × 100 = **15%**입니다. |
| 수정하기 | `update` | 앞에서 받은 거래 번호로 금액을 5,000원으로 고칩니다. |
| 가져오고 내보내기 | `import` → `export` | CSV에서 수입 1건을 가져와 기존 지출과 함께 12월 거래 2건을 새 파일로 내보냅니다. |
| 삭제하고 다시 조회하기 | `delete` → `list` | 커피 거래를 지운 뒤에는 가져온 수입 20,000원만 남습니다. |

**구현 내용 및 확인 위치**

- [등록·목록·검색·월별 요약 · `evidence/cli-all-commands.md` 34~56줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/evidence/cli-all-commands.md?plain=1#L34-L56)
- [수정·CSV 교환·삭제 · `evidence/cli-all-commands.md` 58~80줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/evidence/cli-all-commands.md?plain=1#L58-L80)
- [거래·분류·예산 파일 · `budget_app/repository.py` 33~41줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/repository.py#L33-L41)
- [저장과 재조회 자동 검사 · `evidence/tests.txt` 6~15줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/evidence/tests.txt#L6-L15)

### 2. 클래스와 모듈로 나눈 네 가지 역할

> 콘솔 프로그램을 클래스/모듈로 구조화하고, 각 계층(모델/저장소/서비스/CLI)의 책임을 설명할 수 있다.

**커피값을 입력하면 누가 어떤 일을 하는지**

콘솔은 키보드로 명령을 입력하고 글자로 결과를 보는 화면입니다. 이 화면에서 가계부와 대화하는 방식을 **CLI**라고 합니다. 프로그램 안에서는 관련된 정보와 동작을 한데 묶은 설계도를 **클래스**, 역할별로 나눈 파이썬 파일을 **모듈**이라고 합니다.

예를 들어 거래를 나타내는 설계도는 `Transaction`이고, 이 설계도로 만든 거래 한 건이 ‘12월 10일 커피값 4,500원’입니다. 거래를 추가할 때는 다음 네 역할이 협력합니다. 각 역할을 맡는 부분을 **계층**이라고 부릅니다.

1. **CLI · 접수** — `__main__.py`가 날짜, 수입 또는 지출, 분류, 금액 등을 묻습니다. 입력을 마치면 서비스에 등록을 요청합니다.
2. **서비스 · 업무 처리** — `service.py`의 `BudgetService`가 모델에 거래 생성을 요청합니다. 완성된 거래의 분류가 가계부에 등록돼 있는지 확인하고 저장소에 넘깁니다. 월별 합계도 서비스가 계산합니다.
3. **모델 · 거래 한 건의 규칙** — `models.py`의 `Transaction`은 서비스가 거래 생성을 요청할 때 날짜가 올바른지, 금액이 0보다 큰 정수인지 등을 확인합니다.
4. **저장소 · 파일 보관** — `repository.py`의 `Repository`가 거래를 파일에 기록하고, 조회할 때 다시 읽어 줍니다.

이렇게 나눠 두면 금액을 검사하는 규칙을 바꿀 때는 모델부터, 거래를 파일에 쓰는 방법을 바꿀 때는 저장소부터 살펴볼 수 있습니다.

**구현 내용 및 확인 위치**

- [명령 입력 · `budget_app/__main__.py` 48~61줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/__main__.py#L48-L61)
- [거래 생성·등록 · `budget_app/service.py` 25~30줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/service.py#L25-L30)
- [거래의 형식 · `budget_app/models.py` 20~36줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/models.py#L20-L36)
- [파일에 기록 · `budget_app/repository.py` 49~60줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/repository.py#L49-L60)
- [실행 기록 · 입력을 마치고 받은 거래 번호와 조회 결과 비교](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/evidence/cli-all-commands.md?plain=1#L34-L41)

### 3. yield 기반 제너레이터와 대용량 파일 스트리밍

> `yield` 기반 제너레이터로 대용량 파일도 스트리밍 처리하는 이유와 동작 방식을 설명할 수 있다.

**거래가 100만 건이어도 최근 20건만 보고 싶을 때**

두꺼운 장부를 한 줄씩 읽다가 필요한 만큼 읽었을 때 멈추는 방식을 생각하면 됩니다. 파일을 읽으면서 조금씩 처리하는 방식을 **스트리밍**이라고 합니다. 컴퓨터의 임시 작업 공간인 메모리에 거래 100만 건을 한꺼번에 담을 필요가 없어집니다.

파이썬에서 **제너레이터**는 결과를 하나 건네고 잠시 멈췄다가, 다음 요청이 오면 멈춘 자리에서 이어서 일하는 함수입니다. 코드에서 값을 건네고 멈추는 지점이 `yield`입니다.

1. `read_jsonl`이 파일에서 한 줄을 읽어 거래 정보로 바꾼 뒤 `yield row`로 건넵니다.
2. 검색 기능은 날짜나 분류 같은 조건을 확인하고, 맞는 거래만 `yield item`으로 건넵니다.
3. `list --limit 20`에서 `--limit 20`은 최대 20건을 뜻합니다. 최신순으로 저장된 거래에서 20건을 받으면 다음 거래를 요청하지 않습니다.

실행 기록에서는 이때 거래가 1건뿐이어서 커피값 한 줄만 나옵니다. **월별 합계**를 구할 때는 빠뜨린 금액이 없도록 끝까지 읽습니다. 이때도 한 건씩 금액을 더할 수 있습니다.

**구현 내용 및 확인 위치**

- [한 줄씩 읽기 · `budget_app/repository.py` 10~17줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/repository.py#L10-L17)
- [조건에 맞는 거래 전달 · `budget_app/service.py` 31~45줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/service.py#L31-L45)
- [목록 개수 제한 · `budget_app/__main__.py` 63~66줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/__main__.py#L63-L66)
- [실행 기록 · 조회 상한 20건과 실제 출력 1건 비교](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/evidence/cli-all-commands.md?plain=1#L39-L41)

### 4. 데코레이터로 공통 관심사 분리하기

> 데코레이터로 공통 관심사(로그/예외/시간 측정) 를 분리한 구조와 이유를 설명할 수 있다.

**여러 명령에서 같은 안내 방식을 쓰는 이유**

가계부에서 등록과 조회는 서로 다른 일을 하지만, 둘 다 문제가 생기면 사용자에게 원인과 해결 방법을 알려 줘야 합니다. 이렇게 여러 기능에 걸쳐 반복해서 필요한 일을 **공통 관심사**라고 합니다.

- **로그**는 어떤 명령을 실행했는지 기록하는 일입니다.
- **예외 처리**는 잘못된 값이나 파일 오류처럼 정상적으로 진행하기 어려운 상황에 대응하는 일입니다.
- **시간 측정**은 명령을 시작하고 마칠 때의 시각 차이로 걸린 시간을 구하는 일입니다.

**데코레이터**는 어떤 일을 하는 함수에 공통 동작을 덧붙이는 방법입니다. 이 가계부에서는 세 가지 중 **예외 처리**에 사용했습니다. 로그와 시간 측정은 같은 방식으로 확장할 수 있는 예입니다.

각 명령은 잘못된 조건을 발견하면 이유를 알립니다. 명령을 실행하는 `main` 함수 위에 붙인 `@friendly_errors`가 그 오류를 받아 원인과 힌트를 출력합니다. 안내 문구를 바꿀 때 이 한 곳을 고치면 됩니다.

**직접 확인하는 예시**

프로젝트 폴더에서 다음 명령을 실행하면 목록을 0건만 보여 달라고 요청하게 됩니다. 오류 안내를 확인하기 위해 일부러 잘못된 값을 넣은 예입니다.

```bash
python3 -m budget_app list --limit 0
```

```text
오류: limit은 1 이상이어야 합니다.
힌트: -help로 형식을 보고 저장 경로·권한·입력 파일을 확인해주세요.
```

여기서는 `0`을 `20`으로 바꾸면 됩니다. 프로그램이 끝날 때 돌려주는 숫자를 **종료 코드**라고 합니다. 정상 완료는 `0`, 위 오류는 `1`, 사용자가 입력을 취소한 경우는 `130`입니다.

**구현 내용 및 확인 위치**

- [메인 함수에 적용 · `budget_app/__main__.py` 48~49줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/__main__.py#L48-L49)
- [잘못된 개수 검사 · `budget_app/__main__.py` 63줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/__main__.py#L63)
- [예외별 안내와 종료 코드 · `budget_app/__main__.py` 11~18줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/__main__.py#L11-L18)
- [자동 검사 기록 · 입력 재시도와 오류 종료 검사 결과](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/evidence/tests.txt#L4)

### 5. 타입 힌트로 입출력 계약을 명확하게 표현하기

> 타입 힌트를 통해 입출력 계약을 명확히 했을 때 얻는 이점을 실제 코드 예로 설명할 수 있다.

**키보드로 입력한 ‘4500’을 계산에 쓰기까지**

함수는 값을 받아 정해진 일을 하고 결과를 돌려주는 코드입니다. 함수가 어떤 값을 받고 어떤 결과를 돌려줄지 정한 약속을 **입출력 계약**이라고 합니다. 이 약속에서 값의 종류를 코드에 표시한 것이 **타입 힌트**입니다.

가계부의 금액 검사 함수는 다음과 같이 시작합니다.

```python
def positive(value:str|int)->int:
```

- `value`는 검사할 금액입니다. `str`은 글자, `int`는 소수점이 없는 정수입니다.
- `str|int`의 세로줄은 ‘또는’이라는 뜻입니다. 입력으로 글자 `"4500"` 또는 정수 `4500`을 받을 수 있습니다.
- `-> int`는 검사를 통과하면 정수를 돌려준다는 뜻입니다.

예를 들어 `positive("4500")`은 숫자 `4500`을 돌려줍니다. 여기에 다른 지출 500원을 더하면 `positive("4500") + 500`의 결과는 **5000**입니다. 합계를 계산하는 사람은 함수 내부를 일일이 읽지 않아도 결과를 숫자로 바로 더할 수 있음을 알 수 있습니다.

**타입 힌트와 실제 검사는 역할이 다릅니다.** 숫자 0도 정수이지만 가계부 금액으로는 허용하지 않습니다. 함수 안에서 `int(value)`로 글자를 숫자로 바꾸고, `result <= 0`이면 ‘금액은 0보다 커야 합니다.’라는 오류를 냅니다. 이 검사가 있어야 잘못된 금액의 저장을 막을 수 있습니다.

**구현 내용 및 확인 위치**

- [금액의 타입과 실제 검사 · `budget_app/models.py` 13~17줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/models.py#L13-L17)
- [거래를 하나씩 반환하는 타입 · `budget_app/repository.py` 41~48줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/budget_app/repository.py#L41-L48)
- [자동 검사 기록 · 잘못된 입력값 검사 결과](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/main/evidence/tests.txt#L8)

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
