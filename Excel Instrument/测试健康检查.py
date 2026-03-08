"""
健康检查脚本 - 验证服务器状态
"""
import requests
import time
import sys

def check_server_health(url="http://localhost:8765/health", max_attempts=5, delay=2):
    """检查服务器健康状态"""
    print(f"检查服务器健康状态: {url}")
    print("=" * 60)

    for attempt in range(1, max_attempts + 1):
        try:
            print(f"\n尝试 {attempt}/{max_attempts}...")

            response = requests.get(url, timeout=3)

            if response.status_code == 200:
                try:
                    data = response.json()
                    status = data.get("status")
                    print(f"  ✓ 状态码: {response.status_code}")
                    print(f"  ✓ 响应: {data}")

                    if status == "healthy":
                        print(f"\n✓✓✓ CP3检查点达成: 服务器健康检查通过 ✓✓✓")
                        return True
                    else:
                        print(f"  ✗ 状态异常: {status}")
                        return False
                except Exception as e:
                    print(f"  ✗ JSON解析失败: {e}")
                    print(f"  响应内容: {response.text[:200]}")
                    return False
            else:
                print(f"  ✗ 状态码: {response.status_code}")
                print(f"  响应: {response.text[:200]}")

        except requests.exceptions.ConnectionError:
            print(f"  ✗ 连接失败 - 服务器未启动")
        except requests.exceptions.Timeout:
            print(f"  ✗ 请求超时")
        except Exception as e:
            print(f"  ✗ 异常: {e}")

        if attempt < max_attempts:
            print(f"  等待 {delay} 秒后重试...")
            time.sleep(delay)

    print(f"\n✗✗✗ CP3检查点未达成: 健康检查失败 ✗✗✗")
    return False

if __name__ == "__main__":
    success = check_server_health()
    sys.exit(0 if success else 1)
