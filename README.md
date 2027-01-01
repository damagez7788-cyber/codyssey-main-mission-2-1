# 파일 기반 콘솔 가계부

**강준권 · 코디세이 본과정 2-1**　|　Python 3.10 이상 · 표준 라이브러리 사용

경리 직원이 커피값을 4,500원으로 적었는데 영수증을 다시 보니 **5,000원**입니다. 어떻게 그 거래만 고치고 월말 장부가 맞는지 확인할까요? 가상 거래를 따라가며 다섯 가지 과제 목표를 설명합니다.

[명령어 복사와 실행 결과](evidence/cli-all-commands.md) · [가져온 파일 열기 · input.csv](evidence/input.csv) · [내보낸 파일 열기 · output.csv](evidence/output.csv) · [자동 검사 기록](evidence/tests.txt)

**처음 실행하기**　VS Code에서 `budget_app` 폴더가 보이는 프로젝트 폴더를 열고 PowerShell 터미널에 붙여 넣으세요.

```powershell
python -m budget_app list --limit 20
```

`python -m budget_app`은 가계부를 실행하고 `list --limit 20`은 최근 거래를 최대 20건 보여줍니다. 빈 장부에 **데이터 없음**이 나오면 정상입니다. 도움말은 `python -m budget_app --help`로 봅니다. Linux에서는 설치 환경에 따라 `python3`를 사용합니다.

> 기본 저장 위치는 현재 폴더의 `data`입니다. 등록·수정·삭제·가져오기는 실제 장부를 바꿉니다. 예시를 따라 하기 전에 필요한 장부를 백업하세요.

## 과제 목표와 확인 위치

### 1. 파일 기반 저장과 CRUD · 검색 · 요약 · 입출력

> 파일 기반 저장(JSONL/CSV)으로 데이터를 영구 저장하고, CRUD/검색/요약/입출력을 구현할 수 있다.

**커피 영수증 한 장을 장부에 적어요**

경리 직원이 커피 영수증을 보고 4,500원을 적습니다. 내일 다시 장부를 펼쳐도 기록이 남아 있어야 하죠. 프로그램은 이 기록을 컴퓨터의 파일에 저장합니다.

**장부와 교환 파일**　**JSONL(제이슨 엘)**은 한 줄에 한 건을 적는 장부입니다. 거래는 `transactions.jsonl`, 분류는 `categories.jsonl`, 예산은 `budgets.jsonl`에 저장합니다. **CSV(씨에스브이)**는 날짜, 금액 같은 칸을 쉼표로 나눠 다른 프로그램과 주고받는 표입니다.

**CRUD**는 등록(Create), 조회(Read), 수정(Update), 삭제(Delete)의 첫 글자입니다. 같은 날 같은 가격의 커피를 두 번 사도 거래마다 붙는 고유 번호인 **ID**로 한 건을 구별합니다.

| 하는 일 | 명령 | 실행 기록에서 확인할 내용 |
|---|---|---|
| 분류 준비 | `category add` → `category list` | 커피 분류 `coffee`를 만들고 목록에서 확인합니다. |
| 등록하고 조회하기 | `add` → `list` | 저장할 때 발급한 번호가 커피값 4,500원 옆에 다시 나옵니다. |
| 검색하기 | `search` | 12월 지출 중 분류가 coffee이고 메모에 ‘커피’가 들어가며 ‘학습’ 태그가 붙은 거래를 찾습니다. |
| 예산을 정하고 요약하기 | `budget set` → `summary` | 4,500원 ÷ 30,000원 × 100 = **15%**입니다. |
| 수정하기 | `update` | 목록의 `id=` 뒤 문자만 복사해 해당 거래를 5,000원으로 고칩니다. |
| 가져오고 내보내기 | `import` → `export` | 수입 20,000원 한 건을 가져옵니다. 내보낸 표에는 수입과 커피값 두 건이 있어 잔액은 15,000원입니다. |
| 삭제하고 확인하기 | `delete` → `category remove` → `list` | 커피 거래를 ID로 지운 뒤 사용하지 않는 분류를 삭제합니다. 수입 20,000원만 남습니다. |

**코드 열기**　[저장 파일 3개](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/repository.py#L35-L40) · [등록·검색](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/service.py#L29-L45) · [삭제·수정](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/service.py#L46-L65) · [월별 요약](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/service.py#L70-L83) · [CSV 입출력](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/service.py#L84-L108)

### 2. 클래스와 모듈로 나눈 네 가지 역할

> 콘솔 프로그램을 클래스/모듈로 구조화하고, 각 계층(모델/저장소/서비스/CLI)의 책임을 설명할 수 있다.

**영수증을 누가 받고, 누가 보관할까요?**

회사에서 한 사람이 영수증 접수부터 계산과 보관까지 다 하면 일을 고치기 어렵습니다. 가계부도 맡은 일에 따라 코드를 나누었습니다.

**콘솔**은 글자를 입력하고 답을 보는 화면입니다. 여기서 명령어로 프로그램을 사용하는 방식을 **CLI(씨엘아이)**라고 합니다. `add`를 입력하면 접수 창구가 열리듯 날짜와 금액을 묻습니다.

**클래스**는 어떤 정보를 담고 무엇을 할지 정한 설계도입니다. 거래를 나타내는 `Transaction`이 빈 전표 양식이라면, 커피값 4,500원을 채운 전표 한 장은 그 양식으로 만든 **객체**입니다.

**모듈**은 관련 코드를 모은 파이썬 파일입니다. 프로그램 안에서 나눈 업무별 역할을 **계층**이라고 합니다.

| 업무 | 담당하는 일 | 코드 열기 |
|---|---|---|
| CLI · 접수 창구 | 날짜와 금액을 묻고 등록을 요청한 뒤 ID를 보여줍니다. | [__main__.py](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/__main__.py#L48-L61) |
| 모델 · 전표 양식 | `Transaction`이 날짜 형식과 금액 규칙을 확인합니다. | [models.py](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/models.py#L20-L36) |
| 서비스 · 경리 직원 | `BudgetService`가 거래를 만들고 분류가 등록됐는지 확인한 뒤 저장을 맡깁니다. 월별 합계도 계산합니다. | [service.py](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/service.py#L25-L30) |
| 저장소 · 서류함 | `Repository`가 거래를 파일에 쓰고 필요할 때 다시 읽습니다. | [repository.py](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/repository.py#L49-L60) |

계산 방법이 달라지면 서비스부터, 저장 방법이 달라지면 저장소부터 살펴봅니다. 이렇게 나누면 어느 파일을 고쳐야 할지 찾기 쉽습니다.

### 3. yield 기반 제너레이터와 대용량 파일 스트리밍

> `yield` 기반 제너레이터로 대용량 파일도 스트리밍 처리하는 이유와 동작 방식을 설명할 수 있다.

**전표 10만 장을 작은 책상에서 찾는 법**

서류 창고는 파일을 보관하는 저장장치이고, 직원의 책상은 작업할 때 쓰는 메모리입니다. 책상이 작아도 필요한 전표를 한 장씩 꺼내 읽으면 됩니다.

**한 장씩 건네는 직원이 제너레이터입니다.** 직원이 전표 한 장을 건네고 읽던 자리에 책갈피를 꽂습니다. 다음 전표를 요청하면 처음으로 돌아가지 않고 그 자리에서 이어 갑니다. 코드에서 이 동작을 하는 말이 `yield`(일드)입니다.

`yield`가 있는 함수를 호출하면 필요할 때마다 다음 값을 받아 볼 수 있는 **제너레이터**가 만들어집니다. 이렇게 파일을 조금씩 읽으면서 곧바로 처리하는 방식을 **스트리밍**이라고 합니다.

1. `read_jsonl`이 파일에서 한 줄을 읽어 거래 정보로 바꾼 뒤 `yield row`로 건넵니다.
2. 검색 기능은 날짜나 분류 같은 조건을 확인하고, 맞는 거래만 `yield item`으로 건넵니다.
3. `list --limit 20`에서 `--limit 20`은 최대 20건을 뜻합니다. 최신순으로 저장된 거래에서 20건을 받으면 다음 거래를 요청하지 않습니다.

**목록과 검색의 차이**　커피 거래 전체를 찾거나 월별 합계를 구할 때는 끝까지 읽을 수 있지만, 전표 10만 장을 한꺼번에 책상에 올릴 필요는 없습니다.

**코드 열기**　[한 줄씩 읽기](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/repository.py#L10-L17) · [거래로 변환](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/repository.py#L41-L48) · [조건에 맞는 거래](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/service.py#L37-L45) · [목록 제한](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/__main__.py#L62-L67)

### 4. 데코레이터로 공통 관심사 분리하기

> 데코레이터로 공통 관심사(로그/예외/시간 측정) 를 분리한 구조와 이유를 설명할 수 있다.

**문제가 생기면 한 창구에서 안내해요**

경리 직원이 수입 내역을 가져오려는데 파일이 없습니다. 이때 직원에게 필요한 정보는 무엇이 잘못됐고, 어디를 확인하면 되는지입니다.

경리 직원이 원래 하던 일은 그대로 두고, 문제가 생기면 안내 직원이 설명을 맡도록 합니다. 파이썬에서는 이런 식으로 함수에 기능을 덧붙이는 도구를 **데코레이터**라고 합니다. 함수는 정해진 일을 하는 코드 묶음입니다.

**공통 관심사**는 여러 업무에 반복되는 일입니다. **로그**는 업무일지 쓰기, **예외 처리**는 문제가 생겼을 때 대응하기, **시간 측정**은 일이 얼마나 걸렸는지 재기입니다. 이 가계부의 데코레이터가 실제 맡은 일은 **오류 안내와 입력 취소 처리**입니다.

```python
@friendly_errors
def main(argv=None):
```

`@`는 아래의 명령 실행 함수 `main`에 기능을 붙이는 표시입니다. `friendly_errors`가 파일 오류 등의 원인과 해결 힌트를 안내하므로 안내 문구를 한 곳에서 고칠 수 있습니다.

**오류 확인하기**　일부러 조회 건수를 0으로 지정합니다. 장부에 거래를 추가하거나 지우지 않습니다.

```powershell
python -m budget_app list --limit 0
```

```text
오류: limit은 1 이상이어야 합니다.
힌트: -help로 형식을 보고 저장 경로·권한·입력 파일을 확인해주세요.
```

조회 개수를 20으로 바꾸면 됩니다. PowerShell에서 실행 직후 `$LASTEXITCODE`를 입력하면 프로그램의 종료 상태를 확인할 수 있습니다. 정상은 **0**, 위와 같은 처리 오류는 **1**, 명령 문법 오류는 **2**, Ctrl+C로 입력을 취소하면 **130**입니다.

**코드 열기**　[① 적용 위치](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/__main__.py#L48-L49) · [② 오류 처리 규칙](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/__main__.py#L11-L18) · [③ 파일 가져오기](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/service.py#L84-L94)

### 5. 타입 힌트로 입출력 계약을 명확하게 표현하기

> 타입 힌트를 통해 입출력 계약을 명확히 했을 때 얻는 이점을 실제 코드 예로 설명할 수 있다.

**금액 칸에 적은 글자가 숫자가 되기까지**

신청서에 “금액은 숫자로 적으세요”라고 쓰면 작성자는 무엇을 넣을지 압니다. 경리 직원은 그 안내와 별개로 실제 금액이 올바른지 검사합니다.

함수가 받는 값은 **입력**, 일을 마치고 돌려주는 값은 **출력**입니다. 어떤 값을 받아 무엇을 돌려줄지 정한 약속을 **입출력 계약**이라고 합니다. 코드에 이 값들의 종류를 써 두는 것이 **타입 힌트**입니다. 다른 사람이 함수를 쓸 때 무엇을 넣을지 알 수 있고, 편집기의 타입 검사도 실수를 찾기 쉬워집니다.

```python
def positive(value:str|int)->int:
```

- `value`는 검사할 금액입니다. `str`은 글자, `int`는 소수점이 없는 정수입니다.
- `str|int`의 세로줄은 ‘또는’이라는 뜻입니다. 입력으로 글자 `"4500"` 또는 정수 `4500`을 받을 수 있습니다.
- `-> int`는 검사를 통과하면 정수를 돌려준다는 뜻입니다.

**글자 `"4500"` → 금액 검사와 변환 → 계산 가능한 정수 `4500`**

터미널에서 받은 값은 처음에는 글자입니다. `positive("4500") + 500`은 **5000**이 됩니다. 반환값이 정수임을 미리 알면 함수 안을 다 읽지 않아도 덧셈에 쓸 수 있습니다.

**0도 정수인데 왜 거절될까요?** 이 장부에서는 금액이 0보다 커야 합니다. `positive` 함수가 숫자로 바꿀 수 있는지 살핀 뒤 `int(value)`로 변환하고, `result<=0`이면 오류를 냅니다. 이 검사를 실제로 하는 것은 함수 안의 코드입니다.

타입 힌트는 신청서에 적힌 작성 안내이고, 입력값 검사는 경리 직원의 확인 절차입니다. 둘을 같이 쓰면 코드를 이해하기 쉽고 잘못된 금액도 걸러낼 수 있습니다.

**코드 열기**　[금액 검사 13~17줄](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/models.py#L13-L17) · [입력받는 위치](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/__main__.py#L57-L61) · [거래를 만드는 위치](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/models.py#L30-L36)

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

가져올 때 모든 행을 검사한 후 저장합니다. 예를 들어 2행의 금액이 잘못되면 행 번호와 원인을 알려 주고 이번 파일 전체를 반영하지 않습니다. 해당 행을 고쳐 다시 시도하세요. 성공한 파일을 다시 가져오면 새 ID가 생겨 중복될 수 있습니다.

내보낼 때는 `--month` 또는 `--from`과 `--to` 쌍을 지정합니다. 같은 이름의 파일은 덮어쓰지 않습니다.

## 장부를 안전하게 관리하는 방법

- **기본 설정**　`-data-dir/--data-dir 경로`로 저장 위치를 바꿉니다. 명령 앞·뒤에 지정할 수 있습니다. 파일이 없으면 생성합니다. 카테고리 파일이 비어 있으면 food,transport,rent,salary,etc를 기본 생성합니다. 사용 중인 카테고리는 삭제를 막습니다. 월 예산은 양수로 설정하며 지출이 예산을 초과하면 요약에 경고가 표시됩니다.
- **정렬**　거래는 날짜와 ID의 내림차순으로 저장합니다. 같은 날의 ID는 임의로 만든 번호이므로 입력 시각 순서와 다를 수 있습니다.
- **수정·삭제**　[새 장부를 쓰는 과정](https://github.com/damagez7788-cyber/codyssey-main-mission-2-1/blob/5390bde41044794ff901c344d8bae86ce80e2070/budget_app/repository.py#L19-L31)에서 같은 폴더의 임시 파일에 먼저 쓰고 `flush`와 `fsync`로 기록한 뒤 `os.replace`로 교체합니다. 교체 전 실패하면 원본이 남습니다. POSIX에서는 상위 폴더도 동기화합니다. Windows에서는 갑작스러운 정전까지 완전한 보존을 보장하지 않습니다.
- **주의 사항**　동시 쓰기를 막는 잠금이 없어 한 번에 한 프로그램에서만 사용합니다. 쓰기가 실패하면 폴더 권한과 남은 용량을 확인합니다. 장부를 옮기기 전에는 `data` 폴더를 복사해 두고 옮긴 뒤 건수와 태그를 대조하세요.
- **거래가 10만 건으로 늘면**　검색과 요약은 전체를 읽고, 수정·삭제는 파일을 다시 쓰므로 거래 수에 비례해 시간이 늘어납니다(O(n)). CSV 가져오기는 새 거래를 모아 정렬하므로 파일 크기에 따라 메모리가 더 필요합니다. 작업별 시간과 최대 메모리를 측정한 뒤 월별 파일 분리, 외부 정렬 또는 SQLite의 날짜·분류·ID 색인을 검토합니다.

## 검증 기록

```powershell
python -m unittest discover -s tests -v
```

`unittest discover`는 자동 검사를 찾아 실행합니다. `-s tests`는 검사할 폴더, `-v`는 각 검사 결과를 자세히 표시하는 옵션입니다. 마지막에 `OK`가 나오면 통과입니다.

[검사 결과 8건](evidence/tests.txt) · [콘솔 실행 원본](evidence/cli.txt)

가상 거래로 재실행 후 저장 유지, 입력 재시도, 검색과 예산, CSV 일부 등록 방지, 수정 실패 시 원본 보존 등을 확인했습니다.
