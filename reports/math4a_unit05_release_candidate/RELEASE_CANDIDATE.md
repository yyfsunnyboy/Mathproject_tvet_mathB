# Math4A 單元05 空間中的平面：Gencode V3 與標準正式包候選

狀態：`review_candidate_not_released`。人工審核：`not_approved`。本文件供獨立驗收，不代表核准、Promotion 或正式發布。

分支：`work/math4a-u05-stage1-review`，基準為 Stage 1 提交 `8b0e6439`。候選提交：`fe155602`。沒有合併、push、部署、重啟正式服務或寫入正式資料庫。

## 來源

- 唯一正式來源快照：`instance/u05_verified_source/verified-stage1.json`
- SHA-256：`92a4bd0461e2f100851a1407742829423e072aeabfdedf3c5216c6e3118d7551`
- 範圍：curriculum `general`、publisher `longteng`、volume `數學4A`、chapter `單元5 空間中的平面`、section `5.空間中的平面`
- DOCX SHA-256：`6978442f933450f2985bbb8ddebe0f461abf0b0fe3ddd760515fa38eae2af035`
- PDF SHA-256：`495caba42751a5fa9e3c4bdb5cd541bd3a41f7c604bb878ebecd6ef3ae6f275a`
- 31 個來源：8 例題、9 隨堂練習、4 個獨立觀念澄清、6 基礎習作、4 進階習作。章末共 14 題。
- 4 題附圖，4 個不同雜湊：
  - 例題6，`2101894-1.png`：`07c747a6277dbdb94616529d021bbc0bcacf4d06ee5d4c5d762cfc8790e5216d`
  - 基礎題2，`2101889-1.png`：`71d6090af1a5029ec0c2147d54b253a3cfc0c4c2bb8a7225793812a78c8d056f`
  - 進階題8，`2101900-1.png`：`3a92066322ad08cd9b3f392523c2a374465048a28ff86a755117a8df9cbedb52`
  - 進階題10，`2101892-1.png`：`e0b4259cbd30276d9a49b9afd43e919935d385fb6966ba07f9810b14c799065b`
- 釘選檔：`core/domain/promoted/math4a_u05_planes_in_space/verified_source_pins.json`。

快照與圖片位於被 git 忽略的 `instance/`，不納入提交。

## 各 Skill 的分母

| Skill | 來源數 | 學習來源 | 基礎 | 進階 | 章末評量題位 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `gh_PlaneEquation` | 14 | 9 | 4 | 5 | 5 |
| `gh_AngleBetweenTwoPlanes` | 7 | 4 | 2 | 2 | 3 |
| `gh_PointToPlaneDistance` | 10 | 4 | 2 | 2 | 6 |

`gh_PointToPlaneDistance` 依定義與題型分成兩組：

- 點到平面的距離，6 題：例題7、隨堂練習8、觀念澄清3、基礎題5、進階題7、進階題10。
- 兩平行平面的距離，4 題：例題8、隨堂練習9、觀念澄清4、基礎題6。

沒有新建 `gh_DistanceFormulas`。

三個 Skill ID 只出現在單元05 的 Stage 1 資料與來源對照。promoted registry 沒有這三個 Skill 的既有全域預設，也沒有其他冊章共用。未核准 bundle 因此提議將三個 Skill 綁定本單元 domain。請求範圍仍限制在數學4A 單元5。`configs/gencode_promoted_capabilities.json` 沒有修改。

每道來源各自保留為獨立 operation，共 31 個，前綴為 `m4a_u05_`。

## 章末 14 題

| 位置 | 教材題號 | 來源 ID | 出題 | 原題答案 |
| ---: | --- | ---: | --- | --- |
| 1 | 觀念澄清1 | 2101887 | 變題 | ○ |
| 2 | 觀念澄清2 | 2101897 | 變題 | ○ |
| 3 | 觀念澄清3 | 2101905 | 變題 | ○ |
| 4 | 觀念澄清4 | 2101906 | 變題 | × |
| 5 | 基礎題1 | 2101888 | 變題 | \(x+2y-2z=3\) |
| 6 | 基礎題2 | 2101889 | 固定原題與原圖 | (1) \(c=1\)；(2) \(d=-4\) |
| 7 | 基礎題3 | 2101890 | 變題 | \(2x+y+2z=7\) |
| 8 | 基礎題4 | 2101898 | 變題 | \(1/\sqrt{10}\) |
| 9 | 基礎題5 | 2101899 | 變題 | (1) \(x-2y+2z=2\)；(2) \(OH=2/3\) |
| 10 | 基礎題6 | 2101907 | 變題 | (1) \(11/6\)；(2) \(2x-3y+6z=3\) |
| 11 | 進階題7 | 2101908 | 變題 | 最大值 \(2\sqrt{2}\)，於 \(P=(-3/5,4/5,0)\) 達到 |
| 12 | 進階題8 | 2101900 | 固定原題與原圖 | (1) \(3x-4y-5z=2\)；(2) 45° 與 135° |
| 13 | 進階題9 | 2101891 | 變題 | \(x-y+z=0\) |
| 14 | 進階題10 | 2101892 | 固定原題與原圖 | (1) \(HD=6\)；(2) \(AD=3\sqrt{2}\) |

章末畫面只顯示題號與總題數，例如「第 14 題／共 14 題」。章末題不記錄 Skill 掌握，也不計卷分。單題換題只更換目前題位，鄰題維持不變。

## 判分

- 判分綁定已核對來源，使用有界解析器。
- 平面方程式接受非零倍數、項次順序改變、點法式與截距式。錯誤常數、`0=0` 與重複等號判錯。
- 法向量接受非零倍數，零向量判錯。
- 兩平面夾角接受一對互補角，順序不限。重複填寫同一個角度，或只填其中一個角度，判錯。兩平面垂直時只接受單一的 90°。
- 隨堂練習7 的答案是 \(\sin\theta=\sqrt{6}/3\)，\(\theta\) 為 55° 與 125°。進階題8 的夾角為 45° 與 135°。題面顯示兩個角度欄位，不顯示答案。
- 反求平面係數且有兩個解時，兩個解順序不限。只給一個解或重複同一個值判錯。隨堂練習8 為 \(d=-1\) 或 \(d=11\)；隨堂練習9 為 \(d=-9\) 或 \(d=11\)。
- 隨堂練習5 使用原生表格。xy 平面保留提示 \((0,0,1)\) 與 \(z=0\)；yz 與 xz 平面的法向量和方程式共四個空白輸入。學生題面顯示「完成下表。」。等價答案 \((-2,0,0)\)、\((0,3,0)\)、`2x=0`、`-y=0` 在隔離學生入口提交後判為答對。

## 原題、附圖與隨堂練習7

例題6、基礎題2、進階題8、進階題10 固定使用教材原題與原圖，`generator_mode` 為 `original_fallback`，`variation_available` 為 false。隨堂練習5 固定使用原生表格原題。

四張原圖放在可手寫的題幹層，位置為 `stem_with_handwriting`。隔離學生入口已看到例題6 的太陽能板圖、基礎題2 的平行六面體圖、進階題8 的筆電圖與進階題10 的長方體圖。

隨堂練習7 的題面包含太陽能板情境、點 \(C(2,-1,3)\)、點 \(D(1,-2,2)\) 與夾角 \(\theta\)，可以直接作答，不需要前一題的答案。

Lean SOP §0.2.1 所列的缺圖檢查，以及 Generator 執行失敗後退回原題，仍是 IMPLEMENTATION_GAP。本單元的候選來源沒有缺圖題。

## 提示、鍵盤與參考解

- 每題有三個 AI 提示，並提供逐小題提示。初始學生資料不含答案與參考解，也不含判分用的平面係數與法向量。
- 數學鍵盤提供平面方程式所需的 \(x\)、\(y\)、\(z\)、等號、加減號、分數與根號；角度題提供度數符號。
- 章末「查看參考解法」顯示參考解與參考答案。進階題10 的參考解原先在畫面留下未排版的 `\frac{18}{3}`。單元05 的參考解現在使用既有的參考文字排版，畫面顯示分數 \(\frac{18}{3}\)，參考答案為「(1) HD：6；(2) AD：3√2」。

## 標準正式包 recipe

1. 確認快照雜湊為 `92a4bd0461e2f100851a1407742829423e072aeabfdedf3c5216c6e3118d7551`。
2. `.gitattributes` 對 `core/domain/promoted/math4a_u05_planes_in_space/**` 設定 `text eol=lf`，涵蓋套件根目錄與子目錄。
3. 在 checkout 之外建立未核准 bundle：

   ```powershell
   python scripts/build_math4a_u05_release_bundle.py --bundle "$env:TEMP\mathb-4a-u05-inspect\release-bundle-fe155602" --reviewed-commit fe15560295b9d2e429ce401cfb82ff59b14cbc23
   ```

4. Manifest 與 wrapper 樣板位於 `reports/math4a_unit05_release_candidate/manifest_templates/`。狀態為 `manifest_template_not_installed`，人工審核為 `not_approved`。`gh_PlaneEquation` 有 14 個 component，`gh_AngleBetweenTwoPlanes` 有 7 個 component，`gh_PointToPlaneDistance` 有 10 個 component，合計 31。已安裝的 wrapper 沒有變更。
5. `core/gencode/checker_registry.py` 登錄 `math4a_u05_verified_answer_checker`，答案類型包含 `table_fill`。登錄 checker 不會啟用 domain。

未核准 bundle 建立在 checkout 之外：`%TEMP%\mathb-4a-u05-inspect\release-bundle-fe155602`。

標準 preflight 結果為未通過，阻擋項目只有兩項人工審核：

- `human_review_not_approved`
- `approved_revision_mismatch`

Bundle SHA-256：`7b2c247768d4bb379e37c54ce943ab73d4a93ba5dcd0f42d4407e6a12d36d20d`。

Bundle 包含 31 個 operation、62 個 smoke case 與 3 個 Skill 綁定。bundle 的審核狀態為 `not_approved`，記錄的候選提交為 `fe15560295b9d2e429ce401cfb82ff59b14cbc23`。發布設定維持 `review_candidate_not_released`。promotion gate 沒有修改。

Bundle 內 7 個套件檔案與候選提交 `fe155602` 的 Git blob 位元組一致，且使用 LF。候選提交中套件與 manifest 樣板的 113 個 `.py`／`.json` 檔案也使用 LF，並與工作目錄位元組一致。

## 隔離測試

- 單元05 候選、學生入口、發布候選、單元05 Stage 1 審核，以及單元04 候選、發布候選與學生入口：69 passed，25 skipped。
- 31 個來源的 seed 0–39 檢查正確答案、錯答與漏答。
- 候選與發布套件的 `source_contracts.py`、`checkers.py`、`figures.py` 位元組一致。
- 重新產生的 manifest 樣板與目錄中的樣板一致，106 個檔案，差異 0。
- 候選、發布套件、runtime 與 builder 的 Python 編譯通過。
- `git diff --check` 通過。
- 隔離服務 `http://127.0.0.1:5075` 使用暫時 SQLite 與合成學生帳號。已檢查隨堂練習5 的表格與等價答案、隨堂練習7 的獨立題面、漏答、重複角度與反向角度、四張原圖、章末題數、進階題10 的正確答案與參考解。正式服務的 5000 埠沒有重啟。

## 未測與待辦

- 手寫辨識與 AI 助教使用的外部 AI 服務沒有實際呼叫。
- 獨立 QA、人工核准、registry activation、Promotion、發布與正式服務重啟都沒有執行。
- 沒有合併或 push。

## 結案六項

1. 教材 Stage 1：正式 Stage 1 已完成，提交為 `8b0e6439`。本候選使用的快照雜湊與指定值一致，共 31 列、4 題附圖、4 個不同雜湊。
2. 原題完整性與 Fallback：31 個來源的 seed 0 保留教材原題。4 個附圖來源與隨堂練習5 固定使用原題，附圖來源並保留原圖，均可評分。§0.2.1 的缺圖檢查與執行失敗退回原題仍是 IMPLEMENTATION_GAP。
3. Gencode V3 已核准的覆蓋範圍：沒有已核准的單元05 Gencode V3。候選保留全部 31 個來源；26 個來源提供變題，5 個固定原題來源保留原題。
4. 未通過題型及原因：沒有不評分的來源。未核准 bundle 的阻擋項目列於上方 preflight 結果，兩項都屬於待完成的人工審核。
5. 教師人工審核：`not_approved`，等待獨立驗收。
6. 正式發布及學生端狀態：未發布。manifest 與 wrapper 沒有寫入正式位置，沒有執行 verify-live。正式服務不需要因本候選重啟；若日後正式啟用，再由管理者決定重啟。

提交不包含教材 PDF、DOCX、圖檔、原始報告、資料庫、快照或憑證。
