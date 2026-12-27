# Strata / oMLX 共用驗收規格 v0

只比較固定模型權重與相同合法參照內容、精確 tokenizer/template、同一 prompt、seed（若支援）、context、sampler、max tokens、量化、思考強度、快取狀態、並行數及實際服務版本。把配置容量與真實運行分開。

## R0–R6
1. R0 盤點與證據凍結：引擎版本、官方來源、權重 SHA、模型設定、原生實際 token/耗時；研究分支尚不部署。
2. R1 長文品質：全新 user-only context，原生缺省與明示作者採樣對照；再單獨比較 reasoning_effort（medium/low vs xhigh）、歷史 context。先辨識前篇複製、提前停、max_tokens、thinking耗盡、模板執行。至少三次不同 seed（僅在 API 確實支援 seed 才宣稱可重現）。不可用 penalty 隱藏重複後就宣稱根因已解決。作者 1/.95/64，base rep1，min_p0；repetition_context_size 預設20，可測256；window 與 penalty 各單變數。DFlash on/off 屬模型載入配置，不得將 request 無效欄位冒充已關閉；另行批准維護才做。不要用舊 Issue 替代實測。
3. R2 通用品質：長中文與英文、真值檢索 8K/32K/64K/128K/256K、程式題靜態驗證、工具調用 JSON schema、Vision 圖文真值；合規原創或授權測試。
4. R3 速度：冷暖、1/2/4槽 decode、TTFT、TPOT/P95、prefill、每槽公平性、aggregate wall throughput、cache hit、native accept counters；固定品質 gate 才比較。
5. R4 資源：整機 Free+Inactive/Wired/Anonymous/File-backed/Compressed/Swap used/Swapout、每程序 footprint、實際 Metal allocation vs resident、模型大小與 KV；不重複計帳。壓力脫離正常或持續換頁停測；只允許既定資源准入，不強迫回收。
6. R5 管理：共用只讀 Monitor（帶來源/時間戳/NA）、Director 租約、安全 H3 共存、Hermes 真實 service loop；先用已有 native API，避免重複模型或寫死引擎。
7. R6 發版：四路近滿256K、長時和安全反例、24h、獨立審查、回滾、可追溯 release。未驗證即 NOT_VERIFIED。

## 長文指標（各自獨立，不平均）
- 漢字數、非空白字元、篇章數（標題無法可靠解析列 N/A）、各篇長度。
- 跨篇章8-gram 重疊與跨作品對齊相似度，區分規律對仗/刻意疊句和無意重複。
- 完整重複行/分句/8-gram 超額率；字元類型數及固定窗 MATTR500 與字元 bigram 多樣性；不把字元等同語詞。
- CoT tokens/正文 tokens 分開（reasoning 強度不是 token budget）、完成原因、原生 usage、TTFT 與總 wall 时间。
- 人工文學審閱：題旨、篇章完整、對仗、詞彙、意象與結構變化，不能用字數單獨判成功。
- 每次輸出保存私有 SHA、匿名統計及測試版本，不上傳原始私有文本或完整請求。公開合成測試可重現；私有歷史測試只做匿名結果與 NV 說明。

## 保護
不修改現役程式、服務或權重，不降 context/精度，不複製全模型以追求 throughput，不以假 PASS 代替長穩。Windows/Linux/Apple backend 不跨硬體直接等同。
