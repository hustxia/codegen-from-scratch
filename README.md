<div align="center">

<img src="assets/social-preview.jpg" alt="从零构建 AI 代码生成器 —— Build Your Own AI Code Generator" width="820">

# 从零构建 AI 代码生成器

**Build Your Own AI Code Generator** —— 42 天 · 67 个版本 · 255 次提交 · 约 7.3 万行源码 · 693 个单元测试，一个几乎全程由 AI 助手驱动完成的完整项目实录。

这本书不讲"AI 会取代程序员"，只讲一件具体的事：**怎么和 AI 协作，从零造出一个能跑的代码生成器**——一句话建系统、真 javac 编译自检、零 diff 契约、9 步流水线、MCP Server。每一章都按「要解决什么 → 技术方案 → 关键代码 → 踩坑护栏 → 可迁移经验」展开，代码和版本号全部来自真实提交历史。

**不用从头读**：这是一本可查阅的工程手册——正在做 AI 项目卡在哪一章的问题，就翻哪一章。

[![在线阅读](https://img.shields.io/badge/%E5%9C%A8%E7%BA%BF%E9%98%85%E8%AF%BB-%E7%82%B9%E8%BF%99%E9%87%8C%E6%89%93%E5%BC%80-4c6ef5?style=flat-square)](https://hustxia.github.io/codegen-from-scratch/)
[![章节](https://img.shields.io/badge/%E7%AB%A0%E8%8A%82-7%20%E9%83%A8%E5%88%86%C2%B720%20%E7%AB%A0%C2%B76%20%E9%99%84%E5%BD%95-8b5cf6?style=flat-square)](#目录)
[![字数](https://img.shields.io/badge/%E5%AD%97%E6%95%B0-3.1%20%E4%B8%87-565a5f?style=flat-square)](#)
[![实录](https://img.shields.io/badge/%E5%AE%9E%E5%BD%95-42%E5%A4%A9%C2%B767%E7%89%88-c26bd4?style=flat-square)](#目录)
[![书中项目](https://img.shields.io/badge/%E4%B9%A6%E4%B8%AD%E9%A1%B9%E7%9B%AE-majiang--codegen-3ddc97?style=flat-square)](https://github.com/hustxia/majiang-codegen)
[![许可](https://img.shields.io/badge/%E8%AE%B8%E5%8F%AF-CC%20BY--SA%204.0-565a5f?style=flat-square)](#许可)

### [打开在线阅读](https://hustxia.github.io/codegen-from-scratch/) · [下载全书 .md](https://github.com/hustxia/codegen-from-scratch/raw/main/docs/book.md) · [书中的开源项目 majiang-codegen](https://github.com/hustxia/majiang-codegen)

<table>
<tr><td align="right"><b>在线读</b></td><td align="left">
<a href="https://hustxia.github.io/codegen-from-scratch/">在线阅读站</a>：封面 + 目录导航 + 全文搜索 + 深浅色，免费无需注册
</td></tr>
<tr><td align="right"><b>适合谁</b></td><td align="left">
想用 AI 做完整项目的人 · 被生成代码"跑不起来"折磨过的人 · 想造代码生成器/脚手架的人 · 想把 AI 协作工程化的人
</td></tr>
<tr><td align="right"><b>下载</b></td><td align="left">
<a href="https://github.com/hustxia/codegen-from-scratch/raw/main/docs/book.md">全书 .md</a> · <a href="docs/book.md">仓库内阅读</a> · <a href="目录.md">目录大纲</a>
</td></tr>
<tr><td align="right"><b>配套</b></td><td align="left">
<a href="https://github.com/hustxia/majiang-codegen">majiang-codegen</a>（书中的开源项目）· <a href="https://www.npmjs.com/package/majiang-codegen-mcp">majiang-codegen-mcp</a>（MCP Server，周下载 780+）
</td></tr>
<tr><td align="right"><b>交流</b></td><td align="left">
<a href="https://github.com/hustxia/codegen-from-scratch/issues">提 Issue 纠错/交流</a> · 觉得有用请点一个 Star
</td></tr>
</table>

</div>

## 为什么写这本书

2026 年人人都在用 AI 写代码，但大多数项目止步于"demo 跑通了"。这本书记录的是一个反例：**42 天里发布 67 个版本，每一步都经得起真编译、真运行、真验收**。

它回答三个很少有人认真回答的问题：

1. **AI 写的代码怎么让它"真的能跑"？** —— 验收场地、真 javac 自检、黄金基线、零 diff 契约；
2. **AI 怎么管住、怎么分工？** —— 双轨制护栏、AI 出骨架规则出确定性、preview→apply 硬门禁；
3. **项目做大了 AI 忘了怎么办？** —— 跨会话三层记忆、SDD 规格工件链、坑库沉淀。

所有技术细节、代码、版本号均来自开源项目 [majiang-codegen](https://github.com/hustxia/majiang-codegen) 的真实提交历史与 `docs/` 文档——这不是编出来的教学案例，是一份"回头看"的实录。

## 目录

<details open>
<summary><b>上册 · 把生成器造出来（技术主线）</b></summary>

| 部分 | 章节 |
|---|---|
| **一 · 地基** | 1 一句话定位：以表为源的代码工厂 · 2 先建验收场地，再写第一行代码 |
| **二 · 骨架** | 3 读表：把数据库结构变成模型 · 4 模板：22 个 FreeMarker 模板的组织方式 · 5 写盘：安全落地的四件套 |
| **三 · 质量** | 6 编译自检：内存里的真 javac · 7 零 diff 契约：敢加功能的底气 |
| **四 · 进化** | 8 一句话建系统：9 步流水线 · 9 能力包：支付/工作流/移动端/微服务 · 10 生成物的现代化 |

</details>

<details open>
<summary><b>下册 · 让 AI 陪你造（方法论主线）</b></summary>

| 部分 | 章节 |
|---|---|
| **五 · 协作** | 11 一版一件事 · 12 规划文档即契约 · 13 AI 出骨架，规则出确定性 · 14 双轨制：每条 AI 能力配一条护栏 |
| **六 · 进阶** | 15 多 Agent 并行：Writer 模式 · 16 SDD 规格工件链 + Converge 对账 · 17 跨会话记忆 · 18 MCP Server |
| **七 · 出关** | 19 验收闭环：截图→签名→发布链 · 20 三库沉淀：让经验跨项目复利 |

</details>

<details>
<summary><b>附录</b>（A 时间线 · B 护栏清单 · C 踩坑精选 · D 可迁移 Checklist · E 诚实的边界 · F 数据口径）</summary>

- 附录 A · 42 天 67 版时间线
- 附录 B · 可复用工程护栏清单
- 附录 C · 踩坑精选（带真实代码）
- 附录 D · 可迁移 Checklist：下一个 AI 项目照着做
- 附录 E · 诚实的边界：这个项目没解决什么
- 附录 F · 数据口径说明

</details>

## 这本书和其他 AI 教程的区别

| | 常见 AI 教程 | 这本书 |
|---|---|---|
| 素材来源 | 编排的教学案例 | 67 个真实版本的提交历史 |
| 代码 | 片段示意 | 带文件路径的 ❌→✅ 真实对照 |
| 验证 | "运行结果如下" | 真编译 + 基线 diff + 截图回归 |
| 边界 | 只讲成功 | 附录 E 诚实记录没解决什么 |
| 可迁移 | 泛泛心得 | 每章末尾可执行清单 + 附录 D 总表 |

## 怎么读

- **想系统学**：从第 1 章顺读，上册造轮子、下册讲协作，各 10 章；
- **卡在具体问题**：直接翻对应章节——生成代码跑不起来 → 第 6 章；AI 乱改一通 → 第 11/14 章；多人/多 Agent 协作冲突 → 第 15 章；AI 记不住项目 → 第 17 章；
- **要抄作业**：附录 B 护栏清单 + 附录 D Checklist + 附录 C 踩坑精选，都是可以直接搬进你项目的。

## 相关仓库

- [majiang-codegen](https://github.com/hustxia/majiang-codegen) —— 书中开源的代码生成器本体
- [majiang-codegen-mcp](https://github.com/hustxia/majiang-codegen-mcp) · [npm](https://www.npmjs.com/package/majiang-codegen-mcp) —— MCP Server，让 Cursor/Claude 直接调用生成器

## 许可

文字内容采用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.zh)——署名 + 相同方式共享，商用请先联系。Logo 与配图同许可。

---

<div align="center">

**如果这本书帮你少踩了一个坑、多管住了一次 AI，[点个 Star](https://github.com/hustxia/codegen-from-scratch) 就是最好的回报。**

[在线阅读](https://hustxia.github.io/codegen-from-scratch/) · [下载全书](https://github.com/hustxia/codegen-from-scratch/raw/main/docs/book.md) · [提 Issue](https://github.com/hustxia/codegen-from-scratch/issues)

</div>
