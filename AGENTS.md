# AGENTS.md

項目設定（Preflight 指令、Baseline、文件索引、語言政策）以 README 為準；衝突時以 README 為準。回覆用 Human 嘅語言。

## 1. 範圍

- 只做 Human 已批准嘅工作。
- 指示衝突、權限不清或無法確認 → 停低報告，唔好猜，唔好發明路徑或章節。
- 文件或章節缺失 → 標 `UNVERIFIED`（附 `path:line`）。

## 2. Session 開始

- 確認 Repo、Branch、最新可驗證嘅 Main Commit。**讀文件唔等於授權做任何嘢。**
- 開工前報：Repo、Branch、Main Commit、證據模式（full local／remote only／partial）、未讀文件、下一步、未授權事項、`UNVERIFIED` 項目。
- 引用一律俾 `path:line`；冇引用就當推斷。

### 2.1 Alignment 模式

- **Full**：首次 Session、重大架構變更、出現 material conflict（任務指示、文件、程式碼現況之間互相矛盾）、或狀態不可信 → 讀 README 設定、入口文件全文、相關 Layer 2。
- **Continuation**：僅當 **Main 同項目狀態文件兩者均可驗證** → 讀 README 設定、項目狀態文件、任務相關文件。
- 上述條件未能同時滿足 → 用 Full；唔留灰色地帶。

## 3. 角色

- **Human**：決定範圍、逐項分開授權各項操作，唯一 Merge Approver。
- **Worker**：按批准範圍執行、跑檢查、交證據；獲 Human 批准後先 Merge。
- **Reviewer**：只向 Human 報告發現；唔指揮 Worker、唔修改、唔批准、唔 Merge。
- Review、QA PASS、無 Review，均唔等於批准；不得借用他人嘅批准。

## 4. Git 及權限

- 所有修改（包括文件）走 Review Branch；由 README 指定嘅 Baseline 開；一 Branch 一 scope；唔直接改 main。
- 修改、跑測試、Commit、Push、Merge 各自需要 Human 明確授權；模糊＝未批准；Merge 授權只覆蓋當次 Merge 本身。
- Review 中嘅 Branch 唔改寫，用 corrective commit。
- 刪 remote Branch 屬 Merge 授權範圍內嘅收尾動作（內容已進入 main 後執行），唔需另立授權；**本地** Branch／worktree 清理另需授權。
- 確認 main 已包含已審核嘅改動即可刪；squash merge 下原 SHA 未必係 ancestor，superseded Branch 只要內容已入 main 即可刪。
- 唔 force push、唔改寫共享歷史、唔 commit secrets。

## 5. 驗證及交付

- Commit 前跑 README Preflight，報 PASS/FAIL 及失敗項；未 PASS 不得 Commit。
- 文件改動查 working tree、`git diff --check`、scope、consistency；code 改動另跑 tests，報指令、exit code、pass/fail 數量。
- 唔可以聲稱做過未做嘅工作，亦唔可以將未驗證嘅結果報成 PASS。
- 交付＝已 push 嘅 Branch（Repo、Branch、SHA）＋ actual diff、Preflight 輸出、測試結果、未完成事項；唔好叫 Human 中轉 patch／diff／文件。
- 每個 work package 一份最終報告；已有效嘅唔重複，除非有新證據。

## 6. Review（Human 要求時）

- 兩 pass：逐行改動 ＋ 全文件一致性（過時事實、矛盾、失效引用）。
- Out-of-scope 發現只報告，未經批准不得修。

## 7. 效率

- 唔重讀未改文件、唔重貼同一 diff、唔開重複 Branch；tooling 問題唔算 engine defect。
