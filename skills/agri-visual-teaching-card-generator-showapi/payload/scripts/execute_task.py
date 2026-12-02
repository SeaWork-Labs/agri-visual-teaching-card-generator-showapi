#!/usr/bin/env python3
"""
农技可视化教材生成 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --crop-name "番茄" --disease-description "病虫害特征描述" --async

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

# 识别图宽高比合法取值
VALID_ASPECT_RATIOS = ["1:1", "3:4", "4:3", "16:9", "9:16"]


def _get_app_key() -> str:
    """
    获取凭证：优先读取环境变量 SHOWAPI_APP_KEY，未设置时运行时交互式输入。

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


def execute_task(
    crop_name: str,
    disease_description: str,
    aspect_ratio: str = "1:1",
    mode: str = "sync"
) -> dict:
    """
    执行农技可视化教材生成任务

    Args:
        crop_name: 发生病虫害的作物名称（必填），需规范至通用农业名词，如"番茄"
        disease_description: 病虫害特征描述（必填），包含病状、发病环境等
        aspect_ratio: 识别图宽高比，可选 1:1, 3:4, 4:3, 16:9, 9:16，默认 1:1
        mode: 调用模式 async 或 sync（本技能强制建议使用 async 异步模式，
              异步模式下仅返回 task_id，需用 query_task.py 轮询查询结果）

    Returns:
        dict: 包含 showapi_res_body、showapi_res_code 等字段的响应

    Raises:
        ValueError: 入参不合法时抛出
        Exception: 网络/接口/业务错误时抛出
    """
    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = _get_app_key()

    # 2. 入参校验与数据清洗
    crop_name = str(crop_name or "").strip()
    disease_description = str(disease_description or "").strip()
    aspect_ratio = str(aspect_ratio or "1:1").strip()

    if not crop_name:
        raise ValueError("crop_name 不能为空，请传入发生病虫害的作物名称（需规范至通用农业名词，如：番茄）。")
    if not disease_description:
        raise ValueError("disease_description 不能为空，请传入病虫害特征描述（包含病状、发病环境等）。")
    if aspect_ratio not in VALID_ASPECT_RATIOS:
        raise ValueError(f"aspect_ratio 取值不合法：{aspect_ratio}，可选值：{', '.join(VALID_ASPECT_RATIOS)}。")
    if mode not in ("async", "sync"):
        raise ValueError(f"mode 取值不合法：{mode}，可选值：async、sync。")

    # 3. 构建请求
    url = f"https://route.showapi.com/flow/execute/{FLOW_ID}"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体
    payload = {
        "crop_name": crop_name,
        "disease_description": disease_description,
        "aspect_ratio": aspect_ratio
    }

    # 4. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 5. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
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
    parser = argparse.ArgumentParser(description="农技可视化教材生成 - 执行任务")
    parser.add_argument("--crop-name", "-c", required=True,
                        help="发生病虫害的作物名称（必填），需规范至通用农业名词，如：番茄")
    parser.add_argument("--disease-description", "-d", required=True,
                        help="病虫害特征描述（必填），包含病状、发病环境等")
    parser.add_argument("--aspect-ratio", "-a", default="1:1",
                        choices=["1:1", "3:4", "4:3", "16:9", "9:16"],
                        help="识别图宽高比，默认1:1")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="sync",
                        help="使用异步模式（推荐，仅返回task_id，需配合 query_task.py 轮询查询）")

    args = parser.parse_args()

    result = execute_task(
        crop_name=args.crop_name,
        disease_description=args.disease_description,
        aspect_ratio=args.aspect_ratio,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()