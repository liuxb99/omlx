# R1｜長文退化：第一輪實機證據（2026-12-27）

## 事實與界線
- 同一公開來源 Muse Unbound MLX INT4（G64 affine），oMLX 0.8.9，單槽、正式引擎／模型／設定不改。
- 模板已核：本機與 Meta/Nokeep/Tuhoiisa 三個遠端 immutable revision 的17,034 bytes完全一致，SHA256 `ea996e9c9830d740c1527fbd51a3dd88ef2633bbfce9a6e969b2d617af5f5be3`。Meta 4bc2b4050e6e7ea0d989131dbe55d7eb5b1a72aa，Nokeep fb6492c511776e7ca4caf2e876ce69ab2f73a1a1，MLX d6fa451ad74cfc04c56ff8f01a9e0c43f3e6359d。純 CPU Jinja fixture：缺省與 xhigh prompt 逐位元相同；low/medium/high/xhigh strength=8/32/256/512，off/none 拒絕。來源相同不等於所有執行語義一致。
- 官方推薦 temperature=1、top_p=.95、top_k=64；現役 model settings 相同。oMLX server.py get_sampling_params 是 caller > model > global（force_sampling 除外）；rep 預設1/min_p0。成功歷史 HTTP 完整 payload 未留，不把 session 配置冒稱 wire evidence。
- DFlash 設定屬載入時 per-model，不是單次請求開關；verify_mode=off 也不等於禁用 DFlash。先不做配置或服務切換。
- 匿名歷史多輪樣本：明確10篇，4,955漢字，重複行24%，重複8gram42.26%，第10篇與前篇獨特8gram重疊80%；與同歷史前一篇相似度95.78%。歷史很長（61,182對話字元+19,694系統字元），session思考medium，實際 wire 未留。跨作品高度近似是觀察，不是因果結論。

## 乾淨單輪基線
同類長篇當代中文創作（要求10篇、萬字）；僅單一 user message，無歷史對話，streaming，未覆蓋 sampler 或 reasoning。注意無歷史不等於零 cache：原生 usage reported 173 prompt tokens、cached149。

| 指標 | 值 |
|---|---:|
| 結束 | DONE、finish_reason length |
| wall | 421.999 s |
| completion tokens | 32,768 |
| reasoning tokens | 31,373（95.74%） |
| visible Han chars | 1,112 |
| 非空白字元 | 1,277 |
| 原生 generation | 77.68 tok/s |
| 原生 prefill | 171.36 tok/s（有 prefix cache） |
| available GiB minimum | 66.389 |
| compressed GiB peak | 5.807 |
| Swapout delta | 0 |
| monitor samples | 210 |

實測第391秒仍無正文，至421秒有可見正文，第一個非空正文的精確時間無法由此次 raw SSE 重建；native time_to_first_visible_token 0.21s 與可見正文不符，不能作估算。結束原因為長度上限；此單輪缺省實驗 FAIL（不是單純多輪歷史故障）。歷史樣本與本實測發生不同退化型態：跨作品複製 vs reasoning 耗用預算。尚不可證明同一根因。單次隨機取樣不能當普遍性能結論。

下一組：同一清潔 prompt、同一模型與現役 sampler，僅 request-level reasoning_effort=medium，其他不改；之後再評估 low、明示作者採樣、同上下文反例及 DFlash/A8（須獨立維護授權）。謹慎控制時間、資源、並行；真實生成安全證據優先。

任何原始歷史、私人 system prompt、請求/回覆/憑證、私有端點均保留本機，Git 僅收匿名數據、公開合成測試及程式碼。