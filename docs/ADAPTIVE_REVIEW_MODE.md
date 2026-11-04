# 自適應複習模式 (Adaptive Review Mode) 技術與功能說明書

---

## 1. 模式概述 (Overview)

「**自適應複習模式 (Adaptive Review Mode)**」是本平台針對學生完成單元學習後，提供的一套**非線性、以能力證據為導向的智慧複習與動態補救機制**。

在傳統教學流程中，複習通常依賴死板的章節測驗卷或線性題庫刷題，容易出現兩個極端：
1. **已熟練內容重複練習**：學生在已經精通的知識點上耗費大量時間。
2. **底層弱點未被根治**：當學生在高階題型卡關時，傳統系統往往只重複出同一類題，無法識別並回溯補救造成錯誤的「先備知識缺漏（Prerequisites Gap）」。

自適應複習模式打破固定的章節順序，結合**弱點導航演算法**、**三維認知能力模型 (A-U-C)**、**PPO 強化學習路由**與 **RAG 錯誤診斷**，在學生作答的過程中動態繪製能力軌跡，自動鎖定最脆弱技能並提供精準的梯級補救。

```text
傳統複習模式：
單元 1 題目 ──> 單元 2 題目 ──> 單元 3 題目（線性固化、無法針對弱點）

自適應複習模式：
全域技能池 ──> 弱點評分 (Weakness Score) ──> 題目難度匹配 (RS Recommendation)
                       │                              │
                       ▼ 答錯 (觸發 AI 診斷)           ▼
               先備概念補救 (Bridge) ◄── 降維回溯前置知識點
```

---

## 2. 三層核心架構整合 (Three-Layer Architecture)

依據平台架構規範（`AGENTS.md`），自適應複習機制嚴格遵守「三層職責分離」設計原則：

```mermaid
flowchart TD
    subgraph Layer1 ["1. 教材進程層 (Progression)"]
        direction TB
        L1_A["教材小節與章節階層 (Textbook Sequence)"]
        L1_B["技能前置關係依賴網 (Prerequisite Dependency)"]
    end

    subgraph Layer2 ["2. 路由策略層 (Routing - PPO)"]
        direction TB
        L2_A["學生當前狀態評估 (Local APR / AKT)"]
        L2_B{"PPO 決策動作 (Route Action)"}
        L2_Stay["stay: 維持當前主線練習"]
        L2_Remediate["remediate: 切換至前置補救路線"]
        L2_Return["return: 補救通過後返回主線"]
        L2_B --> L2_Stay
        L2_B --> L2_Remediate
        L2_B --> L2_Return
    end

    subgraph Layer3 ["3. 診斷與補救層 (Remediation - RAG)"]
        direction TB
        L3_A["AI 認知錯誤診斷 (Concept vs Calculation)"]
        L3_B["向量知識庫檢索 (Chroma Bridge Retrieval)"]
        L3_C["前置子技能推薦 (Bridge Candidates)"]
        L3_A --> L3_B --> L3_C
    end

    Layer1 --> Layer2
    Layer2 --> Layer3
```

1. **教材進程層 (Progression)**：
   - 負責管理冊別、章節、小節及知識點家族（Family）的前後相依性。
   - 保證複習範疇具備清晰的教科書拓撲定位，防止脫離課程標準。
2. **路由策略層 (Routing - PPO)**：
   - 依據學生的即時掌握度（APR）與歷史作答反饋，由策略模型決定派題方向：
     - `stay`：維持在目前技能主線持續強化。
     - `remediate`：切換至弱點對應的補救路線（Bridge）。
     - `return`：補救成功後安全返回主線。
3. **診斷與補救層 (Remediation - RAG)**：
   - 透過 LLM/AI 分析錯因分類（觀念理解缺漏 vs 計算計算疏忽）。
   - 經由 Chroma 向量知識檢索匹配具體的跨技能（Cross-Skill）補救路徑（如：由高職多項式除法向下錨定至國中整數符號法則）。

---

## 3. 核心演算法與數學模型

自適應複習引擎主要落實於 [`core/adaptive_engine.py`](file:///c:/Users/yehya/Documents/GitHub/Mathproject_tvet_mathB/core/adaptive_engine.py) 與 [`core/adaptive_config.py`](file:///c:/Users/yehya/Documents/GitHub/Mathproject_tvet_mathB/core/adaptive_config.py)。

### 3.1 弱點技能挑選演算法 (`select_review_skill`)

在複習模式下，系統每回合從學程技能池（`review_skill_pool`）中動態挑選下一題的目標技能。

#### 弱點評分公式 (Weakness Score)
對技能池中的每一項技能 $s$，計算弱點指標：

$$\text{Weakness Score}(s) = \text{wrong} \times 2 + \text{fail\_streak} \times 3 + (1.0 - \text{acc}) \times 5$$

- $\text{wrong}$：該技能的歷史累積做錯次數。
- $\text{fail\_streak}$：目前的連續答錯題數（突顯當前痛點）。
- $\text{acc}$：該技能的答對率（$\text{correct} / \text{attempts}$；未作答者預設 $1.0$）。
- **排序原則**：按分數降冪排列，分數越高代表學生在該技能上越脆弱，優先出題。

#### 防疲勞與先備關聯導航 (Prerequisite Navigation)
為避免學生在同一弱點技能連續失敗產生挫折感，演算法具備動態防卡題機制：
1. **全無作答或全對狀態**：若最高分仍為 $0$，排除上一題後於技能池中隨機均勻抽題。
2. **最弱技能非上一題**：直接派發該弱點技能。
3. **最弱技能恰為上一題**（連續觸發同一弱點）：
   - 自動檢索「**同章節關聯技能**」。
   - 自動遞迴檢索「**先備技能 (Prerequisites)**」。
   - 從具備關聯的技能中篩選出候選題型派發，藉由「旁敲側擊」或「追溯源頭概念」解開學習瓶頸；若無關聯技能，則依序派發第二弱之技能。

---

### 3.2 多維題目推薦系統 (Recommendation Score, RS)

選定目標技能後，[`recommend_question`](file:///c:/Users/yehya/Documents/GitHub/Mathproject_tvet_mathB/core/adaptive_engine.py#L100-L182) 會在候選題目中為學生量身挑選最合適的實例：

$$RS = W_{\text{level}} \cdot S_{\text{level}} + W_{\text{non\_repeat}} \cdot S_{\text{non\_repeat}} + W_{\text{concept}} \cdot S_{\text{concept}} + W_{\text{calc}} \cdot S_{\text{calc}} + W_{\text{import}} \cdot S_{\text{import}}$$

#### 權重設定（依據 `adaptive_config.py`）：
| 規則維度 | 權重參數 | 數值 | 設計意圖 |
| :--- | :--- | :---: | :--- |
| **難度適中性** | $W_{\text{level}}$ | $0.40$ | 確保題目難度落在學生「最近發展區 (ZPD)」，避免過難或過易 |
| **題目變化性** | $W_{\text{non\_repeat}}$ | $0.30$ | 過濾最近做過的 $N=5$ 道題，確保變化性 |
| **觀念強化** | $W_{\text{concept}}$ | $0.15$ | 學生觀念理解度 $U$ 越低，觀念型題目得分越高 |
| **計算強化** | $W_{\text{calc}}$ | $0.10$ | 學生計算熟練度 $C$ 越低，計算型題目得分越高 |
| **知識點重要性** | $W_{\text{import}}$ | $0.05$ | 依課綱考點重要性權重加成 |

- **難度匹配公式**：
  $$\text{diff} = |A_{\text{student}} - H_{\text{question}}|$$
  $$S_{\text{level}} = \max\left(0, 1 - \frac{\text{diff}}{\text{ABILITY\_MAX}}\right) \times (\text{若 } \text{diff} \le 20 \text{ 則加成 } 1.5)$$

---

### 3.3 學生三維認知能力模型 (A-U-C Model)

系統為學生在每個知識點維護三維能力數值：
1. **綜合能力 $A$ (Overall Ability)**：範圍 $0 \sim 200$，預設 $20.0$。
2. **觀念理解 $U$ (Concept Understanding)**：範圍 $0 \sim 100$，預設 $20.0$。
3. **計算熟練度 $C$ (Calculation Proficiency)**：範圍 $0 \sim 100$，預設 $20.0$。

#### 答對時的增長公式：
結合學生的作答時間因數 $T_{\text{factor}}$ 與題目難度 $H$：
- 作答迅速 ($< 60\text{s}$)：$T_{\text{factor}} = 1.2$
- 正常速度 ($60 \sim 180\text{s}$)：$T_{\text{factor}} = 1.0$
- 作答費時 ($> 180\text{s}$)：$T_{\text{factor}} = 0.8$

$$A_{\text{new}} = \min\left(200, A + \frac{H}{2} \cdot \left(1 - \frac{A}{200}\right)\right)$$
$$U_{\text{new}} = \min\left(100, U + 2 \cdot \left(1 - \frac{U}{100}\right) \cdot T_{\text{factor}}\right)$$
$$C_{\text{new}} = \min\left(100, C + H \cdot \left(1 - \frac{C}{100}\right) \cdot T_{\text{factor}}\right)$$

#### 答錯時的精準懲罰：
學生答錯時，系統不進行粗暴的總分扣減，而是經由 AI 診斷錯誤類型（`concept` 或 `calculation`），進行精準維度懲罰：
$$\text{Penalty} = 0.6 \times H$$
- 若屬**觀念錯誤**：$U_{\text{new}} = \max(0, U - \text{Penalty})$
- 若屬**計算失誤**：$C_{\text{new}} = \max(0, C - \text{Penalty})$

---

## 4. 學習狀態機與補救循環 (Remediation State Machine)

自適應練習會話依據下述狀態機流轉：

```text
       ┌───────────────┐
       │     開始      │
       └───────┬───────┘
               ▼
       ┌───────────────┐
  ┌───►│  主線練習中   │◄─────────────────────────────┐
  │    │  (Mode: main) │                              │
  │    └───────┬───────┘                              │
  │            │ 答錯且觸發弱點                        │
  │            ▼                                      │
  │    ┌───────────────────────────┐                  │
  │    │    AI 錯誤診斷與分析      │                  │
  │    │  (Diagnose & RAG Bridge)  │                  │
  │    └───────────┬───────────────┘                  │
  │                ▼                                  │
  │    ┌───────────────────────────┐                  │
  │    │     前置子技能補救中      │                  │
  │    │    (Mode: remediation)    │                  │
  │    └───────────┬───────────────┘                  │
  │                │                                  │
  │          連續答對達標                             │
  │                ▼                                  │
  │    ┌───────────────────────────┐                  │
  │    │      返回主線確認         ├──────────────────┘
  │    │     (Mode: returned)      │
  │    └───────────────────────────┘
  │
  └──── 持續精熟進階題型 (PPO Action: stay)
```

### 實際學習案例（高職數學 B）：
- **主線題目**：技高數學 B4 排列組合「二項式定理展開式求係數」。
- **答錯現象**：學生公式列式正確，但負數奇數次方與係數展開運算錯誤。
- **AI 診斷**：判斷為「符號次方詮釋錯誤（`signed_power_interpretation`）」。
- **補救橋接 (Bridge)**：系統發出 `remediate` 動作，暫時將主線掛起，推播國中基礎「同底數乘法與負數乘方」之微生成器題目。
- **返回驗證 (Return)**：學生在補救技能連續答對 2 題後，系統給予鼓勵並發出 `return` 動作，重新帶回「二項式定理」主線題目進行再測。

---

## 5. 使用者介面與互動體驗 (UI & UX)

前端整合於 [`templates/adaptive_practice_v2.html`](file:///c:/Users/yehya/Documents/GitHub/Mathproject_tvet_mathB/templates/adaptive_practice_v2.html)：

```
┌────────────────────────────────────────────────────────────────────────┐
│  技高數學 總複習模式                                                    │
├───────────────────┬────────────────────────────────┬───────────────────┤
│  掌握度指標 (APR) │       能力軌跡板 (Trajectory)   │   當前複習策略    │
│     ╭───────╮     │  排列組合   ████████░░  65%    │  [策略: 弱點動態] │
│     │  72%  │     │  機率運算   ██████░░░░  48%    │  [狀態: 補救中]   │
│     ╰───────╯     │  統計分析   █████████░  88%    │                   │
├───────────────────┴────────────────────────────────┴───────────────────┤
│  題目作答卡片 (MathJax LaTeX 渲染)                                    │
│  袋中有 5 顆白球、3 顆紅球，今自袋中隨機取出 2 球，求兩球皆為白球之機率？   │
│  (A) 5/14      (B) 10/28      (C) 15/56      (D) 5/8                  │
├───────────────────────────────────┬────────────────────────────────────┤
│  草稿與作圖板 (Scratchpad)        │  AI 智慧助教即時引導               │
│  [筆寬] [橡皮擦] [Undo] [Clear]   │  💡 AI 導師提示：                  │
│  ┌──────────────────────────────┐ │  「先計算取 2 球的樣本空間總數     │
│  │                              │ │   C(8, 2)，再計算兩球皆為白球的    │
│  │   學生草稿計算與幾何作圖區   │ │   事件數 C(5, 2) 喔！」           │
│  │                              │ │                                    │
│  └──────────────────────────────┘ │                                    │
└───────────────────────────────────┴────────────────────────────────────┘
```

1. **APR 掌握度指標環 (Adaptive Proficiency Rate)**：
   - 即時計算並呈現當前學程／章節的綜合精熟百分比。
2. **能力軌跡板 (Trajectory Board)**：
   - 動態列出各個知識點長條圖進度與紅色門檻線（$65\%$ 合格標線），讓學生清楚了解自身長處與短板。
3. **策略與狀態徽章 (Strategy & Mode Tags)**：
   - 即時顯示當前處於 `main`（主線）、`remediation`（補救中）或 `returned`（返回主線）。
4. **題目卡片 (Question Surface)**：
   - MathJax 3 高品質數學排版。
   - 支援四選一單選、數值填充、多小題（Multipart）及向量符號作答。
5. **雙層草稿與手寫畫布 (Scratchpad)**：
   - **底圖層 (Reference Layer)**：唯讀顯示題目幾何圖形或動態三角圖形，換題時自動安全重設。
   - **筆跡層 (Drawing Layer)**：供學生自由手寫計算、畫線草稿，支援完整 Undo、Redo 與透明圖層合成。
6. **AI 助教引導面板 (AI Assistant Panel)**：
   - 在答錯時以溫和、啟發式語句引導解題盲點，而非直接揭示死板答案。

---

## 6. 技高 Runtime Contract 整合與品質保證

依據 [`docs/VOCATIONAL_PRACTICE_RUNTIME_CONTRACT.md`](file:///c:/Users/yehya/Documents/GitHub/Mathproject_tvet_mathB/docs/VOCATIONAL_PRACTICE_RUNTIME_CONTRACT.md)，自適應複習模式完整遵循技高實機執行合約：

1. **嚴格四選項單選契約 (Single-Choice Contract)**：
   - 單選題嚴格保持恰好 4 個選項（A、B、C、D）。
   - 正確答案必在 4 個選項內，並具備 3 個具備辨識度的數學誘答項（Distractors）。
   - 禁止前端使用截斷處理；伺服端保證洗牌後選項與標籤語意一致。
2. **語意代數等價判定 (Semantic Answer Grading)**：
   - 非純字串比對；支援分數約分等價、代數化簡等價、小數與百分比換算。
3. **向量與特殊符號輸入規範 (Vector Notation Input)**：
   - 鍵盤友善輸入：學生輸入 `BC`、`->BC`、`vec(BC)` 均自動正規化為有向線段向量 $\vec{BC}$，無須強迫學生手打 LaTeX。
4. **受限的 Session 狀態保護 (Bounded Session Contract)**：
   - 伺服器端精簡歷史題數紀錄（僅保留最少必要上下文），避免 Flask Client-side Cookie 膨脹（控制在 $3.3\,\text{KB}$ 安全範圍內）。

---

## 7. 系統程式碼對照表

| 功能模組 | 對應檔案路徑 | 主要責任說明 |
| :--- | :--- | :--- |
| **複習引擎核心** | [`core/adaptive_engine.py`](file:///c:/Users/yehya/Documents/GitHub/Mathproject_tvet_mathB/core/adaptive_engine.py) | 實現 `select_review_skill` 弱點排序、`recommend_question` 推薦總分、能力更新。 |
| **常數與權重** | [`core/adaptive_config.py`](file:///c:/Users/yehya/Documents/GitHub/Mathproject_tvet_mathB/core/adaptive_config.py) | 定義能力上限、時間權重因子 $T_{\text{factor}}$、RS 推薦維度權重。 |
| **練習路由入口** | [`core/routes/practice.py`](file:///c:/Users/yehya/Documents/GitHub/Mathproject_tvet_mathB/core/routes/practice.py) | `/adaptive_practice` 頁面分發、`/get_adaptive_question` 派題、`/check_answer` 批改。 |
| **狀態機運算** | [`core/adaptive/session_engine.py`](file:///c:/Users/yehya/Documents/GitHub/Mathproject_tvet_mathB/core/adaptive/session_engine.py) | 串接 PPO 路由策略、AKT 掌握度更新、執行補救降維判定。 |
| **前端練習畫面** | [`templates/adaptive_practice_v2.html`](file:///c:/Users/yehya/Documents/GitHub/Mathproject_tvet_mathB/templates/adaptive_practice_v2.html) | APR 環、軌跡板、MathJax 渲染、Scratchpad 草稿手寫互動介面。 |
| **執行時規範契約**| [`docs/VOCATIONAL_PRACTICE_RUNTIME_CONTRACT.md`](file:///c:/Users/yehya/Documents/GitHub/Mathproject_tvet_mathB/docs/VOCATIONAL_PRACTICE_RUNTIME_CONTRACT.md) | 技高選擇題、代數等價、作圖題、圖層分離之官方驗收標準。 |

---
