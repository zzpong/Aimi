# MC6860 TOPSVISION ACU Search SDK


![Language](https://img.shields.io/badge/language-C%2B%2B17-8A2BE2)
![Build](https://img.shields.io/badge/build-passing-brightgreen)
![AIDME](https://img.shields.io/badge/AIDME-v0.0.1-007EC6?style=flat&labelColor=555555&logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyBmaWxsPSIjRkZGRkZGIiBmaWxsLXJ1bGU9ImV2ZW5vZGQiIGhlaWdodD0iMjQiIHN0eWxlPSJmbGV4Om5vbmU7bGluZS1oZWlnaHQ6MSIgdmlld0JveD0iMCAwIDI0IDI0IiB3aWR0aD0iMjQiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI%2BPHRpdGxlPkNvZGV4PC90aXRsZT48cGF0aCBjbGlwLXJ1bGU9ImV2ZW5vZGQiIGQ9Ik04LjA4Ni40NTdhNi4xMDUgNi4xMDUgMCAwMTMuMDQ2LS40MTVjMS4zMzMuMTUzIDIuNTIxLjcyIDMuNTY0IDEuN2EuMTE3LjExNyAwIDAwLjEwNy4wMjljMS40MDgtLjM0NiAyLjc2Mi0uMjI0IDQuMDYxLjM2NmwuMDYzLjAzLjE1NC4wNzZjMS4zNTcuNzAzIDIuMzMgMS43NyAyLjkxOCAzLjE5OC4yNzguNjc5LjQxOCAxLjM4OC40MjEgMi4xMjZhNS42NTUgNS42NTUgMCAwMS0uMTggMS42MzEuMTY3LjE2NyAwIDAwLjA0LjE1NSA1Ljk4MiA1Ljk4MiAwIDAxMS41NzggMi44OTFjLjM4NSAxLjkwMS0uMDEgMy42MTUtMS4xODMgNS4xNGwtLjE4Mi4yMmE2LjA2MyA2LjA2MyAwIDAxLTIuOTM0IDEuODUxLjE2Mi4xNjIgMCAwMC0uMTA4LjEwMmMtLjI1NS43MzYtLjUxMSAxLjM2NC0uOTg3IDEuOTkyLTEuMTk5IDEuNTgyLTIuOTYyIDIuNDYyLTQuOTQ4IDIuNDUxLTEuNTgzLS4wMDgtMi45ODYtLjU4Ny00LjIxLTEuNzM2YS4xNDUuMTQ1IDAgMDAtLjE0LS4wMzJjLS41MTguMTY3LTEuMDQuMTkxLTEuNjA0LjE4NWE1LjkyNCA1LjkyNCAwIDAxLTIuNTk1LS42MjIgNi4wNTggNi4wNTggMCAwMS0yLjE0Ni0xLjc4MWMtLjIwMy0uMjY5LS40MDQtLjUyMi0uNTUxLS44MjFhNy43NCA3Ljc0IDAgMDEtLjQ5NS0xLjI4MyA2LjExIDYuMTEgMCAwMS0uMDE3LTMuMDY0LjE2Ni4xNjYgMCAwMC4wMDgtLjA3NC4xMTUuMTE1IDAgMDAtLjAzNy0uMDY0IDUuOTU4IDUuOTU4IDAgMDEtMS4zOC0yLjIwMiA1LjE5NiA1LjE5NiAwIDAxLS4zMzMtMS41ODkgNi45MTUgNi45MTUgMCAwMS4xODgtMi4xMzJjLjQ1LTEuNDg0IDEuMzA5LTIuNjQ4IDIuNTc3LTMuNDkzLjI4Mi0uMTg4LjU1LS4zMzQuODAyLS40MzguMjg2LS4xMi41NzMtLjIyLjg2MS0uMzA0YS4xMjkuMTI5IDAgMDAuMDg3LS4wODdBNi4wMTYgNi4wMTYgMCAwMTUuNjM1IDIuMzFDNi4zMTUgMS40NjQgNy4xMzIuODQ2IDguMDg2LjQ1N3ptLS44MDQgNy44NWEuODQ4Ljg0OCAwIDAwLTEuNDczLjg0MmwxLjY5NCAyLjk2NS0xLjY4OCAyLjg0OGEuODQ5Ljg0OSAwIDAwMS40Ni44NjRsMS45NC0zLjI3MmEuODQ5Ljg0OSAwIDAwLjAwNy0uODU0bC0xLjk0LTMuMzkzem01LjQ0NiA2LjI0YS44NDkuODQ5IDAgMDAwIDEuNjk1aDQuODQ4YS44NDkuODQ5IDAgMDAwLTEuNjk2aC00Ljg0OHoiPjwvcGF0aD48L3N2Zz4%3D)


面向 MC6860 的图文检索 SDK，提供静态库和 C 接口，支持中英双语图文特征提取、相似度计算、人车检测和目标跟踪，可用文字描述检索图像或视频中的目标。

本文对应 [v0.9.0](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/releases/tag/v0.9.0)。请使用配套的源码、静态库和模型；旧版本升级前，详见[版本升级](#版本升级)。


## 内容目录

- [安装须知](#安装须知)
- [使用说明](#使用说明)
- [常见问题](#常见问题)
- [如何贡献](#如何贡献)

## 安装须知


### 环境依赖

| 环境或依赖项 | 版本要求 | 用途说明 |
| --- | --- | --- |
| Linux 开发环境 | — | 获取源码、执行交叉编译 |
| Git、GNU Make | — | 下载源码、构建静态库与示例 |
| MC6860 SDK | V1.11.0 RC2 | 提供平台头文件、驱动头文件和静态依赖库 |
| 交叉编译工具链 | SDK 配套的 `aarch64-molv1-linux-gnu-` | 编译 C++17 静态库和 GNU C11 示例 |
| MC6860 板卡运行环境 | 与 SDK、模型配套 | 运行图像、文本和视频检索 |

### 数据准备

#### 数据内容

根据需要运行的示例准备输入：

| 使用方式 | 输入内容 | 获取方式 |
| --- | --- | --- |
| 图像检索 | 三张 NV12 测试图像 | 源码中的 `examples/image-search/golden_data/猫猫/`，保留原文件名 |
| 视频检索 | NV12 帧文件及 `frames.tsv` 清单 | 自行准备；视频需先解码为帧文件 |

板卡目录布局详见[图像检索](#图像检索)，视频清单格式详见[视频检索](#视频检索)。

#### 模型相关

1. **下载模型。** 从 [v0.9.0 发布页](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/releases/tag/v0.9.0)选择完整 SDK 包：

   | 发布包 | 包含内容 | 适用场景 |
   | --- | --- | --- |
   | `mc6860-topsvision-acu-search-sdk-0.9.0.tar.gz` | 头文件、静态库、版本说明和完整 `models/` | 首次部署、准备模型 |
   | `mc6860-topsvision-acu-search-sdk-0.9.0-lib.tar.gz` | 头文件、静态库和版本说明 | 已有配套模型，仅获取库文件 |

2. **解压资源。** 请在下载目录执行：

   ```sh
   tar -xzf mc6860-topsvision-acu-search-sdk-0.9.0.tar.gz
   ```

3. **保留完整模型目录。** 模型位于解压后的 `mc6860-topsvision-acu-search-sdk-0.9.0/models/`。部署时请完整复制该目录，其中包含检测模型、图文模型、词表和局部特征参数。

模型文件及 SHA-256 摘要详见 [model-lock.json](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/packaging/model-lock.json)。示例程序和测试图像需从源码获取，两个发布包均不包含这两项。

### 源码编译

以下步骤在 Linux 开发电脑上执行。

1. **获取源码。** 请使用具有仓库访问权限的账号：

   ```sh
   git clone --branch v0.9.0 https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk.git
   cd mc6860-topsvision-acu-search-sdk
   ```

2. **配置并编译。** 请将 `/path/to/` 替换为实际路径，工具链前缀保留末尾的 `-`：

   ```sh
   export SDK_ROOT=/path/to/mc6860-sdk
   export CROSS_COMPILE=/path/to/aarch64-molv1-linux-gnu-
   make examples
   ```

   `SDK_ROOT` 指向包含 `output/mc6860_chip/` 的 SDK 根目录。其下应包含 `headfile/include/`、`headfile/drv_include/`，以及 `lib/` 中的 `libmpi.a`、`libmcai.a`、`libiommu.a`。路径配置详见 [mc6860.mk](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/platforms/mc6860.mk)。

3. **确认产物。** `make examples` 完成后生成：

   | 文件 | 用途 |
   | --- | --- |
   | `lib/libacu.a` | 应用链接的静态库 |
   | `build/bin/mc6860_acu_search_example` | 图像检索示例 |
   | `build/bin/mc6860_acu_tracking_example` | 视频检索示例 |

如果只需要静态库，请执行 `make libs`。静态库编译成功时输出 `build success: lib/libacu.a`；运行 `make examples` 时，还需等待两个示例程序完成编译。

### 安装验证

1. 按[图像检索](#图像检索)中的目录布局，将示例程序、测试图像和模型复制到 MC6860 板卡。
2. 在板卡上进入 `acu-demo/`，运行示例并查看退出码：

   ```sh
   ./build/bin/mc6860_acu_search_example --model-root ./models
   echo $?
   ```

3. 按下表检查结果：

   | 检查项 | 通过标准 |
   | --- | --- |
   | 版本 | 输出 `[version] required=0.9.0 runtime=0.9.0` |
   | 图像编码 | 出现 `[embedding]` 日志 |
   | 文本编码 | 出现 `[text] embedding ok` 日志 |
   | 相似度计算 | 出现 `[similarity]` 日志 |
   | 程序结束 | 退出码为 `0` |


## 使用说明


### 使用流程

首次运行可按下图完成编译、部署和验证：

![开发电脑编译示例并准备资源，复制到 MC6860 板卡，运行图像检索示例并检查输出](assets/usage-flow.png)

按任务选择操作入口：

| 你要完成的任务 | 操作入口 | 主要输出 |
| --- | --- | --- |
| 运行固定图像示例 | [图像检索](#图像检索) | 图像、目标与文本的相似度日志 |
| 用文字检索视频目标 | [视频检索](#视频检索) | 按相似度排序的目标记录 |
| 将 SDK 集成到应用 | [接入应用](#接入应用) | 特征、评分、检测与跟踪结果 |

### 图像检索

1. **部署文件。** 请将编译生成的图像示例程序、源码中的 `examples/image-search/golden_data/` 和完整的 `models/` 复制到板卡，按以下路径存放：

   ```text
   acu-demo/
   ├── build/bin/mc6860_acu_search_example
   ├── examples/image-search/golden_data/猫猫/
   └── models/
   ```

2. **运行示例。** 请在板卡上进入 `acu-demo/`，执行：

   ```sh
   ./build/bin/mc6860_acu_search_example --model-root ./models
   ```

3. **查看输出。** 程序读取三张固定的 NV12 图像，提取整图和检测目标的特征，再用内置文本“猫”计算相似度。通过标准详见[安装验证](#安装验证)。

该示例通过 `--model-root` 指定模型目录。需要更换图像或查询文本时，请修改[图像检索示例源码](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/examples/image-search/image_search.c)后重新编译。

---

### 视频检索

1. **准备帧清单。** 将视频解码为 NV12 帧，并创建不含标题行的 `frames.tsv`，每行按以下顺序填写七个字段，以 Tab 分隔：

   | 列 | 字段 | 填写要求 |
   | --- | --- | --- |
   | 1 | 通道名 | 标识视频通道，如 `cam0` |
   | 2 | 帧序号 | 同一路视频每帧加 1 |
   | 3 | NV12 路径 | 相对清单目录的路径，或绝对路径 |
   | 4、5 | 宽、高 | 图像实际尺寸，均为偶数 |
   | 6、7 | 宽 stride、高 stride | 均为偶数，且不小于对应的宽、高 |

   以下为两帧的清单格式示例，请根据实际文件填写：

   ```text
   cam0	1	frames/000001.nv12	640	360	640	360
   cam0	2	frames/000002.nv12	640	360	640	360
   ```

2. **部署并运行。** 将视频示例、清单、帧文件和完整模型目录复制到板卡：

   ```text
   acu-demo/
   ├── build/bin/mc6860_acu_tracking_example
   ├── frames.tsv
   ├── frames/
   │   ├── 000001.nv12
   │   └── 000002.nv12
   └── models/
   ```

   请在板卡上进入 `acu-demo/`，执行：

   ```sh
   ./build/bin/mc6860_acu_tracking_example --model-root ./models \
     --frames ./frames.tsv --query "穿白色上衣的人"
   ```

   | 参数 | 用途 |
   | --- | --- |
   | `--model-root` | 指定配套模型目录 |
   | `--frames` | 指定 NV12 帧清单，必填 |
   | `--query` | 指定查询文本 |
   | `--print-tracks` | 按需输出跟踪记录 |

3. **读取检索结果。** 程序逐帧检测和跟踪目标，选择目标图像提取特征，再按查询文本计算相似度。`[match]` 日志包含排名、分值、通道、目标 ID、帧序号和类别；没有可检索的目标特征时，输出 `[result] no confirmed tracks`。

---

### 接入应用

应用通过 [acu_search.h](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/include/acu_search.h) 调用 C 接口，并链接 `libacu.a` 和平台依赖库。图文检索的基本调用关系如下：

![使用配套模型提取图像与文本特征，计算相似度，并在调用结束后销毁句柄](assets/sdk-call-flow.png)

下面的 C 示例从命令行接收模型目录，提取文本“穿白色上衣的人”的特征，并释放句柄：

```c
#include <stdio.h>
#include "acu_search.h"

int main(int argc, char** argv) {
  if (argc != 2) {
    fprintf(stderr, "usage: %s MODEL_ROOT\n", argv[0]);
    return 1;
  }

  acu_search_config_t config = {0};
  config.model_root = argv[1];
  config.mode = ACU_SEARCH_MODE_EN_ZH_N;
  acu_text_embedding_model_t* model = NULL;
  float feature[ACU_SEARCH_FEATURE_FLOATS];

  int ret = acu_text_embedding_model_create_with_config(&config, &model);
  if (ret != 0) {
    fprintf(stderr, "create failed: %d\n", ret);
    return 1;
  }

  ret = acu_text_embedding_encode(model, "穿白色上衣的人", feature);
  acu_text_embedding_model_destroy(model);
  if (ret != 0) {
    fprintf(stderr, "encode failed: %d\n", ret);
    return 1;
  }

  printf("version=%s feature_floats=%d\n",
         acu_get_version(), ACU_SEARCH_FEATURE_FLOATS);
  return 0;
}
```

链接参数详见 [Makefile 的示例配置](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/Makefile#L40-L41)。完整接入方式详见[图像检索示例](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/examples/image-search/image_search.c)和[视频检索示例](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/examples/video-search/video_search.c)。

| 接入项 | 使用要求 |
| --- | --- |
| 图像输入 | BT.601 limited 的 NV12；物理地址、ROI、stride 和缓存要求详见头文件 |
| 文本输入 | UTF-8，正文最多 75 个 token，不能直接按字符数计算 |
| 特征存储 | 完整保存 `ACU_SEARCH_FEATURE_FLOATS`，即 1024 个 `float` |
| 相似度评分 | 使用 SDK 比对接口，分值范围为 `[0, 1]`，越大越相似 |
| 模型配置 | 图像、文本和比对句柄使用同一套模型目录，模式为 `ACU_SEARCH_MODE_EN_ZH_N` |

线程与缓冲区使用要求详见[并发调用](#并发调用)。


## 常见问题


### 版本升级

**从旧版本升级至 0.9.0，需要处理哪些内容？**

1. 配套替换头文件、静态库和完整模型目录，重新编译应用。
2. 重建图库，重新生成查询特征；旧特征不能与新模型混用。
3. 使用业务数据复核相似度阈值。

版本变化详见 [ReleaseNote.md](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/ReleaseNote.md)。

### 并发调用

**多个线程可以共用句柄吗？**

| 句柄类型 | 并发要求 |
| --- | --- |
| 图像编码、文本编码、检测、跟踪 | 同一句柄不可并发调用；每路视频使用独立跟踪句柄 |
| 特征比对 | 允许并发调用，各次调用的输出缓冲区不得重叠 |

输入数据在调用期间借用，输出缓冲区由调用方提供。评分输出不得与输入特征重叠；比对失败时，请先处理错误，勿读取 `scores`。销毁句柄前，请等待该句柄上的所有调用返回。


## 如何贡献


欢迎通过仓库 [Issues](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/issues) 反馈问题，反馈时请附上 SDK 版本、模型版本、执行命令和错误日志。
