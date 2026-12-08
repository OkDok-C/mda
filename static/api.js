document.addEventListener("DOMContentLoaded", () => {
    const employeeForm = document.getElementById("employee-form");
    const resultCard = document.getElementById("result-card");
  
    // ==========================================
    // 頁面 1：UI 1.1 員工資料輸入介面
    // ==========================================
    if (employeeForm) {
      const empIdInput = document.getElementById("employee_id");
      const nameInput = document.getElementById("name");
      const salaryTypeSelect = document.getElementById("salary_type");
      const gradeSelect = document.getElementById("grade");
      const workHoursInput = document.getElementById("work_hours");
      const statusBox = document.getElementById("status-box");
      const btnSubmit = document.getElementById("btn-submit");
      const btnCalculate = document.getElementById("btn-calculate");
  
      // 狀態機變數：僅當資料合法送出後才為 true (No.1.1.2)
      let isValidated = false;
      let validatedEmployeeId = "";
  
      // 依薪資類型切換「職級」與「工作時數」啟用狀態
      function updateParameterFields() {
        const type = salaryTypeSelect.value;
        if (type === "月薪") {
          gradeSelect.disabled = false;
          workHoursInput.disabled = true;
          workHoursInput.value = "";
        } else {
          gradeSelect.disabled = true;
          gradeSelect.value = "";
          workHoursInput.disabled = false;
        }
      }
  
      // 狀態機轉換：一旦修改任何欄位，立即退回 No.1.1.1 (計算薪資 Disable)
      function resetToDisabledState() {
        isValidated = false;
        validatedEmployeeId = "";
        btnCalculate.disabled = true;
        statusBox.className = "status-box hidden";
        statusBox.textContent = "";
      }
  
      function showStatus(type, message) {
        statusBox.textContent = message;
        statusBox.className = `status-box ${type}`;
      }
  
      // 初始化欄位狀態
      updateParameterFields();
  
      salaryTypeSelect.addEventListener("change", () => {
        updateParameterFields();
        resetToDisabledState();
      });
  
      [empIdInput, nameInput, gradeSelect, workHoursInput].forEach((el) => {
        el.addEventListener("input", resetToDisabledState);
        el.addEventListener("change", resetToDisabledState);
      });
  
      // 事件 1：[click] 送出員工資料 -> POST /api/employees
      btnSubmit.addEventListener("click", async () => {
        const salaryType = salaryTypeSelect.value;
        const payload = {
          employee_id: empIdInput.value.trim(),
          name: nameInput.value.trim(),
          salary_type: salaryType,
          grade: salaryType === "月薪" ? gradeSelect.value : null,
          work_hours: salaryType === "時薪" ? workHoursInput.value : 0,
          hourly_rate: salaryType === "時薪" ? 196 : 0,
        };
  
        try {
          const response = await fetch("/api/employees", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });
          const result = await response.json();
  
          if (response.ok) {
            // [資料合法] -> 轉移至 No.1.1.2 計算薪資 Enable
            isValidated = true;
            validatedEmployeeId = result.data.employee_id;
            showStatus("success", result.message || "資料輸入成功");
            btnCalculate.disabled = false;
          } else {
            // [資料不合法] -> 維持 No.1.1.1 計算薪資 Disable
            isValidated = false;
            validatedEmployeeId = "";
            showStatus("error", result.message || "資料格式不合法，請重新輸入");
            btnCalculate.disabled = true;
          }
        } catch (err) {
          isValidated = false;
          showStatus("error", "無法連線至後端伺服器，請確認 Flask 已啟動");
          btnCalculate.disabled = true;
        }
      });
  
      // 事件 2：[click] 計算薪資 -> POST /api/salaries/calculate 並跳轉至 UI 1.2
      btnCalculate.addEventListener("click", async () => {
        if (!isValidated || !validatedEmployeeId) return;
  
        try {
          const response = await fetch("/api/salaries/calculate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ employee_id: validatedEmployeeId }),
          });
          const result = await response.json();
  
          if (response.ok) {
            sessionStorage.setItem("payrollResult", JSON.stringify(result.data));
            window.location.href = "/result";
          } else {
            showStatus("error", result.message || "薪資計算失敗");
          }
        } catch (err) {
          showStatus("error", "薪資計算請求失敗，請稍後再試");
        }
      });
    }
  
    // ==========================================
    // 頁面 2：UI 1.2 薪資結算資訊介面
    // ==========================================
    if (resultCard) {
      const raw = sessionStorage.getItem("payrollResult");
      if (!raw) {
        window.location.href = "/";
        return;
      }
  
      const data = JSON.parse(raw);
      document.getElementById("res-name").value = data.name;
      document.getElementById("res-gross").value = Number(data.gross_salary).toLocaleString("en-US");
      document.getElementById("res-fund").value = Number(data.fund_deduction).toLocaleString("en-US");
      document.getElementById("res-net").value = Number(data.net_salary).toLocaleString("en-US");
  
      // 事件 3：[click] 返回 -> 清空暫存並回到 UI 1.1
      document.getElementById("btn-back").addEventListener("click", () => {
        sessionStorage.removeItem("payrollResult");
        window.location.href = "/";
      });
    }
  });