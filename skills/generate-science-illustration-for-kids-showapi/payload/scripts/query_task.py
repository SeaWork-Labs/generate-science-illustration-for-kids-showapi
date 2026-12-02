#!/usr/bin/env python3
"""
十万个为什么科普图文生成 - 异步任务查询接口（真实调用时使用）
调用方式: python scripts/query_task.py --task-id "任务ID"

功能：使用 task_id 轮询查询异步任务状态与结果，直至任务完成（task_status === 'SUCCEEDED'）。
仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse


def query_task(task_id: str) -> dict:
    """
    查询异步任务结果

    Args:
        task_id: 异步任务ID（由 execute_task.py 提交任务后返回）

    Returns:
        dict: 任务查询结果（包含 task_status、image_url 等字段）
    """
    # 1. 入参校验与数据清洗
    if not task_id or not str(task_id).strip():
        raise ValueError("task_id 为必填项，不能为空。请先通过 execute_task.py 提交任务获取 task_id。")
    task_id = str(task_id).strip()

    # 2. 获取凭证：优先环境变量，无则运行时交互式询问
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 3. 构建请求
    url = f"https://route.showapi.com/flow/task/query/{task_id}"
    query_params = urllib.parse.urlencode({"appKey": app_key.strip()})
    full_url = f"{url}?{query_params}"

    req = urllib.request.Request(
        full_url,
        headers={"Content-Type": "application/json"},
        method="GET"
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 4. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="十万个为什么科普图文生成 - 异步任务查询")
    parser.add_argument("--task-id", "-t", required=True, help="异步任务ID")

    args = parser.parse_args()

    result = query_task(args.task_id)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()