from flask import Flask
from models import db, SalaryGrade

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///payroll.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    db.create_all()

    # 寫入預設薪資級距（若尚未存在）
    default_grades = [
        SalaryGrade(grade=1, base_salary=30000),
        SalaryGrade(grade=2, base_salary=40000),  # 對應報告範例：吳仁和 40,000
        SalaryGrade(grade=3, base_salary=50000),
    ]
    for g in default_grades:
        if not SalaryGrade.query.get(g.grade):
            db.session.add(g)

    db.session.commit()
    print("資料庫 payroll.db 與預設薪資級距建置完成！")