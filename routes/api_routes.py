from flask import Blueprint
from controllers.payroll_controller import PayrollController

api_bp = Blueprint('api', __name__, url_prefix='/api')

# 對應 AC 循序圖(1)：驗證並暫存員工資料
api_bp.add_url_rule(
    '/employees',
    view_func=PayrollController.create_or_update_employee,
    methods=['POST']
)

# 對應 AC 循序圖(2)：計算員工薪資與基金扣除
api_bp.add_url_rule(
    '/salaries/calculate',
    view_func=PayrollController.calculate_salary,
    methods=['POST']
)