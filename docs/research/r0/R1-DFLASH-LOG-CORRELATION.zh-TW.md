# R1｜原生 propose/verify 日誌對帳補充
- xhigh 在 native 日誌可關聯 same scheduler UID 的兩段：2,002/3,166 與19,333/24,923，合計21,335/28,089 proposal acceptance=75.96%；log tokens 3,355+29,408=32,763 與 API completion32768 差5，不強制調平。API reported 421.98s、77.68tok/s。測試開始 idle，但後續有其他請求完成，不能把此臂當全程獨占 GPU。
- medium 間隔 native proposal accept4,209/6,386=65.9%，native 9,703 vs API9,702，差1，API 138.63s、70.09tok/s。
- native sampled verification 實際是啟用的。兩臂沒有 sampler debug 欄位，實際生效的 temperature/top_p/top_k 不能只憑日志獨立證明；配置與源碼路徑符合作者設定。
- 既有 repetition penalty=1 時不啟用 anti-repeat processor，單獨改 repetition_context_size 對 penalty 無作用；要先啟用小幅 penalty，再在固定 penalty 下比較 window 大小。
- 跨臂 seed 未固定、cache/競爭不完全等價，不能把兩臂速度差全歸於思考。匿名品質對比仍可展示各臂實際失敗輸出，未證明被測參數唯一因果。
