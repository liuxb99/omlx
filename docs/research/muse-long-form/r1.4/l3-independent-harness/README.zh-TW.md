# R1.4 L3—獨立原件與模型靜態驗收
 
固定 prompt matrix Git blob a045de622fc9bb37a72f4a4229efd74ff3bb6ad1，ORACLE blob 3096b6b75109f697c541d2c303167155dae93e2e；實際模型回覆在 98014b3c197a8bacfddce46984c9611b10c45a54/docs/research/muse-long-form/r1.4/outputs/L3-{A,B,C}.json。此分支只含可信原創固定驗收器/fixture/證據，不複製或執行任何模型程式。
 
## 自撰可信 fixture 技術實測
Debian 既有 Go1.26.5 linux/amd64。三次 MemAvailable 46347620/46349904/46358784KiB、PSI avg=0、pswpout11129890。UID1000，unshare --user --map-current-user --net，只有 loopback、route rows=0。GOMAXPROCS=1、-p=1、nice15、CGO_ENABLED=0、GOPROXY=off、GOSUMDB=off、GOTOOLCHAIN=local、GOWORK=off、GOENV=off；所有生成的可信文件/Go cache/tmp/home 都在新 SSD 工作目錄，沒有使用使用者原檔或服務。wall timeout 250s；Go test bounded 10s。
- A 3 main PASS（內含128個 seed314159 oracle cases）；B / C-green 各4 main+162 sub PASS（各128 random、28 JSON negatives、6基本 sub，另有邊界/直接非法/排序/空陣列）；C-red exact prompt 原件實際功能 FAIL，不是 compile FAIL，含半開端點、多重覆蓋、排序反例。完整 native logs。
- 格式檢查器自身3正20負 PASS；AST inspector自身2正10負 PASS。AST parser只回 REVIEW_REQUIRED，不是批准。
- 真 native CLI 單一 binary 測試，每 B / C-green 5正2負全對；C-red valid結果[false,true,false,false,true]，invalid[true,true]，皆符合預先固定期待。三失敗覆蓋三已知問題（有獨立排序例）；未調低門檻。這些 binary 是自寫可信 fixture，未用任何模型源碼。
- Gate後 MemAvailable46352056KiB；Swapout不增，PSI avg0（total 小幅調度但仍0）。
 
## 真實模型輸出，靜態審查 only
三組 strict JSON envelope 路徑/格式 PASS，raw response SHA 完整對上，四檔 AST parse/白名單檢查通過 REVIEW_REQUIRED。見 evidence/actual-format.jsonl 和 actual-ast.log。未編譯、未執行，不能宣告功能PASS。
- A: sum.go L18–32 ID ASCII；L34–47 >256/0..1e6/非nil空、先驗證全輸入；L50–62 int64加總、排序，最大256,000,000安全。本地64位元 scope 靜態無明顯功能錯。
- B: protocol.go L49–77 bounded input/IDs/unique/ranges；L79–128 exact typed JSON number/pair；L129–158 rejects non-array/null、array limits；L160–229 duplicate/unknown/missing keys；L232–327 top array and trailingEOF；analyze.go L5–9 validate/empty allocation、L16–17半開計數、L34–35每tick overlap一次、L47 sort。L94→98 ParseInt64再轉int對32bit有截斷風險，64bit本題未證實有錯；L154/257 讀完整陣列才拒超長，固定CLI 64KiB 安全界限但 raw Parse 大輸入資源上限應提前檢查。非標準平台及大輸入NOT_VERIFIED。直接Typed nil slice與JSON null不同、未用模糊規格製造假FAIL。
- C: analyze.go L6保留固定 Validate、L13 <end、L24 overlap++、L36 stable exact ID sort；三個原始問題靜態全部修正。沒有不必要外部能力。本地功能未執行。
 
## 隔離阻塞
Dot cloud：/usr/bin/go 非Go語言工具（go version=Unknown option），無已裝Go SDK；unshare net或bwrap失敗。Debian net namespace可用，bwrap --unshare-all 以自建source/go.mod dummy test 則 loopback NETLINK_ROUTE denied。podman/docker/nerdctl ABSENT，未下載或啟daemon，無完整 file isolation 證明。**模型 source compile/runtime = BLOCKED**。不可把 AST 白名單誤當 sandbox，更不能從可信 fixture 自動升級成執行模型程式。如需未來執行，須先以正式隔離環境做新建dummy home不可讀、固定工具鏈/工作根唯讀/有限寫入、獨立網路、UID非特權、CPU/RAM/時限、模型完整人工審查和外部工具允許清單。不繞目前阻塞、不讀私人檔案。沒有任何實際模型 inference/network/host process 操作。
 
## 重現方法 (僅可信原件)
 .go.txt 是驗收者自撰 fixture或固定測試，不是模型輸出；每case在新目錄依清單複製為 .go。go.mod原件固定，不用模型生成的go.mod；A: reference/sum.go.txt + tests/sum_test.go.txt 到 internal/ledger。B/C-green: reference/protocol.go.txt + reference/analyze.go.txt + tests/interval_test.go.txt 到 internal/ledger；C-red 只換 reference/buggy_analyze.go.txt。B及C三案另複製 tests/main.go.txt 到main.go。audit/兩檔複製到獨立目錄 main.go/main_test.go。所有目錄有固定go.mod。單獨執行 python3 inspect_response.py --selftest；inspect_response.py L3-B 從stdin僅讀原JSON，報SHA，不產檔不執行源碼。AST inspector 僅讀stdin並解析，需編譯信任的audit本身，勿把任何模型 source 編譯當 AST。
 
在已許可的安全環境，對可信fixture go test -p=1 -count=1 -timeout=10s -v ./...；C-red 只採 -run TestIntervalExamples 必須功能FAIL，非編譯失敗。go build -trimpath -p=1 -o fixture-cli . 對可信 B/C-green/C-red；tests/blackbox_self.py ROOT CASE 僅指向驗收者持有的3個可信binary，禁止應用未知產品或模型候選。所有go執行禁下載/私有資料/網路，不准在未正式驗證 filesystem sandbox 時執行模型程式。
