from flask import Flask, render_template
from models import db, SalaryGrade
from routes.api_routes import api_bp


def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///payroll.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    app.register_blueprint(api_bp)

    # 自動建表並寫入職級 1~3 預設資料
    with app.app_context():
        db.create_all()
        default_grades = [
            SalaryGrade(grade=1, base_salary=30000),
            SalaryGrade(grade=2, base_salary=40000),
            SalaryGrade(grade=3, base_salary=50000),
        ]
        for g in default_grades:
            if not SalaryGrade.query.get(g.grade):
                db.session.add(g)
        db.session.commit()

    # 前端頁面路由 (對應 UI 1.1 與 UI 1.2)
    @app.route('/')
    def index():
        return render_template('input.html')

    @app.route('/result')
    def result():
        return render_template('result.html')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)