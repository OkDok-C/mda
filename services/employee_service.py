import re
from sqlalchemy.exc import SQLAlchemyError
from models import db, Employee, PayrollProfile, SalaryGrade


class EmployeeService:
    EMPLOYEE_ID_PATTERN = re.compile(
        r'^E(0000[1-9]|000[1-9]\d|00[1-9]\d{2}|0[1-9]\d{3}|[1-9]\d{4})$'
    )

    @classmethod
    def validate_and_save(cls, data: dict) -> dict:
        employee_id = str(data.get('employee_id', '')).strip()
        name = str(data.get('name', '')).strip()
        salary_type = str(data.get('salary_type', '')).strip()

        # 1. 基本格式檢查
        if not cls.EMPLOYEE_ID_PATTERN.match(employee_id):
            raise ValueError('員工編號格式錯誤，須為 E00001～E99999')

        if not (1 <= len(name) <= 10):
            raise ValueError('員工姓名不可為空白，且長度須為 1～10 字')

        if salary_type not in ('月薪', '時薪'):
            raise ValueError('薪資類型錯誤，僅支援「月薪」或「時薪」')

        # 2. 依薪資類型檢核參數並隔離互斥欄位
        if salary_type == '月薪':
            raw_grade = data.get('grade')
            if raw_grade is None or str(raw_grade).strip() == '':
                raise ValueError('月薪員工必須選擇職級（1～3）')
            try:
                grade = int(raw_grade)
            except (TypeError, ValueError):
                raise ValueError('職級格式錯誤，須為整數 1～3')

            if grade not in (1, 2, 3):
                raise ValueError('職級超出範圍，僅支援職級 1～3')

            # 確認外鍵對應的薪資級距存在於資料庫
            if not SalaryGrade.query.filter_by(grade=grade).first():
                raise ValueError(f'資料庫查無職級 {grade} 的薪資級距設定')

            work_hours = 0
            hourly_rate = 0
        else:
            grade = None
            raw_hours = data.get('work_hours')
            if raw_hours is None or str(raw_hours).strip() == '':
                raise ValueError('時薪員工必須輸入工作時數（0～999）')
            try:
                work_hours = int(raw_hours)
            except (TypeError, ValueError):
                raise ValueError('工作時數格式錯誤，須為整數')

            if not (0 <= work_hours <= 999):
                raise ValueError('工作時數須介於 0～999 之間')

            raw_rate = data.get('hourly_rate')
            if raw_rate is None or str(raw_rate).strip() in ('', '0'):
                hourly_rate = 196
            else:
                try:
                    hourly_rate = int(raw_rate)
                except (TypeError, ValueError):
                    raise ValueError('時薪單價格式錯誤，須為正整數')
                if hourly_rate <= 0:
                    raise ValueError('時薪單價須大於 0')

        # 3. 資料庫一致性防護：鎖定既有員工的姓名與薪資類型
        existing_emp = Employee.query.filter_by(employee_id=employee_id).first()
        if existing_emp:
            if existing_emp.name != name:
                raise ValueError(
                    f'員工編號 {employee_id} 已歸屬於「{existing_emp.name}」，不可覆寫為「{name}」'
                )
            if existing_emp.salary_type != salary_type:
                raise ValueError(
                    f'員工「{existing_emp.name}」（{employee_id}）已為{existing_emp.salary_type}員工，不可輸入為{salary_type}員工'
                )

        # 4. 防止同姓名以其他編號建立衝突的薪資類型（若實務上需允許同名同姓可刪除此段）
        same_name_emp = Employee.query.filter(
            Employee.name == name,
            Employee.employee_id != employee_id
        ).first()
        if same_name_emp and same_name_emp.salary_type != salary_type:
            raise ValueError(
                f'「{name}」已以編號 {same_name_emp.employee_id} 建檔為{same_name_emp.salary_type}員工，不可重複輸入為{salary_type}員工'
            )

        # 5. 安全寫入資料庫（發生異常時自動 rollback，避免資料庫鎖死或半成品寫入）
        try:
            if existing_emp:
                profile = PayrollProfile.query.filter_by(employee_id=employee_id).first()
                if profile:
                    profile.grade = grade
                    profile.work_hours = work_hours
                    profile.hourly_rate = hourly_rate
                else:
                    profile = PayrollProfile(
                        employee_id=employee_id,
                        grade=grade,
                        work_hours=work_hours,
                        hourly_rate=hourly_rate
                    )
                    db.session.add(profile)
                employee = existing_emp
            else:
                employee = Employee(
                    employee_id=employee_id,
                    name=name,
                    salary_type=salary_type
                )
                profile = PayrollProfile(
                    employee_id=employee_id,
                    grade=grade,
                    work_hours=work_hours,
                    hourly_rate=hourly_rate
                )
                db.session.add(employee)
                db.session.add(profile)

            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            raise ValueError('資料庫寫入失敗，已自動復原交易以保護資料完整性')

        return {
            'employee_id': employee.employee_id,
            'name': employee.name,
            'salary_type': employee.salary_type,
            'grade': profile.grade,
            'work_hours': profile.work_hours,
            'hourly_rate': profile.hourly_rate
        }