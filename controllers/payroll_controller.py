from flask import request, jsonify
from services.employee_service import EmployeeService
from services.salary_service import SalaryService


class PayrollController:
    @staticmethod
    def create_or_update_employee():
        data = request.get_json(silent=True) or {}
        try:
            result = EmployeeService.validate_and_save(data)
            return jsonify({
                'status': 'success',
                'message': '資料輸入成功',
                'data': result
            }), 201
        except ValueError as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 400

    @staticmethod
    def calculate_salary():
        data = request.get_json(silent=True) or {}
        employee_id = data.get('employee_id')
        try:
            result = SalaryService.calculate_and_save(employee_id)
            return jsonify({
                'status': 'success',
                'message': '薪資計算完成',
                'data': result
            }), 200
        except LookupError as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 404
        except ValueError as e:
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 400