from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import mysql.connector
from mysql.connector import pooling
import json
from datetime import datetime, date, time, timedelta
import os
import bcrypt

app = Flask(__name__)
CORS(app)



DB_CONFIG = {
    'host': '127.0.0.1',
    'user': 'root', 
    'password': 'dxl20050825', #please change to your own password.
    'database': 'visitor_management_system'
}


try:
    db_pool = mysql.connector.pooling.MySQLConnectionPool(
        pool_name="db_pool_vms",
        pool_size=5, # 连接池大小
        **DB_CONFIG
    )
    print("Database connection pool initialized successfully.")
except mysql.connector.Error as err:
    print(f"Error initializing connection pool: {err}")

def get_db_connection():
    """从连接池获取一个数据库连接"""
    try:
        conn = db_pool.get_connection()
        return conn
    except mysql.connector.Error as err:
        print(f"Error getting connection from pool: {err}")
        return None

@app.route('/', methods=['GET'])
@app.route('/web/', methods=['GET'])
def web_home():
    return render_template('index.html')

@app.route('/web/register', methods=['GET'])
def web_register():
    """ 访客注册页面 """
    return render_template('register.html')

@app.route('/web/user_dashboard', methods=['GET'])
def web_user_dashboard():
    """ 访客仪表板页面 """
    return render_template('user_dashboard.html')

@app.route('/web/admin_dashboard', methods=['GET'])
def web_admin_dashboard():
    """ 管理员仪表板页面 """
    return render_template('admin_dashboard.html')

@app.route('/', methods=['GET'])
def home():
    """ 测试数据库连接并返回欢迎信息 """
    conn = get_db_connection()
    
    if conn:
        conn.close() 
        return jsonify({
            "status": "success",
            "message": "Backend API is running and connected to the database successfully!"
        })
    else:
        return jsonify({
            "status": "error",
            "message": "Backend API is running, but FAILED to connect to the database. Check your DB_CONFIG."
        }), 500 

@app.route('/api/user/login', methods=['POST'])
def user_login():
    """ 处理普通访客的登录请求（使用电话号码和密码） """
    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    phone_number = data.get('phone_number')
    password = data.get('password') 
    
    if not phone_number or not password:
        return jsonify({"status": "error", "message": "Missing phone number or password."}), 400
    conn = get_db_connection()
    if not conn:
        return jsonify({"status": "error", "message": "Database connection failed."}), 500


    sql = "SELECT User_ID, User_Name, Password_Hash FROM Users WHERE Phone_Number = %s"
    cursor = conn.cursor(dictionary=True) 
    try:
        cursor.execute(sql, (phone_number,))
        user_record = cursor.fetchone() 
        
        if user_record:
            input_password = password.encode('utf-8')
            stored_hash = user_record['Password_Hash'].encode('utf-8')
            if bcrypt.checkpw(input_password, stored_hash):
                return jsonify({
                    "status": "success",
                    "user_id": user_record['User_ID'],
                    "name": user_record['User_Name'],
                    "role": "user",
                    "message": "User login successful."
                })
            else:
                return jsonify({"status": "error", "message": "Invalid phone number or password."}), 401
        else:
            return jsonify({"status": "error", "message": "Your phone number has not been registered yet."}), 401

    except mysql.connector.Error as err:
        print(f"Database error during user login: {err}")
        return jsonify({"status": "error", "message": "Internal server error during login."}), 500
    
    finally:
        cursor.close()
        conn.close()

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    """ 处理管理员的登录请求（使用 Account_Name 和密码） """
    
    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    account_name = data.get('account_name')
    password = data.get('password') 
    
    if not account_name or not password:
        return jsonify({"status": "error", "message": "Missing account name or password."}), 400
    conn = get_db_connection()
    if not conn:
        return jsonify({"status": "error", "message": "Database connection failed."}), 500

    sql = "SELECT Admin_ID, Account_Name, Name, Password_Hash, Email FROM Administrators WHERE Account_Name = %s"
    cursor = conn.cursor(dictionary=True) 
    try:
        cursor.execute(sql, (account_name,))
        admin_record = cursor.fetchone() 
        
        if admin_record:
            input_password = password.encode('utf-8')
            stored_hash = admin_record['Password_Hash'].encode('utf-8')
            if bcrypt.checkpw(input_password, stored_hash):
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
                return jsonify({"status": "error", "message": "Invalid account name or password."}), 401
        else:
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

    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    name = data.get('name')
    phone_number = data.get('phone_number')
    password = data.get('password') 
    affiliation = data.get('affiliation', None)

    if not all([name, phone_number, password]):
        return jsonify({"status": "error", "message": "Missing required name, phone_number, or password."}), 400

    password_bytes = password.encode('utf-8')
    hashed_password = bcrypt.hashpw(password_bytes, bcrypt.gensalt()).decode('utf-8')

    conn = get_db_connection()
    if not conn:
        return jsonify({"status": "error", "message": "Database connection failed."}), 500

    sql_check = "SELECT User_ID FROM Users WHERE Phone_Number = %s"
    cursor = conn.cursor() 
    sql = """
        INSERT INTO Users (User_Name, Phone_Number, Affiliation, Password_Hash)
        VALUES (%s, %s, %s, %s)
    """

    try:
        cursor.execute(sql, (name, phone_number, affiliation, hashed_password))
        conn.commit() 
        new_user_id = cursor.lastrowid

        return jsonify({
            "status": "success",
            "user_id": new_user_id,
            "message": "User registration successful. Please log in."
        }), 201 # HTTP 201 Created 响应码

    except mysql.connector.IntegrityError as err:
        if 'Duplicate entry' in str(err):
            return jsonify({"status": "error", "message": "Phone number already exists. Please log in or use a different number."}), 409 # HTTP 409 Conflict
        else:
            raise err 
    
    except mysql.connector.Error as err:
        print(f"Database error during user registration: {err}")
        conn.rollback() 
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
        
        sql = """
            INSERT INTO Reservations 
            (User_ID, Scheduled_Date, Scheduled_Time, Location, Purpose, Status)
            VALUES (%s, %s, %s, %s, %s, 'Pending')
        """
        params = (user_id, scheduled_date, scheduled_time, location, purpose)
        cursor.execute(sql, params)
        conn.commit()

        new_reservation_id = cursor.lastrowid

        return jsonify({
            "status": "success",
            "message": "Reservation submitted successfully. Awaiting admin approval.",
            "reservation_id": new_reservation_id
        }), 201 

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

        cursor = conn.cursor(dictionary=True) 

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
                    
                if isinstance(value, type(datetime.now().date())):
                    res[key] = value.isoformat()
                elif isinstance(value, type(datetime.now().time())):
                    res[key] = str(value)
                elif isinstance(value, datetime):
                    res[key] = value.isoformat()
                elif isinstance(value, type(datetime.now() - datetime.now())):
                    res[key] = str(value) 
            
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

    reservation_id = data.get('reservation_id')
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
        sql_check = "SELECT Status FROM Reservations WHERE Reservation_ID = %s"
        cursor.execute(sql_check, (reservation_id,))
        result = cursor.fetchone()

        if not result:
            return jsonify({"status": "error", "message": "Modification failed. Reservation ID not found."}), 404
        
        current_status = result[0]
        try:
            time_part = scheduled_time
            if len(time_part) == 5:
                time_part += ':00'
            scheduled_datetime_str = f"{scheduled_date} {time_part}"
            scheduled_datetime = datetime.strptime(scheduled_datetime_str, "%Y-%m-%d %H:%M:%S")
        except ValueError:
             return jsonify({"status": "error", "message": "Invalid date or time format. Use YYYY-MM-DD and HH:MM:SS."}), 400
             
        if scheduled_datetime <= datetime.now():
            return jsonify({"status": "error", "message": "Modification failed. Scheduled time must be in the future."}), 403

        update_fields = [
            "Scheduled_Date = %s",
            "Scheduled_Time = %s",
            "Location = %s",
            "Purpose = %s"
        ]
        update_params = [scheduled_date, scheduled_time, location, purpose]
        status_message = "Status remains unchanged."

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
    user_id = data.get('user_id') 

    if not all([reservation_id, user_id]):
        return jsonify({"status": "error", "message": "Missing required fields (reservation_id, user_id)."}), 400

    conn = None
    cursor = None
    
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

        cursor = conn.cursor() 
        
        sql_delete = """
            DELETE FROM Reservations
            WHERE Reservation_ID = %s AND User_ID = %s
        """
        cursor.execute(sql_delete, (reservation_id, user_id))
        conn.commit()

        if cursor.rowcount == 0:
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

@app.route('/api/user/notifications/<int:user_id>', methods=['POST']) 
def get_user_notifications(user_id):
    """ 获取用户自上次检查时间以来状态发生变化的预约。 """

    data = request.get_json()
    last_checked_time_str = data.get('last_checked_time') 
    
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True) 

        
        sql = """
            SELECT 
                Reservation_ID, Scheduled_Date, Scheduled_Time, Location, Status, decision_date 
            FROM Reservations 
            WHERE 
                User_ID = %s AND 
                (Status = 'Approved' OR Status = 'Denied') AND
                decision_date IS NOT NULL /* 确保只查看已审批的记录 */
        """
        params = [user_id]

        if last_checked_time_str and last_checked_time_str != '':
            sql += " AND decision_date > %s" 
            params.append(last_checked_time_str)

        sql += " ORDER BY decision_date DESC" 
        
        cursor.execute(sql, tuple(params))
        notifications = cursor.fetchall()
        
        

        for notif in notifications:
            for key, value in notif.items():
                 if key == 'decision_date' and value:
                     notif[key] = value.isoformat()
                 elif isinstance(value, (date, datetime)):
                     notif[key] = value.isoformat()
                 elif isinstance(value, (timedelta, time)):
                     notif[key] = str(value)

        return jsonify({
            "status": "success",
            "notifications": notifications,
            "current_server_time": datetime.now().isoformat()
        }), 200

    except Exception as e:
        print(f"!!! ERROR in get_user_notifications: {e}")
        return jsonify({"status": "error", "message": "Internal server error."}), 500
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

@app.route('/api/admin/info/<int:admin_id>', methods=['GET'])
def get_admin_info(admin_id):
    """ 根据 Admin_ID 获取单个管理员的详细信息 """
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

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


@app.route('/api/admin/modify', methods=['POST'])
def modify_admin_info():
    """ 管理员修改自己的 Account_Name, Name, Password_Hash, Email """
    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    admin_id = data.get('admin_id')

    new_account_name = data.get('account_name')
    new_name = data.get('name')
    new_password = data.get('password') 
    new_email = data.get('email')

    if not admin_id:
        return jsonify({"status": "error", "message": "Missing Admin ID."}), 400

    update_fields = []
    update_params = []
    
    if new_account_name:
        update_fields.append("Account_Name = %s")
        update_params.append(new_account_name)
    if new_name:
        update_fields.append("Name = %s")
        update_params.append(new_name)
    if new_password:
        new_password_bytes = new_password.encode('utf-8')
        new_hashed_password = bcrypt.hashpw(new_password_bytes, bcrypt.gensalt()).decode('utf-8')
        update_fields.append("Password_Hash = %s")
        update_params.append(new_hashed_password)
    if new_email:
        update_fields.append("Email = %s")
        update_params.append(new_email)
        
    if not update_fields:
        return jsonify({"status": "warning", "message": "No fields provided for update. Operation cancelled."}), 200

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

        cursor = conn.cursor()
        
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

@app.route('/api/admin/decision', methods=['POST'])
def handle_reservation_decision():
    """ 管理员处理预约请求（审批或拒绝） """
    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    reservation_id = data.get('reservation_id')
    admin_id = data.get('admin_id')
    decision = data.get('decision') 

    if not all([reservation_id, admin_id, decision]) or decision not in ['Approved', 'Denied']:
        return jsonify({"status": "error", "message": "Missing required fields or invalid decision value ('Approved' or 'Denied')."}), 400

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

        cursor = conn.cursor()
        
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

@app.route('/api/admin/reservations', methods=['POST'])
def view_all_reservations():
    """ 管理员获取所有预约记录，可按日期和地点筛选 """

    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    start_date = data.get('start_date')
    end_date = data.get('end_date')
    location = data.get('location') 
    status = data.get('status')     

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

        cursor = conn.cursor(dictionary=True) 

        base_sql = """
            SELECT 
                R.Reservation_ID, R.Scheduled_Date, R.Scheduled_Time, R.Location, R.Purpose, R.Status, R.Submission_Date,
                U.User_Name, U.User_ID, U.Phone_Number 
            FROM Reservations R
            JOIN Users U ON R.User_ID = U.User_ID
        """
        where_clauses = []
        params = []
        
        if start_date and end_date:
            where_clauses.append("R.Scheduled_Date BETWEEN %s AND %s")
            params.extend([start_date, end_date])
        if location:
            where_clauses.append("R.Location = %s")
            params.append(location)
        if status:
            where_clauses.append("R.Status = %s")
            params.append(status)
        if where_clauses:
            base_sql += " WHERE " + " AND ".join(where_clauses)
            
        base_sql += " ORDER BY R.Submission_Date"
        
        cursor.execute(base_sql, tuple(params))
        reservations = cursor.fetchall()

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

@app.route('/api/admin/reports', methods=['POST'])
def generate_visitor_report():
    """ 生成每日访客统计报告（例如，访客总数、热门地点） """

    if not request.is_json:
        return jsonify({"status": "error", "message": "Request must be JSON format."}), 400
    
    data = request.get_json()
    report_date = data.get('date')

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"status": "error", "message": "Database connection failed."}), 500

        cursor = conn.cursor(dictionary=True) 

        sql_total_reservation_count = """
            SELECT COUNT(Reservation_ID) AS total_reservations_all_status
            FROM Reservations
            WHERE Scheduled_Date = %s
        """
        cursor.execute(sql_total_reservation_count, (report_date,))
        total_reservations_all_status = cursor.fetchone()['total_reservations_all_status']


        sql_visitor_count = """
            SELECT COUNT(DISTINCT User_ID) AS total_visitors
            FROM Reservations
            WHERE Scheduled_Date = %s
        """
        cursor.execute(sql_visitor_count, (report_date,))
        visitor_count = cursor.fetchone()['total_visitors']


        sql_reservation_count = """
            SELECT COUNT(Reservation_ID) AS total_reservations
            FROM Reservations
            WHERE Status = 'Approved' AND Scheduled_Date = %s
        """
        cursor.execute(sql_reservation_count, (report_date,))
        reservation_count = cursor.fetchone()['total_reservations']


        sql_popular_locations = """
            SELECT Location, COUNT(Reservation_ID) AS count
            FROM Reservations
            WHERE Scheduled_Date = %s
            GROUP BY Location
            ORDER BY count DESC
        """
        cursor.execute(sql_popular_locations, (report_date,))
        popular_locations = cursor.fetchall()
        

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
    app.run(debug=True)