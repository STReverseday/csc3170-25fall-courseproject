import bcrypt

def generate_hash(password):
    # 将密码编码为字节
    password_bytes = password.encode('utf-8')
    # 生成盐值，并创建哈希值
    hashed_password = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    # 将哈希值解码为字符串，以便存入数据库
    return hashed_password.decode('utf-8')

# 生成三个管理员的密码哈希
hash_admin1 = generate_hash('admin111')
hash_admin2 = generate_hash("admin222")
hash_admin3 = generate_hash("admin333")

print(f"Admin1 Hash: {hash_admin1}")
print(f"Admin2 Hash: {hash_admin2}")
print(f"Admin3 Hash: {hash_admin3}")


user_pw = ['13800138001', '13800138002','13912345678','13788889999','13601234567','18610012002','15901010101','13579246810','13312341234','18888888888']
for i in range(10):
    print(i, generate_hash(user_pw[i]), sep=" ")
