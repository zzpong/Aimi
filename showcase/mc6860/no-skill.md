# MC6860 TOPSVISION ACU Search SDK

用于 MC6860 平台的图文检索 SDK。应用可以用中文或英文描述查询图像，也可以结合人车检测和目标跟踪，从视频帧中的目标提取特征并计算匹配分值。

SDK 提供 C 接口和静态库 `libacu.a`，实现使用 C++17。本文对应 [v0.9.0](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/releases/tag/v0.9.0)。

## 功能与输入

| 功能 | 输入 | 输出 |
| --- | --- | --- |
| 图像编码 | NV12 整图或指定区域 | 1024 个 `float` 的图像特征 |
| 文本编码 | UTF-8 中文或英文文本 | 1024 个 `float` 的文本特征 |
| 特征比对 | 查询特征和一组图像特征 | 每张图像对应的相似度分值 |
| 人车检测 | NV12 图像 | 类别、检测框和置信度 |
| 目标跟踪 | 按帧输入的检测结果 | 跟踪 ID 和目标状态 |

图文检索使用中英双语模式 `ACU_SEARCH_MODE_EN_ZH_N`。相似度范围为 `[0, 1]`，越大越相似；业务阈值需要结合实际数据确定。

## 快速开始：运行图像检索

### 1. 准备开发环境

在 Linux 开发电脑上准备 Git、GNU Make、MC6860 SDK **V1.11.0 RC2**，以及 SDK 配套的 `aarch64-molv1-linux-gnu-` 交叉编译工具链。运行示例需要 MC6860 板卡及配套运行环境。

`SDK_ROOT` 应指向包含以下文件的 SDK 根目录：

```text
output/mc6860_chip/
├── headfile/include/
├── headfile/drv_include/
└── lib/
    ├── libmpi.a
    ├── libmcai.a
    └── libiommu.a
```

### 2. 获取源码并编译

使用具有仓库访问权限的账号获取源码，将下面的 SDK 和工具链路径替换为实际路径。`CROSS_COMPILE` 是工具名前缀，末尾保留 `-`。

```sh
git clone --branch v0.9.0 https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk.git
cd mc6860-topsvision-acu-search-sdk

export SDK_ROOT=/path/to/mc6860-sdk
export CROSS_COMPILE=/path/to/aarch64-molv1-linux-gnu-
make examples
```

编译后得到：

```text
lib/libacu.a
build/bin/mc6860_acu_search_example
build/bin/mc6860_acu_tracking_example
```

只编译静态库时使用 `make libs`。平台路径和链接配置分别见 [platforms/mc6860.mk](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/platforms/mc6860.mk) 和 [Makefile](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/Makefile)。

### 3. 准备模型和测试图像

从 [v0.9.0 发布页](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/releases/tag/v0.9.0)下载 `mc6860-topsvision-acu-search-sdk-0.9.0.tar.gz`，在下载目录解压：

```sh
tar -xzf mc6860-topsvision-acu-search-sdk-0.9.0.tar.gz
```

完整包中的 `models/` 包含检测模型、图文模型、词表和局部特征参数，请整体部署。文件清单和摘要见 [model-lock.json](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/packaging/model-lock.json)。

发布页中的 `-lib.tar.gz` 包仅包含头文件、静态库和版本说明。两个发布包均不含示例程序和测试图像；程序由上一步编译，图像使用源码中的 `examples/image-search/golden_data/`。

### 4. 部署到板卡并运行

在板卡上建立工作目录，将编译产物、模型和测试图像放成以下结构。请保留 `golden_data/猫猫/` 下三张图像的原始文件名。

```text
acu-demo/
├── build/bin/
│   ├── mc6860_acu_search_example
│   └── mc6860_acu_tracking_example
├── examples/image-search/golden_data/猫猫/
└── models/
```

在板卡的 `acu-demo/` 目录运行：

```sh
./build/bin/mc6860_acu_search_example --model-root ./models
echo $?
```

示例读取三张 NV12 图像，提取整图和检测目标的特征，再用内置查询文本“猫”计算相似度。成功时退出码为 `0`，日志包含 `[embedding]`、`[text] embedding ok` 和 `[similarity]`。版本检查的预期输出为：

```text
[version] required=0.9.0 runtime=0.9.0
```

图像示例通过 `--model-root` 指定模型目录。查询文本和图像路径固定在[示例源码](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/examples/image-search/image_search.c)中，修改后需重新编译。

## 使用视频帧检索目标

视频示例读取已解码的 NV12 帧文件，逐帧检测、跟踪目标并选取目标图像生成特征，最后按文本查询输出匹配结果。输入需要帧文件和 `frames.tsv` 清单，不能直接传入 MP4 等视频容器。

清单不含标题行，每行包含七个以 Tab 分隔的字段：

```text
通道名  帧序号  NV12路径  宽  高  宽stride  高stride
```

例如，将两帧文件放入板卡工作目录的 `frames/` 后，可以在该目录生成清单。这里的 `640×360` 和 stride 须与实际帧数据一致。

```sh
printf 'cam0\t1\tframes/000001.nv12\t640\t360\t640\t360\ncam0\t2\tframes/000002.nv12\t640\t360\t640\t360\n' > frames.tsv

./build/bin/mc6860_acu_tracking_example --model-root ./models \
  --frames ./frames.tsv --query "穿白色上衣的人"
```

帧路径相对清单所在目录解析，也可使用绝对路径。每个通道的帧序号在首帧之后每次加 `1`；宽、高及 stride 均须为偶数，stride 不小于对应的宽、高。

匹配结果以 `[match]` 日志输出，包含排序、分值、通道和跟踪 ID。没有可检索的目标特征时，输出 `[result] no confirmed tracks`。可添加 `--print-tracks` 查看逐帧跟踪信息，完整处理流程见[视频示例源码](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/examples/video-search/video_search.c)。

## 接入自己的应用

包含公开头文件 `acu_search.h`，链接 `libacu.a` 和平台依赖库。C 源文件可用配套 C 编译器编译，最终链接方式参考仓库 Makefile 中使用 C++ 编译器链接示例程序的配置。

基本调用顺序为：设置模型目录 → 创建句柄 → 编码图像和文本 → 比对特征 → 销毁句柄。下面的 C 程序演示文本编码：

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
  int ret = acu_text_embedding_model_create_with_config(&config, &model);
  if (ret != 0) {
    fprintf(stderr, "create failed: %d\n", ret);
    return 1;
  }

  float feature[ACU_SEARCH_FEATURE_FLOATS];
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

接入时需要遵守以下约束，完整定义见 [acu_search.h](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/include/acu_search.h)：

- 图像编码接收 BT.601 limited 的连续 NV12 数据，图像输入使用物理地址。CPU 写入后须刷新缓存，调用期间不得修改输入。
- 文本采用以 NUL 结尾的 UTF-8 字符串，正文最多 75 个 token，不能按字符数判断长度。
- 每条特征保存完整的 1024 个 `float`；图像、文本和比对句柄使用同一套配套模型，通过 SDK 比对接口评分。
- 图像、文本、检测和跟踪的同一句柄不可并发调用，每路视频使用独立跟踪句柄。比对句柄可并发调用，输出缓冲区之间以及输出与输入之间不得重叠。
- 检查接口返回值；比对失败时不可使用 `scores`。销毁句柄前等待该句柄上的所有调用返回。

## 升级到 0.9.0

升级时配套替换头文件、静态库和模型，并重新编译应用。随后重建图库、重新生成查询特征，复核业务相似度阈值。旧特征不能与新模型混用。

历史版本变化见 [ReleaseNote.md](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/blob/v0.9.0/ReleaseNote.md)。

## 问题反馈

欢迎通过仓库 [Issues](https://github.com/molchip-aiml/mc6860-topsvision-acu-search-sdk/issues) 反馈问题，请附上 SDK 与模型版本、执行命令、输入数据格式和错误日志。
