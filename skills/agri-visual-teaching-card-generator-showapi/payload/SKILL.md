---
name: agri-visual-teaching-card-generator-showapi
description: 基于作物名称与病虫害特征描述，生成带强制中文标注的病虫害写实识别图、0.8倍速通俗慢速语音讲解及标准化农技可视化教材卡片；适用于农技培训教材制作、病虫害识别科普、老年农户防治指导、村镇广播与助农内容分发场景
dependency:
  python: []
---

# 农技可视化教材生成

## 任务目标
- 基于作物名称（crop_name）与病虫害特征描述（disease_description），一键生成「看图识别 + 听音学防治 + 术语对照」三位一体的标准化农技可视化教材卡片，解决农户看不懂文字指导的痛点
- 具备农技意图深度解析、防治知识联网检索增强、病虫害写实识别图生成（强制中文标注）、白话转换与TTS文本硬清洗、0.8倍速慢速语音合成、教材卡片逻辑融合封装能力
- 触发场景：农技培训教材制作、病虫害识别科普、面向老年农户的防治指导、村镇广播/微信小程序/短信链接多渠道分发

## API信息
- 技能编码：agri-visual-teaching-card-generator
- 工作流 ID：6a44c5eb3c51f2a84f007171
- 任务提交接口：`POST https://route.showapi.com/flow/execute/6a44c5eb3c51f2a84f007171?appKey={你的AppKey}&mode=async`（JSON 请求体）
- 任务查询接口：`GET https://route.showapi.com/flow/task/query/{task_id}?appKey={你的AppKey}`
- 鉴权方式：所有 API 请求的 URL 查询参数中携带 `appKey={你的AppKey}`
- 调用模式：强制异步执行（提交任务仅返回 task_id，需轮询查询获取最终结果）

## 入参说明
| 参数 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| crop_name | string | 是 | - | 发生病虫害的作物名称，需规范至通用农业名词，示例：番茄 |
| disease_description | string | 是 | - | 病虫害特征描述，包含病状、发病环境等，示例：叶片出现黑褐色斑点，边缘有黄色晕圈，高温高湿环境下易发生 |
| aspect_ratio | string | 否 | 1:1 | 识别图的宽高比，可选值：1:1, 3:4, 4:3, 16:9, 9:16 |

## 出参说明
| 字段 | 类型 | 说明 |
| --- | --- | --- |
| image_url | string | 病虫害写实识别图URL（强制中文标注） |
| audio_url | string | 防治步骤慢速语音讲解URL（0.8倍速，通俗口语，wav格式） |
| pure_voice_text | string | 纯净TTS白话原文（绝对无指令标签/特殊符号，仅自然阅读语言） |
| teaching_card | object | 逻辑融合封装的标准化农技可视化教材卡片（含标题区、识别图区、语音讲解区、防治步骤区、术语对照区、安全提示区） |

## 能力组成

### 能力流程描述
技能采用「理解 → 检索增强 → 双轨生成 → 融合封装」四段式流水线，全程异步执行：

1. **深度解析农技意图并双轨拆分**：接收作物名称与病虫害描述，深度解析农技意图，并拆分为「图像生成轨道」与「语音讲解轨道」各自所需的结构化实体与特征信息。
2. **知识检索增强**：基于解析出的实体自动生成检索关键词（检索目的：补全标准防治步骤、药剂名称、稀释比例、施药时机、安全间隔期），联网搜索权威农技防治知识，再进行二次意图解析，将检索到的知识融合进结构化分析，产出图像特征描述、学术术语映射表等中间产物。
3. **双轨并行生成**：
   - **图像轨道**：根据图像特征描述构建写实摄影风格（realistic_photography）的生图Prompt，强制要求在「病斑特写旁标注特征描述、黄色晕圈旁标注边缘特征」进行中文标注，启动生图任务并轮询（超时600秒，间隔5秒）直至生成成功；
   - **语音轨道**：面向老年农户（听力习惯偏慢、对学术术语理解困难），将专业描述转换为最长3分钟的白话文本，并对TTS文本做硬清洗（产出绝对无指令标签/特殊符号的纯净文本），以 tongtong 音色、0.8倍慢速合成 wav 语音，轮询直至生成成功。
4. **逻辑融合封装**：将识别图、慢速语音、防治步骤、术语对照、安全提示逻辑融合，封装为标准化农技可视化教材卡片（含标题区、识别图区、语音讲解区、防治步骤区、术语对照区、安全提示区），并附微信小程序、村镇广播系统、短信链接等分发渠道元数据。

数据流转方式：步骤1→2→3→4 串行为主干；步骤4之后图像轨道（构建Prompt→启动生图→轮询）与语音轨道（白话转换→启动语音→轮询）并行执行，最终在封装节点汇合。人机协作节点：输入端由用户提供作物名称、病虫害描述与识别图宽高比，其余知识补全与内容加工均由技能自动完成；输出端由用户对产出卡片进行落地应用与分发。

### 技能能力组成流程图
![技能能力组成流程图](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a44c5eb3c51f2a84f007171/snapshot/flow_chart/1720ce4d0f.jpg?t=1783303592)

```mermaid
flowchart TD
    A["输入: crop_name 作物名称<br/>disease_description 病虫害描述<br/>aspect_ratio 识别图宽高比"] --> B["step1 深度解析农技意图并双轨拆分"]
    B --> C["step2 生成农技知识检索关键词"]
    C --> D["step3 联网搜索农技防治知识"]
    D --> E["step4 二次意图解析融合检索知识"]
    E --> F["step5 构建病虫害写实图Prompt（强制中文标注）"]
    F --> G["step6 启动病虫害识别图生成任务"]
    G --> H["step7 轮询识别图生成状态"]
    E --> I["step8 白话转换与TTS文本硬清洗（面向老年农户）"]
    I --> J["step9 启动防治语音生成任务（tongtong / 0.8倍速 / wav）"]
    J --> K["step10 轮询防治语音生成状态"]
    H --> L["step11 逻辑融合封装标准化教材卡片"]
    K --> L
    I --> L
    E --> L
    L --> M["输出: teaching_card 教材卡片<br/>image_url 识别图URL<br/>audio_url 语音讲解URL<br/>pure_voice_text 纯净白话原文"]
```

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6a44c5eb3c51f2a84f007171"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现病虫害写实识别图等图片内容。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   梳理用户需求，确认发生病虫害的作物名称（需规范至通用农业名词，如「番茄」）、病虫害特征描述（包含病状、发病环境等），确认识别图宽高比（默认 1:1）。

2. **异步提交生成任务**
   调用脚本异步执行意图解析、知识检索、识别图生成、语音合成与教材卡片封装任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例：
   ```bash
   python scripts/execute_task.py --crop-name "番茄" --disease-description "叶片出现黑褐色斑点，边缘有黄色晕圈，高温高湿环境下易发生" --aspect-ratio 1:1 --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。识别图生成与语音合成阶段内部各自存在最长600秒的轮询等待，建议每5-10秒查询一次。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```
4. 等待结果完成
   必须轮询直到完成。

5. **结果解析与落地应用**
   提取 image_url（带中文标注的识别图）、audio_url（0.8倍速防治语音）、pure_voice_text（纯净白话原文，可直接用于村镇广播播报）与 teaching_card（教材卡片）；按防治步骤区组织培训材料，术语对照区辅助农户理解，安全提示区醒目传达用药安全信息；卡片可分发至微信小程序、村镇广播系统、短信链接。

6. 生成html页面
   生成一个简单的html页面来融合返回的主要信息，特别是病虫害写实识别图。

## 使用示例
### 示例1：番茄病虫害教学卡片
- 输入：crop_name="番茄"，disease_description="叶片出现黑褐色斑点，边缘有黄色晕圈，高温高湿环境下易发生"
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：带中文标注的番茄病害写实识别图 + 0.8倍速防治语音 + 标准教材卡片
- 配置要点：aspect_ratio 选 1:1，适合微信小程序卡片展示

### 示例2：面向老年农户的村镇广播稿
- 输入：crop_name="水稻"，disease_description="稻叶出现条状褐色病斑，田间湿度大时蔓延迅速"
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：纯净白话原文（绝对无指令标签/特殊符号，可直接播报）+ 0.8倍速慢速语音 + 术语对照表
- 配置要点：语音默认面向老年农户优化（慢速、通俗），pure_voice_text 可直接用于村镇广播系统

### 示例3：农技培训教材批量制作
- 输入：多种作物/病害组合依次提交任务
- 流程：批量异步提交 → 逐个获取task_id → 分别轮询查询（每轮反馈进度/数据）
- 产出：系列标准化教材卡片，附分发渠道建议（微信小程序/村镇广播/短信链接）
- 配置要点：aspect_ratio 可选 3:4，适合公众号推文与宣传页排版

## 生成效果示例
### 描述
技能运行完成后，最终输出一份标准化农技可视化教材卡片及三个核心资源：
1. **病虫害写实识别图**：真实摄影风格，图中病斑特写旁、黄色晕圈旁均带强制中文标注，农户可对照田间实际症状自查；
2. **防治步骤慢速语音**：0.8倍速、通俗口语的 wav 讲解音频，面向老年农户优化，最长3分钟；
3. **纯净TTS白话原文**：绝对不含指令标签与特殊符号的自然阅读文本，可直接复用于村镇广播；
4. **教材卡片**：包含标题区、识别图区、语音讲解区、防治步骤区、术语对照区、安全提示区的结构化 JSON，并附分发渠道元数据。

可视化呈现方式：可将教材卡片 JSON 渲染为图文并茂的 HTML 页面——识别图嵌入展示，防治步骤分条呈现（通俗内容与学术参考对照），术语对照表格化，安全提示醒目高亮，语音提供播放控件。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

![生成效果案例1：带中文标注的病虫害识别图与教材卡片](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a44c5eb3c51f2a84f007171/snapshot/caseImgs/fa46e3c346.png?t=1782895928)

![生成效果案例2：教材卡片防治步骤与术语对照展示](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a44c5eb3c51f2a84f007171/snapshot/caseImgs/57d2669b59.png?t=1782895929)

![生成效果案例3：语音讲解与安全提示区展示](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a44c5eb3c51f2a84f007171/snapshot/caseImgs/eacc90ab5b.png?t=1782895931)

接口返回的 JSON 实际形态示例（以「番茄 + 叶片黑褐色斑点、黄色晕圈」为例）：

```json
{
  "showapi_res_body": {
    "image_url": "https://oss.showapi.com/output/disease_image_with_cn_annotation.png",
    "audio_url": "https://oss.showapi.com/output/prevention_voice_0.8x.wav",
    "pure_voice_text": "老乡们注意啦！番茄叶子上要是长了黑褐色的斑点，斑点外面还有一圈黄边，天热又潮湿的时候最容易得这个病。防治记住三步：第一步，把生病的叶子摘下来，装袋带出田外处理，别扔在地里；第二步，打药用代森锰锌，一桶水兑二十五克左右，叶子正面反面都要喷到；第三步，隔七天再打一回，连打两三回。打了药的番茄，等足七天再摘来吃，安全得很！",
    "teaching_card": {
      "card_id": "card_6a44c5eb3c51f2a84f007171_demo01",
      "title_area": {
        "crop_name": "番茄",
        "disease_name": "番茄早疫病（黑斑病）"
      },
      "image_area": {
        "image_url": "https://oss.showapi.com/output/disease_image_with_cn_annotation.png",
        "image_description": "番茄叶片黑褐色病斑特写，病斑边缘伴随明显黄色晕圈，病斑旁标注特征描述，晕圈旁标注边缘特征"
      },
      "voice_area": {
        "audio_url": "https://oss.showapi.com/output/prevention_voice_0.8x.wav",
        "voice_text_original": "老乡们注意啦！番茄叶子上要是长了黑褐色的斑点……（同 pure_voice_text）",
        "voice_speed_rate": 0.8
      },
      "prevention_steps_area": {
        "steps": [
          {
            "step_number": 1,
            "colloquial_content": "把生病的叶子摘下来，装进袋子带出田外处理，别扔在地里。",
            "academic_reference": "及时清除病叶，带出田外集中销毁，减少再侵染源。"
          },
          {
            "step_number": 2,
            "colloquial_content": "打药用代森锰锌，一桶水（约30斤）兑药25克左右，叶子正面反面都喷到。",
            "academic_reference": "喷施75%代森锰锌可湿性粉剂500-600倍液，全株均匀喷雾。"
          },
          {
            "step_number": 3,
            "colloquial_content": "隔七天再打一回，连打两三回；打完药等足七天再摘果子。",
            "academic_reference": "每隔7-10天连续防治2-3次，安全间隔期7天。"
          }
        ]
      },
      "terms_comparison_area": {
        "academic_to_colloquial": [
          { "academic": "病斑", "colloquial": "叶子上的黑斑点" },
          { "academic": "黄色晕圈", "colloquial": "黑斑点外面的一圈黄边" },
          { "academic": "稀释倍数", "colloquial": "一桶水里兑多少药" },
          { "academic": "安全间隔期", "colloquial": "打了药以后等几天才能摘来吃" }
        ]
      },
      "safety_warnings_area": {
        "warnings": [
          { "content": "打药时要戴口罩和手套，别让药水沾到皮肤和眼睛。", "prominence": "高" },
          { "content": "打了药的番茄，没过安全间隔期千万别摘来吃。", "prominence": "高" },
          { "content": "剩药和药瓶不能乱扔，不能倒进水沟和鱼塘。", "prominence": "中" }
        ]
      }
    }
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交农技可视化教材生成任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
任务处理中时（识别图/语音生成轮询未完成），`showapi_res_body` 中任务状态字段为进行中且不含最终结果字段；任务完成后返回完整数据：

```json
{
  "showapi_res_body": {
    "status": "succeeded",
    "image_url": "病虫害写实识别图URL（强制中文标注）",
    "audio_url": "防治步骤慢速语音讲解URL（0.8倍速，通俗口语，wav）",
    "pure_voice_text": "纯净TTS白话原文（绝对无指令标签/特殊符号）",
    "teaching_card": {
      "card_id": "卡片ID",
      "title_area": { "crop_name": "作物名称", "disease_name": "病害名称" },
      "image_area": { "image_url": "识别图URL", "image_description": "图注说明" },
      "voice_area": { "audio_url": "语音URL", "voice_text_original": "纯净白话原文", "voice_speed_rate": 0.8 },
      "prevention_steps_area": {
        "steps": [
          { "step_number": 1, "colloquial_content": "通俗白话内容", "academic_reference": "学术参考" }
        ]
      },
      "terms_comparison_area": {
        "academic_to_colloquial": [
          { "academic": "学术术语", "colloquial": "白话术语" }
        ]
      },
      "safety_warnings_area": {
        "warnings": [
          { "content": "警告内容", "prominence": "醒目级别" }
        ]
      }
    }
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 异常说明
- **AppKey 缺失/为空**：脚本抛出 `ValueError`，提示通过手机验证获取 AppKey（见「前置准备-鉴权配置」）。
- **入参不合法**：crop_name / disease_description 为空、aspect_ratio 不在可选值内、task_id 为空时，抛出 `ValueError` 并给出修正提示。
- **HTTP 请求失败（4xx/5xx）**：抛出 `Exception`，包含状态码与原因。
- **业务错误（showapi_res_code != 0）**：抛出 `Exception`，包含 showapi_res_error 错误信息。
- **任务未完成即停止轮询**：无法拿到最终结果，必须持续轮询直至任务完成。

## 注意事项
1. crop_name 与 disease_description 为必填项：作物名称需规范至通用农业名词（如「番茄」），病虫害描述需包含病状、发病环境等信息，描述越具体，识别图与防治方案越精准。
2. 所有任务**强制异步执行**，不支持同步模式；识别图生成与语音合成阶段内部各自存在最长600秒的生成等待，**必须持续轮询直至任务完成**。
3. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
4. pure_voice_text 为硬清洗后的纯净TTS文本（绝对无指令标签/特殊符号），可直接用于语音播报与村镇广播；teaching_card 中的防治步骤、药剂与安全间隔期来源于联网检索的公开农技知识，实际用药请以当地农技部门指导为准。
5. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。
6. 单次完整调用预估消耗 0.5（含模型推理价格，具体以平台计费为准）。