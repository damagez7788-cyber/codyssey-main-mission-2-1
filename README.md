# 파일 기반 콘솔 가계부

강준권 · 코디세이 본과정 2-1 · 작성·실행 지원: 루미짱(Codex).
Python 3.10 이상, 표준 라이브러리만 사용합니다. 이 폴더에서 실행합니다.

## 시작과 명령 해석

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
