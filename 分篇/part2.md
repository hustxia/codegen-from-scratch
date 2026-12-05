## 第二部分 · 骨架：从一张表到一整套代码

### 第 3 章　读表：把数据库结构变成模型

#### 3.1 两种输入：连数据库 or 粘贴 DDL

生成器的输入设计要解决一个现实问题：用户手里的表结构可能来自两个地方——一个已经在跑的数据库，或者一段还没建库的 DDL 文本。所以支持两种输入：

1. **数据库连接**：配好数据源，选库选表，生成器读 `information_schema` 拿到元数据；
2. **粘贴 DDL**：直接贴 `CREATE TABLE` 语句，用解析器提取结构。

两条路最终汇聚成同一个内部模型——**它们只是"读表"的不同前端，不能让差异渗透到后面的生成逻辑**。这个收敛点非常重要：如果连库和 DDL 两条路各走各的，后面模板就要处理两套模型，复杂度指数级上升。

#### 3.2 元数据模型：表、字段、主键、注释怎么抽象

内部模型的核心类足够朴实：

```java
public class GenTable {
    private Long id;
    private String tableName;        // sys_user
    private String tableComment;     // 用户表
    private List<GenColumn> columns; // 字段列表
}
public class GenColumn {
    private String columnName;       // username
    private String dataType;         // varchar
    private Integer length;
    private String comment;          // 用户名
    private Boolean primaryKey;
    private Boolean nullable;
    private String javaType;         // 推断出的 Java 类型 → String
    private String javaField;        // 驼峰化 → username
}
```

看起来简单，但每个字段背后都是一次"语义决策"：

- `dataType → javaType`：数据库类型到 Java 类型的映射（`varchar→String`、`bigint→Long`、`tinyint→Integer`、`datetime→LocalDateTime`……）；
- `columnName → javaField`：下划线转驼峰（`create_time → createTime`）；
- 主键、自增、非空：决定生成代码里 `@TableId`、校验注解的形态。

这正是"AI 出骨架、规则出确定性"哲学的第一次体现：类型推断、驼峰转换这些**确定性规则**必须写死，不能交给 AI 每次现猜。同一张表，今天生成 `Long`、明天生成 `Integer`，用户会疯掉。

#### 3.3 最小列 select 原则：引擎类查询只取用到的列

这是一个看似微小、实则致命的工程细节，来自 V9.21 SDD 对账功能的真实踩坑。

起初，对账引擎用 `selectList(null)` 把 `gen_table` 整行捞出来。后来给实体加了新的业务字段，而某个分支的数据库还没同步加列，结果引擎查询直接炸：

```
Unknown column 'gen_table.new_field' in 'field list'
```

根因是：**实体字段集 ≠ 数据库表结构**。引擎代码用实体类去查，SQL 会带上实体所有字段；一旦实体领先于数据库结构，查询就失败。

修法是"最小列 select"——引擎类查询只显式取它真正需要的列：

```java
// ✅ 正确：只取用到的列，schema 演进不打断
genTableMapper.selectList(new LambdaQueryWrapper<GenTable>()
        .select(GenTable::getId, GenTable::getTableName, GenTable::getProjectId)
        .eq(GenTable::getProjectId, projectId));
```

这样，无论实体类以后加多少字段，这条查询只依赖它显式声明的三列，不会被无关的 schema 变更打断。

> 经验：**底层引擎的查询永远显式声明列，不要 `select *`、不要 `selectList(null)`。** 引擎是基础设施，它的稳定性不应被业务字段的演进绑架。

#### 3.4 踩坑实录：实体字段集 ≠ 表结构，`Unknown column` 是怎么来的

把上面这个坑单独拎出来，因为它有一个更深的教训。

AI 特别喜欢写 `selectList(null)` 或 `select *`——因为短、看起来干净。但这类写法把"我需要什么"和"表里有什么"耦合在了一起。在快速迭代、多分支并行的项目里，实体类和数据库结构随时可能不同步，这种耦合迟早爆炸。

更隐蔽的是，这类问题**在开发时不一定暴露**：本地库结构是最新的，跑得好好的；到了某个没同步的环境才炸。排查起来往往要花很久，因为报错信息（`Unknown column`）指向的是"列不存在"，而真正的根因是"查询取了不该取的列"。

 Book 规则固化下来后，项目加了一条约定：所有引擎类 Mapper 查询必须显式 `.select(...)`，并在 code review 时作为检查项。AI 之后再写这类查询，也会被约定约束。

#### 3.5 多系统隔离：回落链与"前缀防撞"

读表不只是"把表结构拿进来"，还要回答一个更深的问题：**同一套元数据，怎么服务多个互相隔离的目标系统？**

V3.0 把"系统"（`sys_project`）这层对象建起来之后，暴露了一整类新问题：两个系统各有一张 `sys_flow_task` 同名表，生成出来的权限点、字典编码、菜单路由全部撞车。V3.1 用**回落链 + 系统前缀**解决，实测过的效果如下：

| 能力 | 机制 | 实测产物 |
|---|---|---|
| 包名回落 | 表级 → 系统 `rootPackage` → 全局 | 预览生成 `package com.mkt.entity` |
| 网关前缀回落 | 同上四级链 | 模板里 `/${gatewayPrefix}/...` 正确 |
| 权限点隔离 | 系统编码做前缀 | `mkt2_sys_flow_task:add` |
| 字典编码隔离 | 系统编码做前缀 | `mkt2_sys_flow_task_action`，跨系统同名表不撞 |

这里的关键设计是**回落链的方向永远从最具体的配置指向最全局的兜底**：表级配置最具体，系统配置次之，全局配置兜底。任何一级有值就用它，没有就继续向下。这条链在 `GenPathResolver` 里是唯一实现（见第 2.6 节），预览和落盘共用。

另一个容易忽略的细节：**系统之间的配置要能拷贝**。建第二个系统时如果所有配置从零手填，用户会疯掉。V3.1 把"系统间拷贝配置"列入缺口清单，本质上是承认：隔离不能以牺牲复用为代价。

> 经验：多租户/多系统隔离，本质是**命名空间问题**——用编码前缀划分命名空间（`{systemCode}_xxx`），用回落链决定取值优先级。两者都收口到唯一实现，隔离才不会变成"偶尔生效"。

#### 本章可迁移经验

1. **多输入源必须收敛到单一内部模型**：差异止步于读取层，别让它渗透到生成逻辑。
2. **确定性规则（类型映射、命名转换）写死，别交给 AI**：一致性比"聪明"更重要。
3. **引擎查询显式声明列**：`selectList(null)` 是定时炸弹，`Unknown column` 的根因常在实体与 schema 不同步。
4. **基础设施的稳定性不该被业务字段演进绑架**：这是"最小依赖"原则在查询层的体现。

---

### 第 4 章　模板：22 个 FreeMarker 模板的组织方式

#### 4.1 为什么用模板而不是字符串拼

生成代码最原始的做法是字符串拼接：`"public class " + className + " {"`。这种写法很快就会失控——转义、缩进、条件分支、循环，每一处都是坑。

项目选择了 FreeMarker，理由有三：

- **表达力足够**：条件、循环、宏、内置函数一应俱全，足以表达代码生成的各种结构；
- **稳定成熟**：老牌模板引擎，行为可预期，不会在关键时候出幺蛾子；
- **可在线编辑**：模板以文本形式存库，可以在控制台编辑、版本回滚——这是"把模板当代码管"的基础。

#### 4.2 模板分组：后端 / 前端 / 公共 / 测试

22 个种子模板不是平铺的，而是按职责分组：

```
gen-templates/
├── backend/        # Entity、Mapper、Service、Controller、DTO、VO、Query...
├── frontend/       # 列表页、表单页、路由、API 封装、菜单...
├── shared/         # 公共配置、启动类、pom 片段...
└── test/           # 生成的单元测试骨架
```

分组的意义在于**让模板的维护者能快速定位**。当"生成的 Controller 少了一个注解"时，你知道去 `backend/` 找，而不是在 22 个文件里翻。

#### 4.3 模板在线编辑 + 版本回滚：把模板当代码管

这是生成器区别于普通脚手架的关键能力之一：模板存在数据库里，可以在控制台在线编辑，并且每次编辑都留版本，可回滚。

带来的好处：

- **团队规范 centralized**：22 个模板 centrally 管理，改一处，所有新生成的项目都遵循新规范。团队代码风格统一问题，用模板解决比用 code review 争吵有效得多。
- **可回滚**：改坏了模板？回滚到上一个版本即可。这个能力在 AI 协作时尤其重要——AI 有时会"优化"模板改出 bug，有版本回滚就不怕。
- **可试验**：想试个新写法？复制一份模板改，生成出来看看，不满意再切回来。

> 经验：**模板是生成器的"源码"。** 既然是源码，就要有版本管理、有回滚、有评审，不能散落在文件系统里没人管。

#### 4.4 变量模型设计：模板能拿到什么

模板的威力取决于喂给它的变量模型。项目给每个模板注入一个统一的上下文：

```java
Map<String, Object> model = new HashMap<>();
model.put("table", genTable);          // 表信息
model.put("columns", columns);         // 字段列表
model.put("package", packageName);     // 包名
model.put("author", author);
model.put("date", LocalDate.now());
model.put("module", moduleName);
```

模板里就能这样写：

```freemarker
package ${package}.entity;
public class ${table.className} {
<#list columns as col>
    private ${col.javaType} ${col.javaField};
</#list>
}
```

变量模型的设计原则是**稳定且完备**：一旦发布，尽量只增不改（改了会破坏已有模板）；同时要足够全，让模板作者不用绕弯子。

#### 4.5 9 种生成模式与模板的组合关系

项目支持 9 种生成模式，本质上是"同一套模板 + 不同配置开关"的组合：

- 单体模式 / 微服务模式：决定生成的是单模块还是多模块结构；
- 带/不带工作流：决定是否引入工作流能力包；
- 带/不带支付、移动端、文件能力：各种能力包开关；
- CRUD 模式 / 树形结构模式：决定前端是普通列表还是树表。

这些模式不是 9 套独立模板，而是**模板 + 条件分支 + 能力包**的组合。这正是第 9 章"能力包"设计的基础——把变化点收敛成开关，而不是复制模板。

#### 4.6 模板的完整性盲区：共享模板不在基线里

模板体系跑得越久，越要警惕一个反直觉的问题：**你的黄金基线可能只覆盖了一部分模板**。

V7.4 盘点时发现一个扎心的事实：黄金基线当时只覆盖 13 个模板 × 10 个场景，而全库有 22 个 `.ftl`——**5 个共享模板（`flowApi` / `flowTodo` / `payApi` / `payCashier` / `payOrderPage`）根本不在基线内**。也就是说，这 5 个模板哪怕被改坏，基线测试依然全绿。

配套的护栏是**模板三副本 MD5 校验**：模板在数据库、文件系统、打包资源三处各有一份，任何一处被改动，MD5 对比立刻报警——防止"改了 A 副本忘了 B 副本"这类静默分叉。版本回滚（4.3 节）解决"改坏了退回去"，MD5 校验解决"多处副本不一致"，两者配合才算把模板管住。

> 经验：**验证体系的覆盖面本身也要被审计**。列出"全部资产清单"，逐项打勾"是否在基线内"——凡是打不上勾的，就是验证的盲区。模板如此，代码、SQL、配置都如此。

#### 本章可迁移经验

1. **用模板引擎，别用字符串拼**：表达力、可维护性、安全性都更好。
2. **模板是源码**：存库、在线编辑、版本回滚、 centrally 管理。
3. **模板分组 + 稳定变量模型**：让维护者能快速定位，让模板演进不破坏存量。
4. **生成模式 = 模板 + 开关组合**，不是复制模板：为后面的能力包设计埋下伏笔。

---

### 第 5 章　写盘：安全落地的四件套

#### 5.1 `.gen-backup` 批量备份

生成的代码要写进一个已有的工程目录——那里可能已经有用户手写的代码。直接覆盖是绝对不行的。

第一道保险是**写盘前批量备份**：把所有将被改动的文件先复制到一个 `.gen-backup/` 目录，按时间戳或批次编号组织。一旦生成结果不满意，可以从备份整体恢复。

```java
// 写盘前：批量备份将被改动的文件
backupService.backup(targetFiles, ".gen-backup/" + batchId);
```

这是最朴素也最可靠的保险——不依赖任何智能判断，就是"先把原样存一份"。

#### 5.2 marker 块合并：只替换生成区，手写代码零丢失

备份能"出事后恢复"，但更好的做法是"根本别覆盖用户的手写代码"。这就是 **marker 块合并**——整个项目最精妙的设计之一。

做法是在生成的代码里埋入特殊标记，把文件分成"生成区"和"手写区"：

```java
public class SysUserService {
    // <<<GEN-BEGIN>>> 生成区：每次生成会覆盖
    @Autowired private SysUserMapper mapper;
    public List<SysUser> list() { return mapper.selectList(null); }
    // <<<GEN-END>>>

    // 手写区：这里的代码生成器永不触碰
    public void customBusinessLogic() {
        // 用户自己写的业务逻辑，重新生成后依然保留
    }
}
```

生成时，只替换 marker 之间的内容，marker 之外的手写代码原样保留。这解决了一个困扰所有代码生成器的经典难题：**"重新生成会丢失手写逻辑"**。有了 marker 合并，用户可以放心地反复生成——生成的代码更新了，自己写的代码还在。

README 里把这一点作为核心卖点之一："Generators 'overwrite and lose' hand-written logic / Marker-block merge preserves hand-written code"——因为这是用户最痛的点。

#### 5.3 `gen_output` 四态台账：created / merged / skipped / failed

每次生成写了哪些文件、每个文件是什么状态，都记在一张台账里：

| 状态 | 含义 |
|---|---|
| `created` | 新建文件 |
| `merged` | 与已有文件合并（marker 合并） |
| `skipped` | 跳过（用户选择不覆盖） |
| `failed` | 写入失败 |

台账的价值有两层：

- **可审计**：用户能看清这次生成到底动了哪些文件，而不是黑盒；
- **可回滚**：知道每个文件的原状态，才能精确回滚。

#### 5.4 一键回滚：出错了怎么退回去

有了备份和台账，回滚就是水到渠成的事：

```
读取本次生成的台账 → 找出所有 created/merged/failed 的文件
→ created 的删除、merged 的从 .gen-backup 恢复 → 完成
```

回滚必须是**一键、原子、可验证**的。项目把它做成控制台上的一个按钮，点下去整个批次恢复原状。

#### 5.5 踩坑实录：两套台账字段分裂——下一次分叉的种子

四态台账听起来很干净，但它差点演变成两套并行的事实。V4.2 盘点时发现了这个隐患，堪称"数据设计反面教材"的活标本：

| | `gen_history` | `gen_output` |
|---|---|---|
| 行数 / 批次 | 164 / 8 | 221 / 10 |
| 记录范围 | 仅 WRITTEN + MERGED | WRITTEN + MERGED + **SKIPPED** |
| 有 `backup_path`（回滚用） | ✅ | ❌ |
| 有 `project_id`（系统归属） | ❌ | ✅ |
| 有 `md5`（漂移检测用） | ❌ | ✅ |
| 排序规则 | `utf8mb4_0900_ai_ci` | `utf8mb4_general_ci` |

两个写入口都在同一个类里：`recordHistory()` 和 `recordOutput()`，各写各的表。当时内容恰好一致（70 + 94 = 164），看似无害——但**排序规则不同，连 `UNION` 都直接报错**：

```
ERROR 1271 (HY000): Illegal mix of collations for operation 'UNION'
```

更要命的是，两个写入方法都是 `catch (Exception e) { }` 全吞异常——**台账写失败是静默的**。账本对不上了，系统不会有任何声音，直到某天回滚时发现"回滚依据的账本少了半本"。

修法是把两套台账**收敛成一张权威表**：`gen_output` 为唯一事实源（它字段最全），`gen_history` 降级为视图或废弃；写入失败不再吞异常，而是让流水线步骤显式失败。这次整治确立了一条原则：

> **同一事实只允许一个写入口、一张权威表。** 两个入口写两张表，即使内容暂时一致，字段和排序规则的漂移也会让它们渐行渐远——"下一次分叉的种子"就是这么埋下的。

#### 5.6 踩坑实录：`@MapperScan` 把抽象接口注册成 Mapper

这是一个在 V6.3 S8 实测中抓到的经典坑，和"写盘"本身无关，但和"生成的代码能不能跑"直接相关。

现象：生成的产物运行期报 `Invalid bound statement (not found)`。根因排查了很久，最后发现是 `@MapperScan` 整包扫描惹的祸：

```java
// ❌ 错误：整包扫描，把渠道抽象接口也注册成了 mapper 代理
@MapperScan("com.xxx.common.pay")

// ✅ 正确：只扫真正继承 BaseMapper 的接口
@MapperScan(basePackages = "com.xxx.common.pay", markerInterface = BaseMapper.class)
```

`common.pay` 包里既有 Mapper 接口，也有 `PaymentService` 这样的抽象接口。整包扫描时，MyBatis 把抽象接口也当 Mapper 注册了，导致映射混乱。

规律：**任何"接口 / Mapper 混装"的包，进扫描范围前必须过滤。**

这个坑之所以写进书里，是因为它是 AI 生成代码的典型薄弱点：AI 会习惯性地写 `@MapperScan("包名")`，不会主动想到"这个包里会不会有非 Mapper 接口"。这类"运行时才炸"的问题，正是第 6 章编译自检和运行时冒烟要抓的东西。

#### 本章可迁移经验

1. **写盘前先备份**：最朴素的保险往往是最后的安全网。
2. **marker 块合并**：只替换生成区，让用户手写代码在重新生成后依然存活——这是代码生成器的用户体验分水岭。
3. **四态台账**：让每次生成可审计、可回滚。
4. **警惕"接口/实现混装"包的扫描**：`@MapperScan` 要加 `markerInterface` 过滤。这类问题 AI 很容易漏，必须靠验收兜底。
