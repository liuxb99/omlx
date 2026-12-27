# R1.2 跨引擎長文品質唯讀調查（2026-12-27）

尚未得到與本機 Unbound MLX 4-bit、medium、相同採樣和任務完全等條件的外部公開結果。不能以不同權重或速度基準判定本機根因。

- [Meta 1.5 官方參數](https://dev.meta.ai/docs/muse-glimmer/settings)：temperature 1.0、top_p 0.95、top_k 64。medium 對應強度32，非硬 token 上限；EOT 終結 turn、EOM 結束可繼續訊息。52層有13層全域注意力，其餘滑窗。長上下文能力不代表長文產出不退化。
- [llama.cpp issue #35653](https://github.com/ggml-org/llama.cpp/issues/35653)：公開報告為官方 Muse 1.5 INT4 GGUF、Windows Vulkan、短日文散文、greedy，出現重複與未生成 EOT。後續每組六次包含 DFlash off + FA on 1/6、off+FA off 6/6；DFlash n-max3+FA on 1/6、n-max1+FA on 4/6、n-max3+FA off 5/6。即使停止 DFlash 仍可能退化，不能斷言 DFlash 單獨是根因。報告非本機引擎或現役改版權重。
- [Aun013 第三方 ExecuTorch INT4 消融版](https://huggingface.co/Aun013/muse-glimmer-1.5-abliterated)：官方未改 muse-inference 0.1.0rc6、CMP170HX、DFlash，作者自報中文長文 medium 相對 low 更連貫、xhigh 思考過長。非本機 Unbound，未提供完整原始回應與匹配長度，證據有限。
- [SGLang Muse 1.5 cookbook](https://lmsysorg.mintlify.app/cookbook/autoregressive/Meta/MuseGlimmer1.5)：標準及 DFlash 有數學短題證據，不是長文創作品質。
- [現役第三方 MLX checkpoint](https://huggingface.co/tuhoiisa/Muse-Glimmer-1.5-30B-Unbound-MLX-4bit)：第三方 Unbound 再 MLX 量化，與上述原模型及其他消融版不可混同。

本輪不變更任何設定，不下載模型。若後續原生策略不足，先提隔離同權重、同模板、同 medium、相同採樣下的 DFlash、A8、cache 等單變數對照，記錄原生 token/finish_reason、重複率、長度與獨立文體評審；未授權不執行設定切換。
