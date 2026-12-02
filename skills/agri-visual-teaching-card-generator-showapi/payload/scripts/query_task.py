#!/usr/bin/env python3
"""
农技可视化教材生成 - 异步任务查询接口（真实调用时使用）
调用方式: python scripts/query_task.py --task-id "任务ID"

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

# 工作流 flow_id（农技可视化教材生成）
FLOW_ID = "6a44c5eb3c51f2a84f007171"


def _get_app_key() -> str:
    """
    获取凭证：优先读取环境变量 SHOWAPI_APP_KEY，未设置时运行时交互式询问。

    appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备。

    Returns:
        str: 有效的 AppKey

    Raises:
        ValueError: AppKey 为空时抛出
    """
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    return app_key.strip()


def _validate_task_id(task_id: str) -> str:
    """
    入参校验与数据清洗：task_id 去除首尾空白字符并做非空校验。

    Args:
        task_id: 异步任务ID（execute_task.py 异步提交时返回）

    Returns:
        str: 清洗后的 task_id

    Raises:
        ValueError: task_id 为空时抛出
    """
    task_id = str(task_id or "").strip()
    if not task_id:
        raise ValueError("task_id 不能为空，请传入异步提交任务时返回的唯一任务ID。")
    return task_id


def _format_result(data: dict) -> dict:
    """
    结果数据清洗与格式化：
    - 统一去除字段值首尾空白；
    - 抽取核心产出字段，便于调用方直接消费。

    Args:
        data: 接口返回的原始响应

    Returns:
        dict: 清洗格式化后的响应（保留原始结构，并附加 core_result 摘要）
    """
    body = data.get("showapi_res_body")
    if isinstance(body, dict):
        # 清洗字符串字段的首尾空白
        for key, value in list(body.items()):
            if isinstance(value, str):
                body[key] = value.strip()

        # 抽取核心产出字段摘要（存在时才附加）
        core_keys = ["image_url", "audio_url", "pure_voice_text", "teaching_card"]
        core_result = {k: body[k] for k in core_keys if body.get(k)}
        if core_result:
            data["core_result"] = core_result
    return data


def query_task(task_id: str) -> dict:
    """
    查询异步任务结果

    Args:
        task_id: 异步任务ID（execute_task.py 异步提交时返回）

    Returns:
        dict: 任务查询结果；任务完成后包含 image_url、audio_url、
              pure_voice_text、teaching_card 等字段，并附加 core_result 摘要

    Raises:
        ValueError: 入参不合法时抛出
        Exception: 网络/接口/业务错误时抛出
    """
    # 1. 入参校验与数据清洗
    task_id = _validate_task_id(task_id)

    # 2. 获取凭证：优先环境变量，无则运行时交互式询问
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = _get_app_key()

    # 3. 构建请求
    url = f"https://route.showapi.com/flow/task/query/{task_id}"
    headers = {
        "Content-Type": "application/json"
    }

    # 4. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key})
    full_url = f"{url}?{query_params}"

    # 5. 发起请求
    req = urllib.request.Request(full_url, headers=headers, method="GET")

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 6. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            # 7. 结果数据清洗与格式化
            data = _format_result(data)

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="农技可视化教材生成 - 异步任务查询")
    parser.add_argument("--task-id", "-t", required=True,
                        help="异步任务ID（execute_task.py 异步提交时返回）")

    args = parser.parse_args()

    result = query_task(args.task_id)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()