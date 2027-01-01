# 가계부 실행 기록 · 10가지 명령어

🟢 **입력한 명령어**　 🔵 **프로그램이 보여준 결과**　 ✅ **`[exit 0]`은 정상 종료**

가상 거래를 빈 폴더에서 순서대로 실행한 기록입니다. `$LAB`는 임시 폴더를 대신한 표시입니다. 다시 실행하려면 실제 폴더 경로와 본인의 거래 번호를 사용하세요.
<div>🟢 <strong>01 · 도움말 열기　<code>-help</code></strong><pre><code>python3 -m budget_app -help --data-dir $LAB/data</code></pre>
🔵 <strong>실행 결과</strong><pre>usage: python3 -m budget_app [-help] [-data-dir DATA_DIR]
                             {add,list,search,summary,budget,category,update,delete,import,export} ...

강준권의 콘솔 가계부

positional arguments:
  {add,list,search,summary,budget,category,update,delete,import,export}

options:
  -help, --help, -h     도움말
  -data-dir, --data-dir DATA_DIR
                        저장 폴더 (기본 ./data)
</pre>✅ <code>[exit 0]</code> 정상 종료</div>

<div>🟢 <strong>02 · 커피 항목 만들기　<code>category</code></strong><pre><code>python3 -m budget_app category add coffee --data-dir $LAB/data</code></pre>
🔵 <strong>실행 결과</strong><pre>카테고리 add 성공
</pre>✅ <code>[exit 0]</code> 정상 종료</div>

<div>🟢 <strong>03 · 항목 목록 확인하기　<code>category</code></strong><pre><code>python3 -m budget_app category list --data-dir $LAB/data</code></pre>
🔵 <strong>실행 결과</strong><pre>food
transport
rent
salary
etc
coffee
</pre>✅ <code>[exit 0]</code> 정상 종료</div>

<div>🟢 <strong>04 · 커피값 등록하기　<code>add</code></strong><pre><code>python3 -m budget_app add --data-dir $LAB/data</code></pre>
🔵 <strong>실행 결과</strong><pre>날짜 YYYY-MM-DD: 타입 income/expense: 카테고리: food, transport, rent, salary, etc, coffee
카테고리: 금액(양수 정수): 메모(선택): 태그(쉼표 구분, 선택): 저장 성공 id=3c75d9cf017b499fbda5e6eea3eacdd0
</pre>✅ <code>[exit 0]</code> 정상 종료</div>

<div>🟢 <strong>05 · 거래 최대 20건 보기　<code>list</code></strong><pre><code>python3 -m budget_app list --limit 20 --data-dir $LAB/data</code></pre>
🔵 <strong>실행 결과</strong><pre>2026-12-10 | expense | coffee | 4,500원 | 실습 커피 | 태그: 학습 | id=3c75d9cf017b499fbda5e6eea3eacdd0
</pre>✅ <code>[exit 0]</code> 정상 종료</div>

<div>🟢 <strong>06 · 12월 커피 지출 검색하기　<code>search</code></strong><pre><code>python3 -m budget_app search --from 2026-12-01 --to 2026-12-31 --category coffee --type expense --q 커피 --tag 학습 --data-dir $LAB/data</code></pre>
🔵 <strong>실행 결과</strong><pre>2026-12-10 | expense | coffee | 4,500원 | 실습 커피 | 태그: 학습 | id=3c75d9cf017b499fbda5e6eea3eacdd0
</pre>✅ <code>[exit 0]</code> 정상 종료</div>

<div>🟢 <strong>07 · 12월 예산 30,000원 정하기　<code>budget</code></strong><pre><code>python3 -m budget_app budget set --month 2026-12 --amount 30000 --data-dir $LAB/data</code></pre>
🔵 <strong>실행 결과</strong><pre>예산 저장 성공
</pre>✅ <code>[exit 0]</code> 정상 종료</div>

<div>🟢 <strong>08 · 12월 지출과 예산 사용률 보기　<code>summary</code></strong><pre><code>python3 -m budget_app summary --month 2026-12 --top 5 --data-dir $LAB/data</code></pre>
🔵 <strong>실행 결과</strong><pre>2026-12: 1건
총수입 0원 / 총지출 4,500원 / 잔액 -4,500원
coffee: 4,500원
예산 30,000원 / 사용률 15.0% / 예산 이내
</pre>✅ <code>[exit 0]</code> 정상 종료</div>

<div>🟢 <strong>09 · 커피값을 5,000원으로 고치기　<code>update</code></strong><pre><code>python3 -m budget_app update --id 3c75d9cf017b499fbda5e6eea3eacdd0 --amount 5000 --memo 실습 수정 --data-dir $LAB/data</code></pre>
🔵 <strong>실행 결과</strong><pre>수정 성공 id=3c75d9cf017b499fbda5e6eea3eacdd0
</pre>✅ <code>[exit 0]</code> 정상 종료</div>

<div>🟢 <strong>10 · CSV에서 수입 1건 가져오기　<code>import</code></strong><pre><code>python3 -m budget_app import --from $LAB/input.csv --data-dir $LAB/data</code></pre>
🔵 <strong>실행 결과</strong><pre>1건 가져오기 성공
</pre>✅ <code>[exit 0]</code> 정상 종료</div>

<div>🟢 <strong>11 · 12월 거래 2건을 CSV로 내보내기　<code>export</code></strong><pre><code>python3 -m budget_app export --out $LAB/output.csv --month 2026-12 --data-dir $LAB/data</code></pre>
🔵 <strong>실행 결과</strong><pre>2건 내보내기 성공: $LAB/output.csv
</pre>✅ <code>[exit 0]</code> 정상 종료</div>

<div>🟢 <strong>12 · 커피 거래 한 건 지우기　<code>delete</code></strong><pre><code>python3 -m budget_app delete --id 3c75d9cf017b499fbda5e6eea3eacdd0 --data-dir $LAB/data</code></pre>
🔵 <strong>실행 결과</strong><pre>삭제 성공 id=3c75d9cf017b499fbda5e6eea3eacdd0
</pre>✅ <code>[exit 0]</code> 정상 종료</div>

<div>🟢 <strong>13 · 사용하지 않는 커피 항목 지우기　<code>category</code></strong><pre><code>python3 -m budget_app category remove coffee --data-dir $LAB/data</code></pre>
🔵 <strong>실행 결과</strong><pre>카테고리 remove 성공
</pre>✅ <code>[exit 0]</code> 정상 종료</div>

<div>🟢 <strong>14 · 남은 수입 1건 확인하기　<code>list</code></strong><pre><code>python3 -m budget_app list --limit 20 --data-dir $LAB/data</code></pre>
🔵 <strong>실행 결과</strong><pre>2026-12-08 | income  | salary | 20,000원 | 실습 수입 | 태그: 검증 | id=e501e31144324b639154205f4376cae6
</pre>✅ <code>[exit 0]</code> 정상 종료</div>

[가져온 파일 보기](input.csv) · [내보낸 파일 보기](output.csv) · [가계부 설명으로 돌아가기](../README.md)
