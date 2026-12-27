# R1｜第三輪：low 與現役 sampled DFlash 原始碼

同一新上下文、同模型、原生 sampler，僅單次請求 `reasoning_effort=low`。隨機取樣未固定 seed，結果描述性；四槽/正式設定維持不變。

- DONE/stop 98.060s，7174 completion，808 reasoning（11.26%），5,290漢字，6,290非空白字元。
- 人工覆核正式10篇（正則誤計13因總題/尾句），達到篇章數但字數不足。重複整行超額49.27%，重複8gram44.94%，MATTR500 .2141、bigram distinct .2787；可見重複仍明顯。
- 首個非空可見正文 wall14.405s，原生 generation73.31 tok/s，prefill851.97 tok/s（173 input，cached0）；available min70.022GiB、compress peak5.795GiB、Swapout0。
- 三組 xhigh/medium/low 均 FAIL。思考降低能緩解 token budget，不能消除正文重複。這不是僅由 Hermes 歷史引起，也不能斷言僅由量化或引擎引起。

## Sampled verify 源碼審查
官方 installed source：server.py 1996–2157 resolves request > model > global、5519–5567傳遞 sampling parameters；engine/vlm.py5374+/5500+ SamplingParams；scheduler.py9235+ 共用 metadata/logits processors；DFlash sampler path _resolve_draft_sampler、_sparse_top_k（top_k≤64 且 min_p/XTC限制）、_filter_support、_verify_on_support_batch：draft sampler 匹配 temp/top_p/top_k/min_p，p/q接受、residual及bonus sample、每 speculative row 使用實際 prefix processors。這是 source intended semantics，**不代表本機 ON/OFF 統計采樣分布等價已驗**，也不能只從 log loaded flag 認定使用效果。seed best-effort、未 seed 使用亂數；不要要求不同行程/不同驗證路徑逐位元相等。

下一步如安全空閒，用 medium 且只增加 repetition_penalty1.05（預設回看20 tokens，此乃診斷單次請求），再固定該 penalty 只擴 context size256；不變更全域或預設配置，不降品質、不用 hard no-repeat 直接掩蓋現象。DFlash OFF/A8 OFF 的區隔需另外批准隔離同權重維護實驗。目前引擎層根因仍待證。
