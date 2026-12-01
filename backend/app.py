# backend/app.py

from flask import Flask, jsonify, request
import mysql.connector
from mysql.connector import pooling
import json
from datetime import datetime, date, time, timedelta

# --------------------------------------------------------------------------
# 1. 数据库连接配置 (请修改 YOUR_... 部分!)
# --------------------------------------------------------------------------
DB_CONFIG = {
    'host': '127.0.0.1',             
    'user': 'root',    # <-- 替换为您的 MySQL 用户名 (e.g., root)
    'password': 'dxl20050825',# <-- 替换为您的 MySQL 密码
    'database': 'visitor_management_system' # 我们创建的数据库名称
}

# 建立数据库连接池 (推荐最佳实践)
try:
    db_pool = mysql.connector.pooling.MySQLConnectionPool(
        pool_name="db_pool_vms",
        pool_size=5, # 连接池大小
        **DB_CONFIG
    )
    print("Database connection pool initialized successfully.")
except mysql.connector.Error as err:
    print(f"Error initializing connection pool: {err}")
    # 注意：连接失败时，服务器仍然启动，但 API 无法工作

# 定义一个获取连接的辅助函数
def get_db_connection():
    """从连接池获取一个数据库连接"""
    try:
        conn = db_pool.get_connection()
        return conn
    except mysql.connector.Error as err:
        print(f"Error getting connection from pool: {err}")
        return None

app = Flask(__name__)

@app.route('/', methods=['GET'])
def home():
    """ 测试数据库连接并返回欢迎信息 """
    conn = get_db_connection()
    
    if conn:
        # 如果成功获取连接，立即关闭并释放回连接池
        conn.close() 
        return jsonify({
            "status": "success",
            "message": "Backend API is running and connected to the database successfully!"
        })
    else:
        # 如果获取连接失败
        return jsonify({
            "status": "error",
            "message": "Backend API is running, but FAILED to connect to the database. Check your DB_CONFIG."
        }), 500 # 返回 HTTP 500 错误

@app.route('/api/user/login', methods=['POST'])
def user_login():
    """ 处理普通访客的登录请求（使用电话号码和密码） """
    # 1. 数据校验 (Data Validation)
    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    phone_number = data.get('phone_number')
    password = data.get('password') # 客户端提交的密码
    
    if not phone_number or not password:
        return jsonify({"status": "error", "message": "Missing phone number or password."}), 400

    # 2. 数据库操作 (Database Interaction)
    conn = get_db_connection()
    if not conn:
        return jsonify({"status": "error", "message": "Database connection failed."}), 500

    # SQL: 查找匹配的电话号码，并获取存储的密码哈希和用户 ID
    sql = "SELECT User_ID, User_Name, Password_Hash FROM Users WHERE Phone_Number = %s"
    
    # 使用 dictionary=True，使结果以字典形式返回，而不是元组
    cursor = conn.cursor(dictionary=True) 
    
    try:
        # 执行查询，Python 会自动将 phone_number 插入到 %s 中，防止 SQL 注入
        cursor.execute(sql, (phone_number,))
        user_record = cursor.fetchone() 
        
        if user_record:
            # 简化验证：在您的项目演示中，我们用明文对比 (Password == Password_Hash)
            # 实际项目中，这里应是哈希验证
            if password == user_record['Password_Hash']:
                # 登录成功
                return jsonify({
                    "status": "success",
                    "user_id": user_record['User_ID'],
                    "name": user_record['User_Name'],
                    "role": "user",
                    "message": "User login successful."
                })
            else:
                # 密码不匹配
                return jsonify({"status": "error", "message": "Invalid phone number or password."}), 401
        else:
            # 电话号码不存在
            return jsonify({"status": "error", "message": "Your phone number has not been registered yet."}), 401

    except mysql.connector.Error as err:
        print(f"Database error during user login: {err}")
        return jsonify({"status": "error", "message": "Internal server error during login."}), 500
    
    finally:
        # 无论成功失败，都关闭游标和连接，释放资源
        cursor.close()
        conn.close()

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    """ 处理管理员的登录请求（使用 Account_Name 和密码） """
    
    # 1. 数据校验
    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    account_name = data.get('account_name') # 管理员使用 Account_Name 登录
    password = data.get('password') 
    
    if not account_name or not password:
        return jsonify({"status": "error", "message": "Missing account name or password."}), 400

    # 2. 数据库操作
    conn = get_db_connection()
    if not conn:
        return jsonify({"status": "error", "message": "Database connection failed."}), 500

    # SQL: 从 Administrators 表中查找匹配的记录
    sql = "SELECT Admin_ID, Account_Name, Name, Password_Hash, Email FROM Administrators WHERE Account_Name = %s"
    
    cursor = conn.cursor(dictionary=True) 
    
    try:
        # 使用占位符安全地执行查询
        cursor.execute(sql, (account_name,))
        admin_record = cursor.fetchone() 
        
        if admin_record:
            # 简化验证：密码对比 (Password == Password_Hash)
            if password == admin_record['Password_Hash']:
                # 登录成功
                return jsonify({
                    "status": "success",
                    "admin_id": admin_record['Admin_ID'],
                    "account_name": admin_record['Account_Name'],
                    "name": admin_record['Name'],
                    "email": admin_record['Email'],
                    "role": "administrator",
                    "message": "Administrator login successful."
                })
            else:
                # 密码不匹配
                return jsonify({"status": "error", "message": "Invalid account name or password."}), 401
        else:
            # 账号不存在
            return jsonify({"status": "error", "message": "Your account has not been regristered yet."}), 401

    except mysql.connector.Error as err:
        print(f"Database error during admin login: {err}")
        return jsonify({"status": "error", "message": "Internal server error during login."}), 500
    
    finally:
        cursor.close()
        conn.close()

@app.route('/api/user/register', methods=['POST'])
def user_register():
    """ 处理新访客的注册请求（创建 Users 表记录） """
    
    # 1. 数据校验 (Data Validation)
    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    # 必需字段：姓名、电话号码、密码
    name = data.get('name')
    phone_number = data.get('phone_number')
    password = data.get('password') # 客户端提交的密码
    affiliation = data.get('affiliation', None) # 可选字段，如果没有则为 None

    # 检查必需字段是否缺失
    if not all([name, phone_number, password]):
        return jsonify({"status": "error", "message": "Missing required name, phone_number, or password."}), 400

    # 2. 数据库操作
    conn = get_db_connection()
    if not conn:
        return jsonify({"status": "error", "message": "Database connection failed."}), 500

    
    sql_check = "SELECT User_ID FROM Users WHERE Phone_Number = %s"
    cursor = conn.cursor() 
    '''
    try:
        cursor.execute(sql_check, (phone_number,))
        if cursor.fetchone():
            # ** 手机号已注册，返回提示用户登录 **
            return jsonify({
                "status": "warning", 
                "message": "The phone number is already registered. Please proceed to login."
            }), 409 
    except mysql.connector.Error as err:
        print(f"Database error during phone number check: {err}")
        return jsonify({"status": "error", "message": "Internal server error during check."}), 500
    # SQL: 插入新用户记录到 Users 表
    # 字段 Registration_Date 会自动使用 DEFAULT CURRENT_TIMESTAMP 填充
    '''
    
    sql = """
        INSERT INTO Users (User_Name, Phone_Number, Affiliation, Password_Hash)
        VALUES (%s, %s, %s, %s)
    """

    try:
        cursor.execute(sql, (name, phone_number, affiliation, password))
        conn.commit() # 提交事务，使更改生效
        
        # 注册成功后，获取新创建的 User_ID
        new_user_id = cursor.lastrowid
        
        #print(new_user_id)

        return jsonify({
            "status": "success",
            "user_id": new_user_id,
            "message": "User registration successful. Please log in."
        }), 201 # HTTP 201 Created 响应码

    except mysql.connector.IntegrityError as err:
        # IntegrityError 通常是由于 UNIQUE 约束冲突导致的，这里最可能是 Phone_Number 重复
        if 'Duplicate entry' in str(err):
            return jsonify({"status": "error", "message": "Phone number already exists. Please log in or use a different number."}), 409 # HTTP 409 Conflict
        else:
            raise err # 抛出其他完整性错误
    
    except mysql.connector.Error as err:
        print(f"Database error during user registration: {err}")
        conn.rollback() # 如果出错，回滚事务
        return jsonify({"status": "error", "message": "Internal server error during registration."}), 500
        
    finally:
        cursor.close()
        conn.close()

@app.route('/api/reservation/submit', methods=['POST'])
def submit_reservation():
    """ 访客提交新的访问预约请求 """
    
    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    
    # 必需字段校验
    user_id = data.get('user_id')
    scheduled_date = data.get('scheduled_date')
    scheduled_time = data.get('scheduled_time')
    location = data.get('location')
    purpose = data.get('purpose')

    if not all([user_id, scheduled_date, scheduled_time, location, purpose]):
        return jsonify({"status": "error", "message": "Missing required fields."}), 400

    conn = None
    cursor = None
    
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

        cursor = conn.cursor() 
        
        # 插入新的预约记录
        # Reservation_ID 是自增的，Status 默认设置为 'Pending'
        sql = """
            INSERT INTO Reservations 
            (User_ID, Scheduled_Date, Scheduled_Time, Location, Purpose, Status)
            VALUES (%s, %s, %s, %s, %s, 'Pending')
        """
        params = (user_id, scheduled_date, scheduled_time, location, purpose)
        cursor.execute(sql, params)
        conn.commit()
        
        # 获取新插入的预约 ID
        new_reservation_id = cursor.lastrowid

        return jsonify({
            "status": "success",
            "message": "Reservation submitted successfully. Awaiting admin approval.",
            "reservation_id": new_reservation_id
        }), 201 # HTTP 201 Created

    except Exception as e:
        print(f"!!! UNEXPECTED ERROR in submit_reservation: {type(e).__name__}: {e}")
        conn.rollback()
        return jsonify({"status": "error", "message": "Internal server error during reservation submission."}), 500
    
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

@app.route('/api/user/reservations/<user_id>', methods=['GET'])
def view_my_reservations(user_id):
    """ 获取特定访客的所有预约记录 """

    conn = None
    cursor = None
    
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

        # 使用 dictionary=True 游标，让结果集以字典形式返回，方便转为 JSON
        cursor = conn.cursor(dictionary=True) 

        # SQL: 按提交时间倒序排列，显示最新记录
        sql = """
            SELECT Reservation_ID, Scheduled_Date, Scheduled_Time, Location, Purpose, Status, Submission_Date
            FROM Reservations
            WHERE User_ID = %s
            ORDER BY Submission_Date DESC
        """
        
        cursor.execute(sql, (user_id,))
        reservations = cursor.fetchall()
        
        for res in reservations:
            for key, value in res.items():
                if value is None:
                    continue
                    
                # 处理 date 对象
                if isinstance(value, type(datetime.now().date())):
                    res[key] = value.isoformat()
                
                # 处理 time 对象
                elif isinstance(value, type(datetime.now().time())):
                    res[key] = str(value)
                
                # 处理 datetime 对象
                elif isinstance(value, datetime):
                    res[key] = value.isoformat()
                
                # 处理 timedelta 对象 - 这是新增的部分
                elif isinstance(value, type(datetime.now() - datetime.now())):
                    # 将 timedelta 转换为总秒数，或者你可以选择其他表示方式
                    res[key] = str(value)  # 或者 value.total_seconds()
            
        return jsonify({
            "status": "success",
            "reservations": reservations
        }), 200

    except Exception as e:
        print(f"!!! UNEXPECTED ERROR in view_my_reservations: {type(e).__name__}: {e}")
        return jsonify({"status": "error", "message": "Internal server error during reservation retrieval."}), 500
    
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

@app.route('/api/reservation/modify', methods=['POST'])
def modify_reservation():
    """ 允许用户修改预约信息，不进行任何 ID 存在性或归属权验证 """
    
    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    
    # 必需字段
    reservation_id = data.get('reservation_id')
    # user_id = data.get('user_id')  <-- User_ID 仅用于客户端逻辑，后端忽略
    scheduled_date = data.get('scheduled_date')
    scheduled_time = data.get('scheduled_time')
    location = data.get('location')
    purpose = data.get('purpose')

    if not all([reservation_id, scheduled_date, scheduled_time, location, purpose]):
        return jsonify({"status": "error", "message": "Missing required fields for modification."}), 400

    conn = None
    cursor = None
    
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

        cursor = conn.cursor() 

        # 1. 查询当前状态和时间 (仅通过 ID)
        # 必须查询状态来判断是否需要重置为 Pending
        sql_check = "SELECT Status FROM Reservations WHERE Reservation_ID = %s"
        cursor.execute(sql_check, (reservation_id,))
        result = cursor.fetchone()

        if not result:
            # ID 不存在，直接返回失败（这是唯一的数据库检查）
            return jsonify({"status": "error", "message": "Modification failed. Reservation ID not found."}), 404
        
        current_status = result[0]
        
        # 2. 业务逻辑：验证新预约时间是否在当前时间之后
        try:
            time_part = scheduled_time
            # 只有当时间是 HH:MM 格式（5个字符）时，才在末尾添加 :00
            if len(time_part) == 5:
                time_part += ':00'
            scheduled_datetime_str = f"{scheduled_date} {time_part}"
            scheduled_datetime = datetime.strptime(scheduled_datetime_str, "%Y-%m-%d %H:%M:%S")
        except ValueError:
             return jsonify({"status": "error", "message": "Invalid date or time format. Use YYYY-MM-DD and HH:MM:SS."}), 400
             
        if scheduled_datetime <= datetime.now():
            return jsonify({"status": "error", "message": "Modification failed. Scheduled time must be in the future."}), 403

        # 3. 构造 UPDATE 语句
        update_fields = [
            "Scheduled_Date = %s",
            "Scheduled_Time = %s",
            "Location = %s",
            "Purpose = %s"
        ]
        update_params = [scheduled_date, scheduled_time, location, purpose]
        status_message = "Status remains unchanged."

        # 4. 核心业务逻辑：如果状态不是 Pending，则重置
        if current_status != 'Pending':
            update_fields.append("Status = 'Pending'")
            update_fields.append("Decision_Date = NULL")
            update_fields.append("Admin_Decision_ID = NULL")
            status_message = f"Original status was '{current_status}', reset to Pending for re-review."

        sql_update = f"""
            UPDATE Reservations
            SET {', '.join(update_fields)}
            WHERE Reservation_ID = %s
        """
        
        final_params = update_params + [reservation_id] 

        cursor.execute(sql_update, final_params)
        conn.commit()

        # 5. 检查更新结果
        if cursor.rowcount == 0:
            return jsonify({"status": "warning", "message": "Modification received, but no changes were made (data may be identical)."}), 200

        return jsonify({
            "status": "success",
            "message": f"Reservation ID {reservation_id} modified successfully. {status_message}",
            "new_status": 'Pending' if current_status != 'Pending' else current_status
        }), 200

    except Exception as e:
        print(f"!!! CRITICAL ERROR in modify_reservation: {type(e).__name__}: {e}")
        conn.rollback()
        return jsonify({"status": "error", "message": "Internal server error during modification."}), 500
    
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

@app.route('/api/reservation/delete', methods=['POST'])
def delete_reservation():
    """ 访客删除自己的预约请求 """
    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    reservation_id = data.get('reservation_id')
    user_id = data.get('user_id') # 用于安全校验：确保用户只能删除自己的预约

    if not all([reservation_id, user_id]):
        return jsonify({"status": "error", "message": "Missing required fields (reservation_id, user_id)."}), 400

    conn = None
    cursor = None
    
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

        cursor = conn.cursor() 
        
        # 1. 尝试删除记录，并限制删除范围到当前用户
        sql_delete = """
            DELETE FROM Reservations
            WHERE Reservation_ID = %s AND User_ID = %s
        """
        
        cursor.execute(sql_delete, (reservation_id, user_id))
        conn.commit()

        # 2. 检查删除结果
        if cursor.rowcount == 0:
            # 可能是 ID 错误，或者该预约不属于这个用户
            return jsonify({"status": "error", "message": f"Deletion failed. Reservation ID {reservation_id} not found or does not belong to user {user_id}."}), 404

        return jsonify({
            "status": "success",
            "message": f"Reservation ID {reservation_id} deleted successfully."
        }), 200

    except Exception as e:
        print(f"!!! CRITICAL ERROR in delete_reservation: {type(e).__name__}: {e}")
        conn.rollback()
        return jsonify({"status": "error", "message": "Internal server error during deletion."}), 500
    
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# backend/app.py

@app.route('/api/admin/info/<int:admin_id>', methods=['GET'])
def get_admin_info(admin_id):
    """ 根据 Admin_ID 获取单个管理员的详细信息 """
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

        # 使用字典游标，方便返回 JSON 数据
        cursor = conn.cursor(dictionary=True)
        
        sql = """
            SELECT Admin_ID, Account_Name, Name, Email
            FROM Administrators
            WHERE Admin_ID = %s
        """
        
        cursor.execute(sql, (admin_id,))
        admin_info = cursor.fetchone()

        if not admin_info:
            return jsonify({"status": "error", "message": "Admin not found."}), 404

        return jsonify({
            "status": "success",
            "admin_info": admin_info
        }), 200

    except Exception as e:
        print(f"!!! CRITICAL ERROR in get_admin_info: {type(e).__name__}: {e}")
        return jsonify({"status": "error", "message": "Internal server error."}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# --------------------------------------------------------------------------
# 5. 管理员功能 1：修改个人信息 API (已更新)
# Method: POST
# URL: /api/admin/modify
# --------------------------------------------------------------------------
@app.route('/api/admin/modify', methods=['POST'])
def modify_admin_info():
    """ 管理员修改自己的 Account_Name, Name, Password_Hash, Email """
    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    admin_id = data.get('admin_id')
    
    # 新增 Account_Name
    new_account_name = data.get('account_name')
    new_name = data.get('name')
    new_password = data.get('password') # 假设这里接收的是哈希值
    new_email = data.get('email')

    if not admin_id:
        return jsonify({"status": "error", "message": "Missing Admin ID."}), 400

    # 动态构建更新语句
    update_fields = []
    update_params = []
    
    if new_account_name:
        update_fields.append("Account_Name = %s")
        update_params.append(new_account_name)
    if new_name:
        update_fields.append("Name = %s")
        update_params.append(new_name)
    if new_password:
        update_fields.append("Password_Hash = %s")
        update_params.append(new_password)
    if new_email:
        update_fields.append("Email = %s")
        update_params.append(new_email)
        
    # 如果没有任何字段需要更新，则直接返回
    if not update_fields:
        return jsonify({"status": "warning", "message": "No fields provided for update. Operation cancelled."}), 200

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

        cursor = conn.cursor()
        
        # 组装 SQL: UPDATE Administrators SET Field1 = %s, Field2 = %s WHERE Admin_ID = %s
        sql = f"""
            UPDATE Administrators
            SET {', '.join(update_fields)}
            WHERE Admin_ID = %s
        """
        
        final_params = tuple(update_params + [admin_id])
        
        cursor.execute(sql, final_params)
        conn.commit()

        if cursor.rowcount == 0:
            return jsonify({"status": "error", "message": "Modification failed. Admin ID not found or data is identical."}), 404

        return jsonify({
            "status": "success",
            "message": "Admin information updated successfully."
        }), 200

    except Exception as e:
        print(f"!!! CRITICAL ERROR in modify_admin_info: {type(e).__name__}: {e}")
        conn.rollback()
        return jsonify({"status": "error", "message": "Internal server error during modification."}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()
# backend/app.py

# --------------------------------------------------------------------------
# 6. 管理员功能 2：审批/拒绝预约 API
# Method: POST
# URL: /api/admin/decision
# --------------------------------------------------------------------------
@app.route('/api/admin/decision', methods=['POST'])
def handle_reservation_decision():
    """ 管理员处理预约请求（审批或拒绝） """
    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    reservation_id = data.get('reservation_id')
    admin_id = data.get('admin_id')
    decision = data.get('decision') # 'Approved' 或 'Denied'

    if not all([reservation_id, admin_id, decision]) or decision not in ['Approved', 'Denied']:
        return jsonify({"status": "error", "message": "Missing required fields or invalid decision value ('Approved' or 'Denied')."}), 400

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

        cursor = conn.cursor()
        
        # 仅处理 Status = 'Pending' 的记录
        sql = """
            UPDATE Reservations
            SET Status = %s, Decision_Date = NOW(), Admin_Decision_ID = %s
            WHERE Reservation_ID = %s AND Status = 'Pending'
        """
        
        cursor.execute(sql, (decision, admin_id, reservation_id))
        conn.commit()

        if cursor.rowcount == 0:
            return jsonify({"status": "error", "message": "Decision failed. Reservation ID not found or already processed."}), 404

        return jsonify({
            "status": "success",
            "message": f"Reservation ID {reservation_id} marked as {decision} successfully."
        }), 200

    except Exception as e:
        print(f"!!! CRITICAL ERROR in handle_reservation_decision: {type(e).__name__}: {e}")
        conn.rollback()
        return jsonify({"status": "error", "message": "Internal server error during decision processing."}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# backend/app.py

# --------------------------------------------------------------------------
# 7. 管理员功能 3：查看所有预约记录 API
# Method: POST
# URL: /api/admin/reservations
# --------------------------------------------------------------------------
@app.route('/api/admin/reservations', methods=['POST'])
def view_all_reservations():
    """ 管理员获取所有预约记录，可按日期和地点筛选 """

    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    # 筛选参数（可选）
    start_date = data.get('start_date')
    end_date = data.get('end_date')
    location = data.get('location') # 可以是单个地点或 None
    status = data.get('status')     # 'Pending', 'Approved', 'Denied' 或 None

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

        cursor = conn.cursor(dictionary=True) 

        # 动态构建 SQL 语句
        base_sql = """
            SELECT 
                R.Reservation_ID, R.Scheduled_Date, R.Scheduled_Time, R.Location, R.Purpose, R.Status, R.Submission_Date,
                U.User_Name, U.Phone_Number 
            FROM Reservations R
            JOIN Users U ON R.User_ID = U.User_ID
        """
        where_clauses = []
        params = []
        
        # 1. 日期筛选
        if start_date and end_date:
            where_clauses.append("R.Scheduled_Date BETWEEN %s AND %s")
            params.extend([start_date, end_date])
        # 2. 地点筛选
        if location:
            where_clauses.append("R.Location = %s")
            params.append(location)
        # 3. 状态筛选
        if status:
            where_clauses.append("R.Status = %s")
            params.append(status)

        # 组装完整的 SQL
        if where_clauses:
            base_sql += " WHERE " + " AND ".join(where_clauses)
            
        base_sql += " ORDER BY R.Submission_Date"
        
        cursor.execute(base_sql, tuple(params))
        reservations = cursor.fetchall()
        
        # 处理日期时间序列化（这里需要用到导入的 date, time, timedelta）
        for res in reservations:
            for key, value in res.items():
                if isinstance(value, (date, datetime)):
                    res[key] = value.isoformat()
                elif isinstance(value, (timedelta, time)):
                    res[key] = str(value)

        return jsonify({
            "status": "success",
            "reservations": reservations,
            "count": len(reservations)
        }), 200

    except Exception as e:
        print(f"!!! CRITICAL ERROR in view_all_reservations: {type(e).__name__}: {e}")
        return jsonify({"status": "error", "message": "Internal server error during reservation retrieval."}), 500
    
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

# backend/app.py

# --------------------------------------------------------------------------
# 8. 管理员功能 4：生成每日访客统计报告 API
# Method: GET/POST (使用 POST 以便传递日期范围)
# URL: /api/admin/reports
# --------------------------------------------------------------------------
@app.route('/api/admin/reports', methods=['POST'])
def generate_visitor_report():
    """ 生成每日访客统计报告（例如，访客总数、热门地点） """

    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    #report_date = data.get('date', datetime.now().strftime('%Y-%m-%d')) # 默认为今天
    report_date = data.get('date')

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

        cursor = conn.cursor(dictionary=True) 

        #1. 当日总预约数
        sql_total_reservation_count = """
            SELECT COUNT(Reservation_ID) AS total_reservations_all_status
            FROM Reservations
            WHERE Scheduled_Date = %s
        """
        cursor.execute(sql_total_reservation_count, (report_date,))
        total_reservations_all_status = cursor.fetchone()['total_reservations_all_status']

        # 2. 访客总数 (状态为 Approved 且 Scheduled_Date 匹配)
        sql_visitor_count = """
            SELECT COUNT(DISTINCT User_ID) AS total_visitors
            FROM Reservations
            WHERE Scheduled_Date = %s
        """
        cursor.execute(sql_visitor_count, (report_date,))
        visitor_count = cursor.fetchone()['total_visitors']

        # 3. approved的数量 (状态为 Approved 且 Scheduled_Date 匹配)
        sql_reservation_count = """
            SELECT COUNT(Reservation_ID) AS total_reservations
            FROM Reservations
            WHERE Status = 'Approved' AND Scheduled_Date = %s
        """
        cursor.execute(sql_reservation_count, (report_date,))
        reservation_count = cursor.fetchone()['total_reservations']

        # 4. 热门地点统计 (按 Location 分组)
        sql_popular_locations = """
            SELECT Location, COUNT(Reservation_ID) AS count
            FROM Reservations
            WHERE Scheduled_Date = %s
            GROUP BY Location
            ORDER BY count DESC
        """
        cursor.execute(sql_popular_locations, (report_date,))
        popular_locations = cursor.fetchall()
        
        # 5. 待处理预约数 (Pending count for context)
        sql_pending_count = """
            SELECT COUNT(Reservation_ID) AS pending_count
            FROM Reservations
            WHERE Status = 'Pending' AND Scheduled_Date = %s
        """
        cursor.execute(sql_pending_count, (report_date,))
        pending_count = cursor.fetchone()['pending_count']

        return jsonify({
            "status": "success",
            "report_date": report_date,
            "total_reservations_all_status": total_reservations_all_status,
            "total_unique_visitors": visitor_count,
            "total_approved_reservations": reservation_count,
            "popular_locations": popular_locations,
            "pending_requests_today": pending_count,
            "message": "Daily visitor statistics report generated successfully."
        }), 200

    except Exception as e:
        print(f"!!! CRITICAL ERROR in generate_visitor_report: {type(e).__name__}: {e}")
        return jsonify({"status": "error", "message": "Internal server error during report generation."}), 500
    
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

if __name__ == '__main__':
    # debug=True 开启调试模式，代码修改后服务器会自动重启
    app.run(debug=True)