# 来源与授权

## 1. 自写范围

- 业务设定、Django 模型与接口、合成数据公式、任务说明、判分器、两套独立正确实现、一个等价空白变体、八个规避样本，
  均为本题新写，不取自任何客户生产仓库、付费题库或未授权竞赛材料。
- `ledger/management/commands/seed_demo.py` 与 `verifier/support.py` 的名字、邮箱、金额、日期均为合成值；
  邮箱统一使用示例域 `example.test`，不含真实个人姓名、手机号、住址、财税识别号或有效凭证。
- 未使用 OCR、网页抓取、第三方语料或真实发票。没有素材购买记录。

## 2. 直接依赖（2026-12-29 本机安装元数据）

| 包 | 固定版本 | 许可证 |
|---|---:|---|
| Django | 5.1.15 | BSD-3-Clause（dist-info 的 `License-Expression`） |
| psycopg | 3.3.11 | LGPL-3.0-only（dist-info 的 `License-Expression`） |
| psycopg-binary | 3.3.11 | LGPL-3.0-only（dist-info 的 `License-Expression`） |
| pytest | 9.2.0 | MIT |
| pytest-django | 4.11.1 | BSD-3-Clause（包元数据 License 文本） |
| tzdata | 2026.6 | Apache-2.0 |

上述包只作为运行与测试依赖通过 [requirements.txt](requirements.txt) 安装，不把第三方源码复制进本仓库。
发布者应保留各包的版权与许可声明；完整文本可从各自 PyPI 发行包或安装目录的 `dist-info/licenses/` 取得。

传递依赖实测元数据（安装后由 `importlib.metadata` 读取）：

- pluggy 1.7.0：MIT
- iniconfig 2.3.1：MIT
- packaging 26.4：Apache-2.0 OR BSD-2-Clause
- pygments 2.21.1：BSD-2-Clause

## 3. 运行环境

- PostgreSQL 17.6，PostgreSQL License；
- Python 3.10.11，PSF License。

第 2 轮起，默认判分入口使用本机 PostgreSQL 17 服务端可执行文件在临时目录初始化隔离集群，
为每次运行随机生成数据库口令，运行结束即停止并清理；仓库、文档和默认配置不保存明文数据库口令。
已有数据库的机器可以用 `PG_EXTERNAL=1` 与调用者提供的 `PG*` 环境变量接入。
仓库不含 ClawHunt API key、GitHub token 或其他外部服务凭证。

## 4. 代码许可

本仓库源码、任务文本与合成数据以 [LICENSE](LICENSE) 的 MIT License 提供（仅针对本题自写部分）；
第三方依赖继续适用各自的许可证。许可证原文随仓库根 `LICENSE` 提供。

## 5. 复核方式

- 直接依赖版本：`requirements.txt` 已固定；
- 安装后核实：`importlib.metadata` 的版本、`License-Expression` 与类别的原始读取输出见
  `evidence/versions.txt`；
- 任务正文与判分结论见 [TASK.md](TASK.md) 和 [EVIDENCE.md](EVIDENCE.md)。
