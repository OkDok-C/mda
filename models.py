from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine

db = SQLAlchemy()

class SalaryGrade(db.Model):
    """薪資級距（3ONF 抽出之邏輯屬性類別）"""
    __tablename__ = 'salary_grades'

    grade = db.Column(db.Integer, primary_key=True)          # 職級: 1, 2, 3
    base_salary = db.Column(db.Integer, nullable=False)      # 基礎薪資

    profiles = db.relationship('PayrollProfile', backref='salary_grade', lazy=True)


class Employee(db.Model):
    """員工資料"""
    __tablename__ = 'employees'

    employee_id = db.Column(db.String(6), primary_key=True)  # E00001-E99999
    name = db.Column(db.String(10), nullable=False)          # 員工姓名
    salary_type = db.Column(db.String(10), nullable=False)   # 月薪 / 時薪

    # 1:1 關聯至計薪資料
    profile = db.relationship('PayrollProfile', backref='employee', uselist=False, cascade='all, delete-orphan')
    # 1:0..* 關聯至薪資結算
    settlements = db.relationship('SalarySettlement', backref='employee', lazy=True, cascade='all, delete-orphan')


class PayrollProfile(db.Model):
    """計薪資料（2ONF 分離之計薪參數類別）"""
    __tablename__ = 'payroll_profiles'

    employee_id = db.Column(db.String(6), db.ForeignKey('employees.employee_id'), primary_key=True)
    grade = db.Column(db.Integer, db.ForeignKey('salary_grades.grade'), nullable=True)  # 月薪用，時薪為 NULL
    work_hours = db.Column(db.Integer, nullable=False, default=0)                       # 工作時數 (0~999)
    hourly_rate = db.Column(db.Integer, nullable=False, default=0)                      # 時薪基礎薪資


class SalarySettlement(db.Model):
    """薪資結算"""
    __tablename__ = 'salary_settlements'

    payroll_no = db.Column(db.String(10), primary_key=True)                             # 薪資單號 YYYYMM0001
    employee_id = db.Column(db.String(6), db.ForeignKey('employees.employee_id'), nullable=False)
    settlement_month = db.Column(db.String(7), nullable=False)                          # 結算月份 YYYY/MM
    gross_salary = db.Column(db.Integer, nullable=False)                                # 應發總額
    fund_deduction = db.Column(db.Integer, nullable=False)                              # /扣除基金金額
    net_salary = db.Column(db.Integer, nullable=False)                                  # /實發薪資
    from sqlalchemy import event
from sqlalchemy.engine import Engine

@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()