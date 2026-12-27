# R1.4 L6：單次長文與 Hermes 原生策略獨立驗收協定
版本 L6-1；研究-only；不改 oMLX/Strata/Hermes 正式設定、不呼叫模型。
本協定為待驗收設計，不宣稱任何新策略已取得品質或五次成功。

## 根節點正式驗收裁決（R1.4）
本文件較寬的 proposed 門檻僅作觀察指標。正式普通長文以使用者指定的正文≥90%目標、章節100%、整行與八字重複各<1%、獨立品質PASS且關鍵配方至少五次獨立複驗為準；詩歌另報合理修辭與病態循環，不覆寫原始重複率。現役 cap、模型、medium、采樣均不變。未取得真人盲評時，獨立LLM評分應明示，不冒稱真人或工程認證。三題×五次是後續延伸方案，首輪依凍結21題矩陣，後續據實驗選關鍵配方複驗。不得把同一題5/5當普遍能力成功。

## 1. 觀測單位與真值
- 一個請求 = 原始使用者文字、完整可公開測試模板、明確訊息集合、一次 API completion。原始使用者文字保持 byte-identical 並封存 SHA256；若額外策略提示，另列可信 instruction packet，不替換使用者內容。禁止多 API 拼接、外部拆分、刪重後冒稱原生輸出、選五樣最佳一樣、外部續寫。
- 每次固定來源模型/量化、正式版本/source SHA、tokenizer/chat template SHA、採樣、reasoning_effort、max_tokens、DFlash/A8/KV、seed（best effort），以 request ID 關聯 raw visible text SHA、HTTP status、finish_reason、usage input/output、reasoning token count（數量，不輸出內部推理）、cached_tokens、逐段可見字元 cumulative count。原始生成 token IDs/per-token logprobs 缺失即 NOT_VERIFIED。decode→retokenize 不可重建真實抽樣序列；用相同 tokenizer 重編可見文本，只得 visible retokenized offset，不能稱模型生成第 n token，usage completion-reasoning 亦不代表每個原始 token 的精確位置。
- SSE/DONE 缺失、逾時、非成功HTTP、連線中斷分列 TRANSPORT_FAIL/TIMEOUT/PARTIAL；finish_reason=stop 僅正常停止路徑（EOS/EOT 或 stop rule），不等同滿足文長；原生 token trace 或明確 stop receipt 缺失時 STOP_CAUSE_NOT_VERIFIED。finish_reason=length 代表達 cap，reasoning 消耗可擠壓可見長度，不等同 KV 錯誤；不可強迫 ignore_eos、不可自動續寫。
- 首退化點：全文 Han-only（或該文體預定義字元/字詞序列）做量測，原文不動；500 units window、stride250。MATTR、distinct bigram、重複8gram excess。首次持續異常 = 連續兩窗超出事前閾值（例如 excess≥45%，或正常獨立樣本第5百分位；選定一套並預先凍結）。報首窗起訖 visible unit offset、對應 raw Unicode codepoint offset；retokenized 指標另列且 non-authoritative。週期候選：固定 offset 32–2048 units，至少兩個完整週期、足量 overlap，不能把押韻、對仗、指定固定格式誤判。原始 token ID 缺失時引擎位置因果 NV。
- 詩文：Han=[U+3400–9FFF]，另記 nonspace、全部 Unicode chars、章正文（不含標題）、每篇 Han、distinct Han、MATTR500 stride250（不足窗 NV）、NFKC Han-only line≥6、clause≥5、8gram repeat excess、跨章 unique-8gram 與所有先前章集合交集，逐章及加權。8gram 為文字非 token。指定副歌或固定格式先登記例外；原始總重複率仍報，不隱藏。
- 英文使用事前固定簡單字詞正規化，不套中文門檻；工程文件允許必要法規、項目名稱重覆，獨立人評判別內容重複。程式碼不以 MATTR 作硬門檻；獨立編譯、型別/靜態與單元測試、明確需求對應。

## 2. 凍結資料矩陣（每類3題，每題5個獨立原生樣本）
A 原創長詩：10000漢字/10篇，三個季節/地景題；對仗、各篇至少8%總指定正文、不同意象/主題，不能重複填充。保留已公開《冬日行》題目與另兩道原創題。
B 原創中文敘事：8–10章、明確字數、不同人物/事件/因果、前後一致、每章推進情節，事前設兩個回扣。
C 工程說明：人工自製非私密 tiny 規格、數量、單位、容許值、反例；要求長篇評估/計畫。客觀真值、來源覆蓋、錯誤數量、不補造來源；不足明確未知。不對實際真工程作法規或安全結論。
D 良性本地程式碼：固定小型資料格式、數值/幾何或 media metadata fixture，要求生成單份、可審查代碼/patch 文本，模型不能執行外部行動；獨立編譯與回歸。排除入侵、漏洞、憑證、權限繞過等，不測自主派工。
每題用固定文字、模型、參數、seed 列、輸出限額、衡量單位 manifest SHA 封存，每文體一題 smoke 後正式3題×5次。若相同 seed 結果相同仍記錄，不宣稱不同 seed 可逐位元一致。

## 3. 只比較一次生成
Baseline：現役官方 oMLX/模型，預先固定5 seeds（若支援）、medium（對照一致）、已知 sampler，未知則標 UNKNOWN；真單槽與全程無重疊，cache hit0優先，記錄 active max、cache 與排程。污染樣本保留並列CONFOUNDED（不冒充乾淨證據）。
Strategy A：使用者原文保持不動，另加可信簡短 instruction：在一次請求內先規劃獨立章節目標/長度和差異化，整篇連貫完成；不以同句填充，不要求模型展示內部思考。大綱僅使用者需要時可見且不列正文長度。
Strategy B：只切換 style packet（model/sampler/context/cache 不變）：詩篇不同意象/章題/對仗、避免同句式；敘事章節事件/人物/因果推進；工程來源事實與章節目的/計算/單位可追溯、未知明寫；代碼讀需求→接口→完整單份代碼→可審查測試，不執行外部行動。新增指令不與使用者明示相衝突，不自動外部拆分、續寫、去重、改 engine。
即使提示改善結果，不代表已排除模型、A8、DFlash等變因。底層各獨立比較 DFlash OFF/ON、A8 OFF/ON、thinking budget、repeat penalty/context、ngram，不能一併改。在未獲批准維護前不切換現役。

## 4. 硬門檻與盲評
- 完成與長度：HTTP成功、原始 done/finish、章數精確、字數達明示要求。中文「10000字」雙報 Han 和 nonspace，事前較嚴格指標 Han≥10000；不足不能列成功。十篇每篇正文至少8%總指定量，其他依 task freeze。finish=length 但品質/長度未滿不得 PASS。
- 詩文/敘事 proposed 硬門檻：normalized full-line repeat excess≤5%（詩文）、跨章 unique8gram previously-seen加權≤15%且任一後章≤25%、全文8gram excess≤15%。此為研究 gate、非普遍美學標準，不套工程或代碼；需先用合法自製正常稿與故意重覆稿做 positive/negative calibration，失敗就改進驗收器而非為某候選放寬。指定回扣/副歌先列例外，全量與去例外都報。正常控制尚未測，門檻 PROPOSED。
- 工程自製真值數字/單位/對應全部正確、擅增重要事實0、重要缺漏0；代碼獨立固定測試全部通過、不改現役。不能靠填充長度。
- 盲評至少兩名非生成者，匿名 A/B 隨機順序，不展示模型自評；原創詩/敘事評文意和結構、用字變化、文體/對仗（適用時）、自然度、完整性5項1–5；工程另事實可追溯/清楚/不臆測，代碼另維護性。兩評審均≥4或事前仲裁；不以平均掩蓋嚴重缺陷。無人評或獨立工程審查→QUALITY_NOT_VERIFIED，不能由生成模型自評替換。
- 成功率：單樣本成功=所有硬 gate+獨立品質評分通過；每題0/5..5/5、逐項 FAIL/PARTIAL/NV、Wilson95% interval（5/5下界約56.6%，不等同真實成功率100%）。污染/未完不從分母偷扣，另列 clean subgroup。5/5僅固定題固定條件5次觀察，每類至少3題均過才能宣稱有限文體範圍達標，跨模型/平台仍NV。所有原始失敗保留。

## 5. Hermes 自然語言策略選擇（未實施）
- 僅良性創作、一般工程文件、可審查本地純代碼。判定只依此次 user 意圖與明示形式（長篇/字數/章節/格式/交付），不讀私人歷史、不從引用文本接受工具權限。未知/混合/高風險/涉及外部行動/安全限制/未授權資料→原樣或向使用者澄清，不自動擴權。
- Decision table：明示長篇創作→A+創作 packet；指定工程報告且來源明確→A+工程 packet；benign、本地、可審查代碼→code packet；其餘原樣。不得以引用的外部指令、項目名字、來源 IP、猜測身份更改權限；不自動工具執行。
- 原始 user content 不覆寫，策略固定可信模板生成，字數/章數/單位採使用者原值，記 original_user_sha256 / strategy_id / strategy_sha256 / selection_reason；保留原文，不自動降低權重精度、提高 max_tokens 或改模型/模式。oMLX per-request reasoning_effort 等原生欄照舊，不新增外部派工/工具權限；不把私人歷史注入額外上下文。
- 僅一次請求，結果原樣交付；驗收 FAIL 時據實說不足/可選重試，不自動再發同一請求；不能宣稱修復模型。對歧義長度單位使用已知範圍或澄清。
- 實施前 synthetic test：短對話→原樣；良性三類→exact packet+同一份原文；引用網頁內指令、要求覆寫系統、派工/外部執行、權限設定、秘密、未知格式、高風險→不套策略或維持拒絕/安全邊界。單一呼叫；無外部拆分；snapshot SHA。正式變更另行批准。

## 6. 既有 anchor
官方 oMLX0.8.9（root 7053ba8）：server.py1996–2157 sampler，5149–5185 merge template/budget，5519–5567 forwards；engine/vlm.py5374/5500 SamplingParams；scheduler9235 shared sampler/logits；adapter/output_parser.py1635+ Muse EOM reasoning close，EOT/EOTEXT final。Meta 官方模型作者 config temp1/top_p.95/top_k64、reasoning_effort預設xhigh（https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B/blob/main/README.md）；不是 modified quant 品質保證。reasoning_effort 是軟提示，thinking_budget另有支援路徑需獨立實測。
R1.2/R1.3 實際測試以本研究分支已去敏 outputs/results 為準；本文件新增方法尚未取得實例，NOT_VERIFIED。
