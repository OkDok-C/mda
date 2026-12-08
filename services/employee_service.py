import re
from models import db, Employee, PayrollProfile, SalaryGrade

DEFAULT_HOURLY_RATE = 196


class EmployeeService:
    @staticmethod
    def validate_and_save(data: dict) -> dict:
        employee_id = str(data.get('employee_id', '')).strip()
        name = str(data.get('name', '')).strip()
        salary_type = str(data.get('salary_type', '')).strip()

        # 1. 驗證員工編號 (E00001 ~ E99999)
        if not re.match(r'^E\d{5}$', employee_id) or employee_id == 'E00000':
            raise ValueError('員工編號格式錯誤，須為 E00001～E99999')

        # 2. 驗證員工姓名 (1~10 字且不可空白)
        if not name or len(name) > 10:
            raise ValueError('員工姓名不可空白，且長度不可超過 10 字')

        # 3. 驗證薪資類型與對應計薪參數
        if salary_type == '月薪':
            try:
                grade = int(data.get('grade'))
            except (TypeError, ValueError):
                raise ValueError('月薪員工必須選擇有效的職級（1～3）')

            if grade not in (1, 2, 3) or not SalaryGrade.query.get(grade):
                raise ValueError('職級超出範圍，僅支援 1、2、3 級')

            work_hours = 0
            hourly_rate = 0

        elif salary_type == '時薪':
            try:
                work_hours = int(data.get('work_hours'))
            except (TypeError, ValueError):
                raise ValueError('時薪員工必須輸入工作時數（0～999）')

            if work_hours < 0 or work_hours > 999:
                raise ValueError('工作時數超出範圍，須介於 0～999 之間')

            # 時薪單價預設 196，若有傳入自訂正整數亦可支援
            raw_rate = data.get('hourly_rate')
            if raw_rate in (None, '', 0):
                hourly_rate = DEFAULT_HOURLY_RATE
            else:
                try:
                    hourly_rate = int(raw_rate)
                    if hourly_rate <= 0:
                        raise ValueError
                except ValueError:
                    raise ValueError('時薪單價須為正整數')

            grade = None

        else:
            raise ValueError('未支援的薪資類型，僅接受「月薪」或「時薪」')

        # 4. 寫入或更新 employees 與 payroll_profiles (1:1)
        employee = Employee.query.get(employee_id)
        if not employee:
            employee = Employee(
                employee_id=employee_id,
                name=name,
                salary_type=salary_type
            )
            db.session.add(employee)
        else:
            employee.name = name
            employee.salary_type = salary_type

        if not employee.profile:
            profile = PayrollProfile(
                employee_id=employee_id,
                grade=grade,
                work_hours=work_hours,
                hourly_rate=hourly_rate
            )
            db.session.add(profile)
        else:
            employee.profile.grade = grade
            employee.profile.work_hours = work_hours
            employee.profile.hourly_rate = hourly_rate

        db.session.commit()

        return {
            'employee_id': employee.employee_id,
            'name': employee.name,
            'salary_type': employee.salary_type,
            'grade': employee.profile.grade,
            'work_hours': employee.profile.work_hours,
            'hourly_rate': employee.profile.hourly_rate
        }