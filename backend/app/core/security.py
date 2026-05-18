# 认证安全工具：处理密码哈希、校验和 JWT 签发解析，登录流程从 auth_service 调到这里。
from datetime import datetime, timedelta, timezone

import bcrypt
from jose import JWTError, jwt

from app.core.config import settings


def verify_password(plain_password: str, password_hash: str) -> bool:
    # 初始化数据里的测试账号仍然是明文 123456，所以这里保留明文兼容分支。
    # 后续通过系统创建或重置的密码都会写入 bcrypt 哈希。
    if password_hash.startswith("$2"):
        return bcrypt.checkpw(plain_password.encode("utf-8"), password_hash.encode("utf-8"))
    return plain_password == password_hash


def hash_password(password: str) -> str:
    # bcrypt 算法只处理前 72 字节密码。这里主动校验并给出明确错误，避免底层库抛出难懂的 500。
    # 本项目 schema 当前限制密码最多 100 个字符，中文等多字节字符可能超过 72 字节。
    if len(password.encode("utf-8")) > 72:
        raise ValueError("密码长度不能超过 72 字节")
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def create_access_token(subject: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_access_token(token: str) -> str | None:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except JWTError:
        return None
    subject = payload.get("sub")
    return subject if isinstance(subject, str) else None
