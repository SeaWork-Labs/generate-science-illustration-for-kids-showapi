#!/usr/bin/env python3
"""
十万个为什么科普图文生成 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --question "为什么海水不能喝？" --aspect-ratio "3:4"

功能：异步提交科普图文生成任务，仅返回唯一 task_id，不阻塞等待。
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

# 工作流 flow_id
FLOW_ID = "6a6ff06a3c51f2ec21002bf8"


def execute_task(question: str, aspect_ratio: str = "3:4") -> dict:
    """
    执行十万个为什么科普图文生成任务（异步提交，仅返回 task_id）

    Args:
        question: 用户输入的"十万个为什么"科普提问（必填），例如 "为什么海水不能喝？"
        aspect_ratio: 输出画幅比例，枚举 3:4(小红书/海报)、16:9(视频封面)、1:1(朋友圈)，默认 3:4

    Returns:
        dict: 包含 showapi_res_body（含 task_id）、showapi_res_code 等字段的响应
    """
    # 1. 入参校验与数据清洗
    if not question or not str(question).strip():
        raise ValueError("question（科普提问）为必填项，不能为空。")
    question = str(question).strip()

    if aspect_ratio not in ("3:4", "16:9", "1:1"):
        raise ValueError("aspect_ratio 仅支持 3:4、16:9、1:1 三种画幅，默认为 3:4。")

    # 2. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 3. 构建请求体（基于工作流入参定义）
    payload = {
        "question": question,
        "aspect_ratio": aspect_ratio
    }

    # 4. 构建查询参数（包含 appKey）
    url = f"https://route.showapi.com/flow/execute/{FLOW_ID}"
    query_params = urllib.parse.urlencode({"appKey": app_key.strip()})
    full_url = f"{url}?{query_params}"

    # 5. 发起请求（异步提交，立即返回 task_id）
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 6. 业务错误处理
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
    parser = argparse.ArgumentParser(description="十万个为什么科普图文生成 - 执行任务（异步提交）")
    parser.add_argument(
        "--question", "-q",
        required=True,
        help='用户输入的"十万个为什么"科普提问，例如 "为什么海水不能喝？"'
    )
    parser.add_argument(
        "--aspect-ratio", "-a",
        default="3:4",
        choices=["3:4", "16:9", "1:1"],
        help="输出画幅比例：3:4(小红书/海报)、16:9(视频封面)、1:1(朋友圈)，默认 3:4"
    )

    args = parser.parse_args()

    result = execute_task(
        question=args.question,
        aspect_ratio=args.aspect_ratio
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()