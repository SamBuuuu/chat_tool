import os
import uuid
from datetime import datetime
from flask import Blueprint, request
from werkzeug.utils import secure_filename
from config import Config
from utils.response import success, error
from utils.validators import validate_image_file

upload_bp = Blueprint('upload', __name__)


@upload_bp.route('/upload/image', methods=['POST'])
def upload_image():
    """上传图片"""
    if 'file' not in request.files:
        return error('没有文件')

    file = request.files['file']
    if file.filename == '':
        return error('未选择文件')

    # 验证文件
    valid, msg = validate_image_file(file)
    if not valid:
        return error(msg)

    # 生成安全的文件名
    ext = file.filename.rsplit('.', 1)[1].lower()
    date_str = datetime.now().strftime('%Y%m%d')
    filename = f"{date_str}_{uuid.uuid4().hex[:8]}.{ext}"

    # 按日期创建子目录
    upload_dir = os.path.join(Config.UPLOAD_FOLDER, date_str)
    os.makedirs(upload_dir, exist_ok=True)

    # 保存文件
    filepath = os.path.join(upload_dir, filename)
    file.save(filepath)

    # 返回访问URL
    image_url = f"/static/uploads/{date_str}/{filename}"

    return success({
        'url': image_url,
        'filename': filename
    }, '上传成功')
