# Strata 成熟功能移植界線

Strata 研究基線 `23a237c92485892a0c5f5823fb68919992055b2b`（MIT；來源及精確功能依原倉版本保留）。oMLX Apache-2.0，保留兩邊歸屬，不假定所有第三方元件皆可直接移植。

| 能力 | Strata 來源 | oMLX 0.8.9 來源 | R0 決策 |
|---|---|---|---|
| Monitor | terminal/serve/web/monitor.html, monitor.js, tokens.css, components.css; app/host/src/screens/Monitor.tsx | omlx/server.py /api/status; omlx/server_metrics.py; omlx/admin/routes.py /api/stats | 已 reuse MIT layout 和 typed status adapter，保留原生計數，會話平均不是瞬時或並行總吞吐。完整原生 admin credential 不向 clients 轉發。 |
| 記憶體帳本 | app/host/server/monitor.mjs; app/host/src/lib/native-monitor.ts; terminal-memory-ledger測試 | omlx/memory_monitor.py; process_memory_enforcer.py; engine_pool.py; cache/ | 先唯讀共用整機帳本，Free+Inactive、File-backed、Wired、compressed、swap used/out、實駐留與配置分欄。不要把 Metal mapped bytes當實體。 |
| Reclaim | Strata 自有檔案快取清點與安全回收候選 | oMLX 原生 TTL/LRU、memory enforcer、tiered KV/SSD | 不再造重複回收器，先對照 model residency、KV卸載和cache。回收效果須證明整機實體頁釋放，不只分類遷移。 |
| Director | 已有工作派工與 GPU/記憶體受管租約 | native scheduler/engine_pool/API status | 以原生可查容量之 adapter 接入，不加入新的派工帳本。不影響既有 Strata 與 H3。 |
| 四槽 | Strata 原生四路/共享權重歷史驗收 | oMLX scheduler.py, engine_core.py, engine/vlm.py | oMLX 已具 continuous batching：優先實測隔離狀態/重疊 decode/真實滿256K，不搬入不同引擎的算子或假設同量化。 |
| Hermes | 既有 OpenAI 相容 API 和安全私網接入 | omlx/api/openai_models.py, server.py 參數/模板/streaming | 使用原生 API；現有私網本機身分驗證已通，真實長文退化先研究；不把 HTTP200當完整工作閉環。 |
| 品質和速度 | 共用真值及長篇品質獨立指標 | native Metrics、種子（如有效）與可驗證使用量 | 同一 fixture/配置/版本/快取/資源，分別列兩引擎語義與品質，不把不同權重當引擎差異。 |

## 審查交付 Claude
以 v0.8.9 精確源碼/已發布 tag 為根，與 upstream main 比對，列出原始碼位置、必要性、授權、功能缺口、單變數實驗及停止線。第一優先：Muse 長篇重複、實際 request 參數、Jinja 相同但執行語義/思考與 cache/DFlash 差異；不得直接改正式服務。請獨立審查上述來源對照表，補正未確認的自有功能路徑。不得傳輸私有部署密鑰、網路端點、歷史對話、私人資料。只有已實測完成的成果可以升級 release，不以表面速度犧牲品質。Claude 尚未回覆，本文不是獨立 reviewer 通過證明。
