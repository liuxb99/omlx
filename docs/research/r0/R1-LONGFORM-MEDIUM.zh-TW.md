# R1｜第二輪：同一乾淨請求，僅 medium 思考強度

相同模型、現役服務、單路、同一原創長篇題目、相同原生 sampler。只增加 request-level `reasoning_effort=medium`。無 seed 控制，單輪為描述性比較，不是統計因果結論。兩臂 prefix cache 不同：xhigh 149 cached / medium 0 cached，因此不可把 TTFT 或 prefill 差歸因於 effort。

| 指標 | 缺省 xhigh | medium |
|---|---:|---:|
| 結束 | length / DONE | stop / DONE |
| wall s | 421.999 | 138.635 |
| completion tokens | 32,768 | 9,702 |
| reasoning tokens | 31,373 | 2,390 |
| reasoning 比例 | 95.74% | 24.63% |
| Han chars（整文） | 1,112 | 6,333 |
| 非空白字元 | 1,277 | 7,295 |
| 重複整行超額率 | 9.09% | 43.95% |
| 8gram重複超額率 | 2.81% | 45.46% |
| MATTR500 Han | .3853 | .1679 |
| bigram distinct | .6499 | .2064 |
| 原生 generation tok/s | 77.68 | 70.09 |
| Free+Inactive min GiB | 66.389 | 65.781 |
| compressed peak GiB | 5.807 | 5.795 |
| Swapout delta | 0 | 0 |

medium 首個真正非空正文到達 wall60.408s；native time_to_first_visible_token .28s 明顯不是這一值，綜合時間需修正量測定義。人工核對十個正式篇章標題（自動 regex 把前後裱題誤計12，已人工覆核），十篇可見正文含題頭 6,248 漢字，分題下正文 Han 數 700/686/672/560/616/504/616/616/611/627。未達萬字、重複嚴重，FAIL。xhigh 正文未完成不可用其低重複比例冒稱較高品質。

## 實際 oMLX tokenizer 編碼驗證
官方 `/tokenize` 走現役引擎模板路徑；固定原創短句，無 GPU decode、不變更服務：
- 所有四臂 162 input tokens、max_model_len 262144。
- default 和 xhigh 的 token IDs 逐位元相同，SHA f01063830c035bd012a4067a530431b1a4c9be9bea11b4bceaf38a5b8cfdf955。
- medium：ca4299dc186f6b5212c4c9cbfe61f6f02c7d581c5f5171bb9cecef6a62ee68b3。
- low：df4c98d6200a1e05978629d5461cc53f2e4b12d1374ddb2f6b8b3d4868ad02f8。
由此確認 request-level effort 可改變現役模板，不能說參數完全失效；強度不是 token 預算。

結論：已證實 (1) 缺省思考耗盡輸出預算；(2) 即使乾淨上下文、medium、正常 stop，正文仍嚴重重複。因此不只 Hermes 歷史複製。模型權重／量化／DFlash／sampling context 等原因仍未分離。下一步單獨 low，再在固定 effort 下做明確 repetition_penalty 與 context window 單變數；如須 DFlash OFF 或 A8 OFF，只在之後另行批准維護、固定同權重測試。不要修改現役全域配方或權重。
