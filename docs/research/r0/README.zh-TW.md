# oMLX R0：上游、部署及研究基線

日期：2026-12-27。範圍為可重現、去敏的工程資料，未修改正式服務。

## 來源和版本
- 官方上游：https://github.com/jundot/omlx（Apache-2.0，保留 LICENSE、NOTICE 及第三方歸屬）。
- 現役官方發行 v0.8.9：`7053ba8ec993290e17856c317e184a20a4a016f7`；官方 macOS DMG，405,651,272 B，SHA256 `a8d48a76ebf0253cea0bbca61ebe8d3c39af0c19877b63ffca7676080a6264f9`，Apple 簽章／公證已驗。MLX 0.32.5、mlx-lm 0.32.3、mlx-vlm 0.8.1；官方 app 內 CLI serve，非自改引擎。
- 查詢時 upstream main `f0e19107e123f01d7c8ef6ec66b9249c2301fea0`，相對正式版 +10 commits。新 MLX、kernel 變更僅研究，未部署。
- 硬體：Mac M5 Max 128 GiB。正式本機後端及私網閘道分離；初期由單一監督器管理的候選已離線驗證，尚未正式啟用。
- 模型公開來源：tuhoiisa/Muse-Glimmer-1.5-30B-Unbound-MLX-4bit @d6fa451ad74cfc04c56ff8f01a9e0c43f3e6359d，affine INT4 group64；Avifenesh/Muse-Glimmer-1.5-30B-INT4-assistant-MLX @e465e84f6547b61474479044ff1663f606a4d18b，原有相容 draft；主/草稿合計21,413,015,059 bytes、23/23逐檔核對。只記來源與雜湊，不提交權重。
- 官方模板與 Meta、Unbound BF16 及 MLX 轉換各版本的17,034 bytes 完全一致，SHA256 `ea996e9c9830d740c1527fbd51a3dd88ef2633bbfce9a6e969b2d617af5f5be3`。官方采樣 1.0/.95/64；缺省思考 xhigh，low/medium/high/xhigh 有效。這只證明模板，不證明各執行路徑或權重等價。

## 已實測邊界
- 短結構化 48 項固定數字真值：同題、temperature0、top_p1，DFlash adaptive OFF→ON 暖機四路合計108.707→237.788 tokens/s（2.19x），4/4真值正確、真實最大4活動請求、native accept 1533/1639。這不是自由創作吞吐。
- 8,220 token 零快取相同輸入：A8 OFF→ON Prefill 1104.49→1637.20 tokens/s（+48.23%），3/3真值；推理長度不同，非逐位元等價。
- 原生四路配置每路262,144，滿四槽近256K、複雜長篇、Vision/工具全矩陣、實際24h、H3共存均 NOT_VERIFIED。
- 私網真設備身份、無額外 client API key、仍保留本機後端認證；原有已審安全閘不能因監控而取消。既有 Strata Monitor MIT palette/cards 被授權相容地重用，oMLX 原生 status 平均 Decode/Prefill、活動/排隊/記憶體可型別化唯讀顯示。這不是瞬時或四路總吞吐。不可轉發官方管理憑證、私有請求/回覆。
- 長文品質：真實多輪歷史對照出現 >95% 跨作品字串相似及明顯字數不足；原請求 wire 不完整，不能歸因某特定 sampler/引擎。乾淨獨立 API 實驗進行中。僅發布匿名統計與合成公開測試，禁止提交私人對話/系統提示/日誌正文。

## 分支策略
- upstream 官方 remote；fork main 追蹤並保留上游，不直接覆蓋自有工作。
- `research/r0-baseline-YYYYMMDD`：研究來源、可重現計畫與匿名證據，從正式 tag 起點建立。
- `feature/<scope>`：從已驗收基線獨立實作，一次單變數；完整回歸、獨立 source review 後才入整合分支。
- `release/<version>-local`：鎖定已驗收二進位、配置模板、測試及可回滾版本。正式切換須獨立授權。
- upstream 更新每次記錄 commit/merge-base/diff/授權/適用範圍/風險；無模型更換或未驗收複雜化。
- GitHub public fork 只提交公開安全資料；真實機器 IP/裝置 ID、private paths、credentials、logs/requests/responses/photos、模型權重均留私有設備，不提交。實機原始敏感回執在本機安全保留。

## 分工
Claude：上游源碼審查、研究設計、風險/獨立 reviewer（尚待實際回覆，不虛稱已審）。
小豆：隔離部署、實機量測、修復、回歸、審查證據核對、版本管理。現役服務不改。
