from flask import jsonify


def success(data=None, message='success'):
    """成功响应"""
    response = {
        'code': 0,
        'message': message,
        'data': data
    }
    return jsonify(response)


def error(message='error', code=400, status_code=400):
    """错误响应"""
    response = {
        'code': code,
        'message': message,
        'data': None
    }
    return jsonify(response), status_code


def paginate(data, total, page, page_size):
    """分页响应"""
    return success({
        'list': data,
        'total': total,
        'page': page,
        'page_size': page_size,
        'total_pages': (total + page_size - 1) // page_size
    })
