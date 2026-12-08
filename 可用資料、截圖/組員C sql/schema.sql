-- 1. 薪資級距表 (3ONF 抽出之邏輯屬性)
CREATE TABLE IF NOT EXISTS salary_grades (
    grade INT PRIMARY KEY,                -- 職級: 1, 2, 3
    base_salary INT NOT NULL              -- 月薪基礎薪資
);

-- 2. 員工資料表
CREATE TABLE IF NOT EXISTS employees (
    employee_id CHAR(6) PRIMARY KEY,      -- 員工編號: E00001-E99999
    name VARCHAR(10) NOT NULL,            -- 員工姓名
    salary_type VARCHAR(10) NOT NULL      -- 薪資類型: 月薪 / 時薪
);

-- 3. 計薪資料表 (2ONF 分離之計薪參數，與員工資料 1:1)
CREATE TABLE IF NOT EXISTS payroll_profiles (
    employee_id CHAR(6) PRIMARY KEY,      -- 同時為 PK 與 FK (1:1)
    grade INT NULL,                       -- 職級 (月薪用，時薪為 NULL)
    work_hours INT NOT NULL DEFAULT 0,    -- 工作時數 (0~999)
    hourly_rate INT NOT NULL DEFAULT 0,   -- 時薪基礎薪資 (時薪預設 196，月薪為 0)
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE,
    FOREIGN KEY (grade) REFERENCES salary_grades(grade) ON DELETE SET NULL
);

-- 4. 薪資結算表 (與員工資料 1:0..*)
CREATE TABLE IF NOT EXISTS salary_settlements (
    payroll_no CHAR(10) PRIMARY KEY,      -- 薪資單號: YYYYMM0001
    employee_id CHAR(6) NOT NULL,         -- 關聯員工編號
    settlement_month CHAR(7) NOT NULL,    -- 結算月份: YYYY/MM
    gross_salary INT NOT NULL,            -- 應發總額
    fund_deduction INT NOT NULL,          -- /扣除基金金額 (衍生屬性)
    net_salary INT NOT NULL,              -- /實發薪資 (衍生屬性)
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE
);

-- 預先寫入職級 1~3 預設薪資（職級 2 對應報告範例 40,000）
INSERT OR IGNORE INTO salary_grades (grade, base_salary) VALUES
(1, 30000),
(2, 40000),
(3, 50000);