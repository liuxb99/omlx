# R1.2 原生推理源碼審查（唯讀; 2026-12-27）

基準：oMLX 官方 v0.8.9 / 7053ba8ec993290e17856c317e184a20a4a016f7，現役 Muse Glimmer 1.5 30B Unbound MLX 4bit。全域設定不改；測試每個 request 明確 medium。未做新推理或切換。以下為獨立源碼／本機 metadata／合法服務日誌查核，不是數值等價結論。

| 區域 | 來源位置及觀察 | 判斷 |
|---|---|---|
| 採樣 | model settings 與 generation_config SHA2d4f50d0…；temperature1.0/top_p.95/top_k64、do_sample=true；server.py 1996–2157 request/model/global 優先級；repetition_penalty 1、min_p0 | 與 [作者推薦](https://dev.meta.ai/docs/muse-glimmer/settings) 一致；每 token 實際 sampler 分布未量測 |
| template | 本機 template SHA ea996e9…，ll.3–8 strength low/medium/high/xhigh=8/32/256/512（soft system hint，不是硬預算），208–209避免重複 strength；api/utils.py30–32、template254–283 分開 EOM/EOT | 本機與官方 template 檔案一致；前次原生 tokenize 證實 effort 確有 token 差異。完整長文數值效果未證 |
| special tokens | tokenizer SHA c9dbee66…，bos200000, EOTEXT200001, EOM200007, EOT200008, pad200018；generation_config EOS [200001,200008]；scheduler.py4001–4105 合併EOS | 原生日誌確認載入200008；未發現明確EOS設定缺陷；實際生成長尾未出現 EOS 仍可能是模型或數值行為 |
| parser | adapter/muse_glimmer.py，spec1635–1678 EOM 收束思考、非最終停；EOT/EOTEXT 最終停止 | 初步源碼合理，不能以 DONE/stop 證明十章完整；length 為達上限 |
| KV/RoPE | vendor muse_glimmer/language.py220–282,309–312,401–460,501+；配置52層：39 sliding2048, RoPE theta500000；13 full 無RoPE；normal cache.offset、packed layout.positions=cache[0].offset[layout.request]+layout.depth | 符合官方架構；cache wrap/trim/packed row offset 和跨槽隔離長文數值仍 NOT_VERIFIED |
| DFlash | DFlash sampled path 使用 target/draft 機率與 residual categorical；patches/mlx_lm_mtp/drafter_target.py120–139 rejected trim/per-row drop；配套 assistant 5層、block16、selector rank256/top_k16、target層[1,13,25,37,49]，量化 affine4-bit group64 | 正式日誌確認 adaptive DFlash2。沒有源碼證明偷換 greedy；實際 Unbound target/draft 分布或 numerical rollback 是否一致仍 NOT_VERIFIED |
| A8 | 原生日誌 min_tokens128、Muse modules1452；本機 A8 路徑量化 | 已啟用，單次實際作用及輸出品質因果尚未驗證 |
| Prefix | R1.1 四臂 API cached_tokens=0、fresh user-only | 排除舊對話前綴作唯一原因；不能排除同一序列內 KV 更新 |

Installed source digest prefixes: server.py8d49a7e0, request.py4c4bb53e, scheduler.py6582d3d7, engine/vlm.py a933917e, model_settings.py720a867c, adapter/output_parser.py e611a94d, adapter/muse_glimmer.py7ba22675, utils/sampling.pycc98f1ab, DFlash __init__.py2c597bc0, MTP batch_generator.py2c84e107, drafter_target.pyb0799c0d, vendor muse language.py9ebd3168, A8 qwen35_oq_a8.pyec388f69. Prefix-only identifiers for forensic matching, not file signatures.

## 下一階段隔離計畫（本輪不執行）

以 R1.2 真正已完成的固定提示、原權重、fresh、medium、原採樣、相同 output budget，至少3獨立樣本；seed 若有原生支援記實際生效與非確定性。觀測全程同時請求數、cached tokens、finish reason、實際正文/思考 tokens、篇章真值、重複率、文體獨立評審、記憶體和耗時。

1. 固定其餘條件，單獨 DFlash on/off（需隔離受控配置窗口、不可自行更改現役）。若無差異不可宣稱該功能有問題。
2. 單獨 A8 on/off 比較。先做同一 prefix 的 token/logit reference，跨 2047/2048/2049、4K/8K 位置，核對 KV/位置編碼、截斷及 rejected cache rollback；不以不相關模組的吞吐代替品質。
3. 預設參數為作者推薦；待另行批准再做 per-request repetition penalty、top-p/top-k、temperature、thinking_budget 等獨立對照，先確認 API 真實生效。不得改成 greedy 冒充同分布，不忽略 EOS，不降低模型或 context。
4. 若仍失敗，才在同 checkpoint 可合法存取且不需新下載的可信引擎上進行真正相同權重對照；現階段 NOT_VERIFIED。

本輪不下載、不修改服務、不改 Strata、不提交密鑰、私人對話或 reasoning 內文。
