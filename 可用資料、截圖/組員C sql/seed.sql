-- 啟用 SQLite 外鍵約束檢查
PRAGMA foreign_keys = ON;

-- 1. 確保薪資級距存在
INSERT OR IGNORE INTO salary_grades (grade, base_salary) VALUES
(1, 30000),
(2, 40000),
(3, 50000);

-- 2. 新增測試員工 (涵蓋月薪與時薪)
INSERT OR IGNORE INTO employees (employee_id, name, salary_type) VALUES
('E00001', '王小明', '月薪'),
('E00002', '林小華', '月薪'),
('E00003', '陳大文', '月薪'),
('E00004', '張美玲', '時薪'),
('E00005', '李志明', '時薪');

-- 3. 新增計薪資料 (月薪: grade有值, hourly_rate=0 / 時薪: grade=NULL, hourly_rate=196)
INSERT OR IGNORE INTO payroll_profiles (employee_id, grade, work_hours, hourly_rate) VALUES
('E00001', 1, 0, 0),
('E00002', 2, 0, 0),
('E00003', 3, 0, 0),
('E00004', NULL, 120, 196),
('E00005', NULL, 80, 196);

-- 4. 新增薪資結算紀錄 (範例以 2026/11 為主，假設基金扣除為應發總額之 5%)
INSERT OR IGNORE INTO salary_settlements (
    payroll_no, employee_id, settlement_month, gross_salary, fund_deduction, net_salary
) VALUES
('2026110001', 'E00001', '2026/11', 30000, 1500, 28500),
('2026110002', 'E00002', '2026/11', 40000, 2000, 38000),
('2026110003', 'E00004', '2026/11', 23520, 1176, 22344);