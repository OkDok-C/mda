# 第三次報告｜薪資計算系統 MDA 實作與 Demo 交接說明

本專案已完成薪資計算系統之 **DB、AP、UI 三層架構開發與測試**，並彙整相關程式碼與測試截圖於專案資料夾中，供各組員依負責章節取用。

---

## 一、專案與素材資料夾結構對照

```text
mda/
├── readme.md                         # 本交接說明文件
├── app.py                            # Flask 主程式入口（含頁面路由與自動建表）
├── models.py                         # 【DB】4 張實體資料表 ORM Model（對應 3ONF）
├── init_db.py                        # 【DB】資料庫初始化與預設職級寫入腳本
├── instance/
│   └── payroll.db                    # 【DB】已建置完成之 SQLite 實體資料庫
├── routes/
│   └── api_routes.py                 # 【AP】API 路由層（/api/employees, /api/salaries/calculate）
├── controllers/
│   └── payroll_controller.py         # 【AP】請求接收、例外捕捉與 JSON 回應封裝層
├── services/
│   ├── employee_service.py           # 【AP】員工資料格式檢核與暫存邏輯
│   └── salary_service.py             # 【AP】月薪/時薪演算法分派、0.5% 基金扣除與單號產生
├── templates/
│   ├── input.html                    # 【UI】UI 1.1 員工資料輸入介面
│   └── result.html                   # 【UI】UI 1.2 薪資結算資訊介面
├── static/
│   ├── style.css                     # 【UI】介面樣式表
│   └── api.js                        # 【UI】Fetch API 串接與精煉行為狀態機控制
└── 可用資料、截圖/
    ├── test.json                     # API 測試用 JSON 範本
    ├── 組員 B DBeaver 截圖畫面/       # DBeaver ER 圖、資料表欄位結構（Properties）與資料驗證（Data）※主要供組員 C 使用
    ├── 組員 C sql/                   # schema.sql 建表 DDL 語法
    └── 組員 E post測試畫面/          # Thunder Client API 測試截圖（201 / 200 / 400）
```

---

## 二、本機啟動方式（若需重新執行或補截圖）

1. 安裝相依套件：
   ```bash
   pip install flask flask-sqlalchemy
   ```
2. 啟動 Flask 伺服器：
   ```bash
   python app.py
   ```
3. 開啟瀏覽器前往：`http://127.0.0.1:5000`

---

## 三、API 規格總覽（供組員 D 撰寫 OpenAPI 與組員 E 說明）

| 使用者操作 | API 功能說明 | 路由位址（Endpoint） | HTTP Method | 對應 AC 循序圖 |
| :--- | :--- | :--- | :---: | :---: |
| 送出員工資料 | 驗證員工編號、姓名與薪資參數格式，合法則寫入資料庫 | `/api/employees` | `POST` | 個案（一）訊息 2～8 |
| 計算薪資 | 依薪資類型計算月薪（含 0.5% 基金扣除）或時薪（預設 196 元/時），產生薪資單並回傳結果 | `/api/salaries/calculate` | `POST` | 個案（二）訊息 2～9 |

### 1. `POST /api/employees`
* **Request Body (JSON)**：
  ```json
  {
    "employee_id": "E00001",
    "name": "吳仁和",
    "salary_type": "月薪",
    "grade": 2,
    "work_hours": 0,
    "hourly_rate": 0
  }
  ```
* **Response `201 Created`（驗證通過）**：
  ```json
  {
    "status": "success",
    "message": "資料輸入成功",
    "data": {
      "employee_id": "E00001",
      "name": "吳仁和",
      "salary_type": "月薪",
      "grade": 2,
      "work_hours": 0,
      "hourly_rate": 0
    }
  }
  ```
* **Response `400 Bad Request`（驗證失敗）**：
  ```json
  {
    "status": "error",
    "message": "員工編號格式錯誤，須為 E00001～E99999"
  }
  ```

### 2. `POST /api/salaries/calculate`
* **Request Body (JSON)**：
  ```json
  {
    "employee_id": "E00001"
  }
  ```
* **Response `200 OK`（計算完成）**：
  ```json
  {
    "status": "success",
    "message": "薪資計算完成",
    "data": {
      "payroll_no": "2026120001",
      "employee_id": "E00001",
      "name": "吳仁和",
      "salary_type": "月薪",
      "settlement_month": "2026/12",
      "base_salary": 40000,
      "work_hours": 0,
      "gross_salary": 40000,
      "fund_deduction": 200,
      "net_salary": 39800
    }
  }
  ```

---

## 四、各組員領取素材與簡報製作指引

### 🔹 組員 B：Introduction ＋ Prototype Demo ＋ 結論
* **Introduction 開發平台與工具**：
  * **資料庫（DBMS）**：SQLite（透過 SQLAlchemy ORM 建置）
  * **後端（AP）**：Python Flask（Route / Controller / Service 三層架構）
  * **前端（UI）**：HTML5 + CSS3 + 原生 JavaScript（Fetch API + SessionStorage 跨頁傳值）
  * **輔助與測試工具**：生成式 AI（MDA 輔助轉換）、DBeaver（資料庫驗證）、Thunder Client（API 測試）
* **Prototype Demo**：
  * 嵌入完整操作 Demo 影片，並取用 UI 實際截圖，與第二次報告之「活動圖、使用個案說明、類別圖」做並排對照展示（涵蓋：錯誤資料驗證、月薪計算、返回清空、時薪計算）。
* **結論與整體評估**：彙整組員 C、E、F 計算之自動化程度數據，撰寫整體成果評估與反思。

### 🔹 組員 C：DB 轉換
* **取用檔案**：`可用資料、截圖/組員 C sql/`（內含 `schema.sql`）、`可用資料、截圖/組員 B DBeaver 截圖畫面/`（ER 圖、4 張資料表結構與寫入資料驗證）、根目錄 `models.py` 與 `init_db.py`。
* **轉換對應重點**：
  * 由 3ONF 最終類別圖過濾介面與控制類別，將 4 個永存實體類別轉為資料表：`employees`（員工資料）、`salary_grades`（薪資級距，預設職級 1=30,000 / 2=40,000 / 3=50,000）、`payroll_profiles`（計薪資料，與員工 1:1，時薪單價預設 196 元）、`salary_settlements`（薪資結算，與員工 1:0..*）。

### 🔹 組員 D：AP 轉換（一）
* **製作重點**：
  * 依第二次報告之 AC 循序圖與本文件「第三節 API 規格」，產出並除錯 **API 表格**（說明移除純前端 UI 顯示行為，僅保留觸發後端 CRUD 與運算之端點）。
  * 產出 **OpenAPI 規格文件（`.yaml` / `.json`）**（並同步提供給組員 F 放進 UI 轉換準備資料），製作 API 表格與 OpenAPI 一致性驗證對照表。

### 🔹 組員 E：AP 轉換（二）
* **取用檔案**：`app.py`、`routes/api_routes.py`、`controllers/payroll_controller.py`、`services/employee_service.py`、`services/salary_service.py`，以及 `可用資料、截圖/組員 E post測試畫面/`（201、200、400 測試截圖）。
* **邏輯與驗證重點**：
  * **員工資料驗證（`employee_service.py`）**：檢核員工編號 `E00001`～`E99999`、姓名 1～10 字非空白、月薪必選職級 `1～3`、時薪工時 `0～999`（未填單價預設帶入 `196`）。
  * **薪資與基金計算（`salary_service.py`）**：月薪依職級查表並扣除 `0.5%` 基金（`round(gross_salary * 0.005)`）；時薪為 `時薪單價 × 工作時數` 且基金為 `0`；自動生成 `YYYYMM0001` 流水單號寫入資料庫。

### 🔹 組員 F：UI 轉換 ＋ 全組簡報統整
* **取用檔案**：`templates/input.html`、`templates/result.html`、`static/style.css`、`static/api.js`，以及 UI 畫面截圖。
* **UI 與狀態機重點**：
  * 製作「介面藍圖 1.1 / 1.2 vs. 實際畫面」對照。
  * 說明精煉行為狀態機實作（`api.js`）：`[計算薪資]` 按鈕預設為 `Disable`（狀態 `No.1.1.1`），僅在按下 `[送出員工資料]` 且後端驗證通過回傳 `201` 後才轉為 `Enable`（狀態 `No.1.1.2`）；若使用者再次修改任何欄位，按鈕立即退回 `Disable`。
* **全組統整**：統一全組「自動化程度計算公式」、統一簡報排版風格，並核對 C、E、F 三張自動化表格加總與各章節欄位命名一致性。

---

## 五、自動化程度計算基準（供組員 C、E、F 參考）

* **建議統一公式**：`自動化程度 (%) = 轉出行數 / (轉出行數 + 人工修改或新增行數)`
* **各階段對應程式碼檔案**（可於 VS Code 開啟檔案確認精確行數）：
  * **DB 轉換（組員 C）**：`models.py`、`init_db.py`、`schema.sql`（主要為依第二次報告之職級金額 `30,000 / 40,000 / 50,000` 調整預設資料寫入）。
  * **AP 轉換（組員 E）**：`app.py`、`routes/api_routes.py`、`controllers/payroll_controller.py`、`services/employee_service.py`、`services/salary_service.py`（主要為補上時薪預設值 `196` 之判斷邏輯）。
  * **UI 轉換（組員 F）**：`templates/input.html`、`templates/result.html`、`static/style.css`、`static/api.js`（依介面藍圖與精煉狀態機圖一次生成，僅微調狀態提示與樣式細節）。