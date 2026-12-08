from datetime import datetime
from models import db, Employee, SalarySettlement


class SalaryService:
    FUND_RATE = 0.005  # 月薪基金扣除比率 0.5%

    @staticmethod
    def _generate_payroll_no(ym_compact: str) -> str:
        """產生 YYYYMM0001 ~ YYYYMM9999 流水號"""
        prefix = ym_compact
        last_record = (
            SalarySettlement.query
            .filter(SalarySettlement.payroll_no.like(f'{prefix}%'))
            .order_by(SalarySettlement.payroll_no.desc())
            .first()
        )
        next_seq = int(last_record.payroll_no[-4:]) + 1 if last_record else 1
        return f'{prefix}{next_seq:04d}'

    @classmethod
    def calculate_and_save(cls, employee_id: str) -> dict:
        employee_id = str(employee_id or '').strip()
        employee = Employee.query.get(employee_id)

        if not employee or not employee.profile:
            raise LookupError(f'查無員工編號 {employee_id}，請先完成員工資料輸入')

        profile = employee.profile

        # 依薪資類型選取計算演算法
        if employee.salary_type == '月薪':
            base_salary = profile.salary_grade.base_salary
            gross_salary = base_salary
            fund_deduction = int(round(gross_salary * cls.FUND_RATE))
            net_salary = gross_salary - fund_deduction
        else:  # 時薪
            base_salary = profile.hourly_rate
            gross_salary = profile.hourly_rate * profile.work_hours
            fund_deduction = 0
            net_salary = gross_salary

        now = datetime.now()
        settlement_month = now.strftime('%Y/%m')
        payroll_no = cls._generate_payroll_no(now.strftime('%Y%m'))

        settlement = SalarySettlement(
            payroll_no=payroll_no,
            employee_id=employee.employee_id,
            settlement_month=settlement_month,
            gross_salary=gross_salary,
            fund_deduction=fund_deduction,
            net_salary=net_salary
        )
        db.session.add(settlement)
        db.session.commit()

        return {
            'payroll_no': settlement.payroll_no,
            'employee_id': employee.employee_id,
            'name': employee.name,
            'salary_type': employee.salary_type,
            'settlement_month': settlement.settlement_month,
            'base_salary': base_salary,
            'work_hours': profile.work_hours,
            'gross_salary': settlement.gross_salary,
            'fund_deduction': settlement.fund_deduction,
            'net_salary': settlement.net_salary
        }