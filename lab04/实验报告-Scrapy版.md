# 实验四报告：古诗词采集（Scrapy版）

- 班级：数据1241
- 姓名：郑佳敏
- 学号：112413070416
- 实验总学时：4课时（每阶段1课时）
- 第1课时实验日期：2026-12-08
- 第2课时实验日期：2026-12-08
- 第3课时实验日期：2026-12-08
- 第4课时实验日期：2026-12-08
- Python、Scrapy、MySQL实际版本：Python 3.12.3；Scrapy 2.19.0；MySQL 8.4.11
- GitHub原作业仓库链接：https://github.com/Zjm06200/bigdata-collection-labs-112413070416

## 第一阶段：建立工程、分析列表（第1课时，单元1—3）

### 1. 环境与工程

- 启动方式：Windows 上双击 `D:\BigDataCourse\大数据采集与处理-学生实验环境\start-course.bat`，启动 Docker 课程工作区后在浏览器进入 JupyterLab，用 Launcher → Terminal 执行命令。本实验直接请求 HTML，未启动 visual 浏览器。
- Terminal中实际工作目录：`/home/pwuser/workspace/lab04/shici`。
- `scrapy.cfg` 的位置：`/home/pwuser/workspace/lab04/shici/scrapy.cfg`，即外层工程目录。
- 工程名与爬虫名：工程名 `shici`；爬虫名 `tangshi`。
- `scrapy list` 的结果：`tangshi`。

**截图：** 版本、工程目录和爬虫名称。

![环境与版本](images/01_环境与版本.png)
![工程建立](images/02_工程建立.png)

说明：截图 `01_环境与版本.png` 显示 `pwd` 为 `/home/pwuser/workspace`，`python --version` 为 Python 3.12.3，`scrapy version` 为 Scrapy 2.19.0；`02_工程建立.png` 显示 `scrapy startproject shici` 创建成功，`mkdir -p data logs` 后 `scrapy genspider tangshi www.bspider.top` 生成爬虫，最后一次 `ls` 列出 `data logs scrapy.cfg shici`，说明工程结构与指导书一致，后续 scrapy 命令都在含 `scrapy.cfg` 的外层目录执行。

### 2. 网页分析与列表解析

| 目标 | HTML位置或属性 | 实际使用的XPath | 为什么这样写 |
|---|---|---|---|
| 一首诗的节点 | `div.typecont` 容器内的 `<span>`，一首诗占一个 span | `//div[@class='typecont']/span` | 开发者工具面包屑显示 `div.typecont > span`，列表按诗分行，取该容器的直接 span 子节点即可逐首处理 |
| 名称 | 当前 span 内 `<a>` 标签的文字 | `row.xpath("a/text()").get()` | 诗名是 `<a>` 的文本，`a/text()` 只取当前这一行链接里的文字，避免取到其他诗 |
| 作者 | 当前 span 内 `<a>` 外的直接文本 `(元稹)` | `row.xpath("text()").get()` 再 `.replace("(", "").replace(")", "")` | 作者在 `</a>` 之后、用括号包着，是 span 的直接文本节点；用 `text()` 取出后去掉两侧括号 |
| 详情链接 | 当前 span 内 `<a>` 的 `href` 属性（相对路径 `/gushiwen/ts/shiwenv_45c396367f59`） | `row.xpath("a/@href").get()` | 链接保存在属性里，要用 `@href`；取到的是相对路径，第三阶段再补域名 |

- 列表页实际地址、状态或跳转：`http://www.bspider.top/gushiwen/ts`，浏览器访问时自动补末尾 `/` 跳转到 `https://www.bspider.top/gushiwen/ts/`，属于正常跳转；期间该站曾出现 Cloudflare Error 1033 隧道故障，稍后自行恢复。
- 本轮找到的节点数：`列表节点数： 10`（取前10首，`rows = ...[:10]`）。
- 为什么作者不能用 `a/text()` 提取：在开发者工具里展开 span 可见 `<a href="...">行宫</a>(元稹)`，`<a>` 里只有诗名「行宫」，作者「(元稹)」在 `</a>` 外面，是 span 的直接文本。若用 `a/text()` 只会拿到诗名，作者为 `None`，因此必须用 `row.xpath("text()")` 取直接文本再清洗括号。
- 为什么字段提取用 `row.xpath()` 而不是从整张页面重新取第一条：整页有10个 span，如果在循环里对 `response` 重新取 `a/text()`，每次都会拿到第一首诗「行宫」，10条记录全变成同一首。以 `row`（当前诗的节点）为起点做相对 XPath，才能保证「这一首的名称、作者、链接」来自同一个 span，一一对应。

**截图：** 一个真实HTML节点、关键XPath和10组名称作者输出。

![列表页](images/03_列表页.png)
![节点结构](images/04_节点结构.png)
![真实HTML节点](images/05_真实HTML节点.png)
![第一阶段输出](images/06_第一阶段输出.png)

说明：`04_节点结构.png` 与 `05_真实HTML节点.png` 是浏览器开发者工具中的真实节点，面包屑为 `div.typecont > span`，展开后为 `<a href="/gushiwen/ts/shiwenv_45c396367f59" target="_blank">行宫</a>(元稹)`，可见作者在 `</a>` 外；`06_第一阶段输出.png` 是运行 `scrapy crawl tangshi` 的终端输出，打印「列表节点数： 10」以及行宫 元稹、登鹳雀楼 王之涣、新嫁娘词 王建、相思 王维、杂诗 王维、鹿柴 王维、竹里馆 王维、山中送别 王维、问刘十九 白居易、哥舒歌 西鄙人 共10组，与网页列表顺序和作者一致。

## 第二阶段：列表数据与CSV（第2课时，单元4—6）

### 1. Item与输出

- Item中声明的字段：`ShiciItem` 中声明 `name`、`author`、`content`、`url` 四个字段（`scrapy.Field()`）。
- 本阶段实际赋值的字段：只赋值 `name` 和 `author`；`content` 留给第三阶段详情页填写，`url` 按教材声明但不填值也不导出。
- `yield item` 所在位置：在 `parse()` 的 `for row in rows:` 循环内、每条诗创建并填好 `item` 之后，`yield item` 输出一条列表Item。
- 解释 `print()` 和 `yield` 的区别：`print()` 只是把内容显示在终端，Scrapy 的导出器和管道看不到这些数据；`yield item` 会把这一条结构化数据交给 Scrapy 引擎，供 CSV 导出器或管道继续处理。第一阶段只有 `print()`，所以日志里没有 `item_scraped_count`、CSV 也是空的；第二阶段改用 `yield item` 后才写出10条记录。`yield` 写在循环里，每次输出一首，不会像 `return` 那样在第一首时就结束函数。

**截图：** Item定义和输出代码。

![Item定义](images/核对_Item定义.png)
![第二阶段代码](images/核对_第二阶段代码.png)

说明：`核对_Item定义.png` 显示 `items.py` 中四个 `scrapy.Field()` 声明；`核对_第二阶段代码.png` 显示 `tangshi.py` 中 `from shici.items import ShiciItem`、循环内新建 `item`、用 `row.xpath()` 填 `name`/`author`、清洗括号后 `yield item`。这是排查空CSV时逐文件核对的真实输出，确认字段和 yield 都在，问题不在代码而在站点当时返回了0条。

### 2. CSV保存与回读

- 实际运行命令：`scrapy crawl tangshi -O data/tangshi_list.csv -s FEED_EXPORT_FIELDS=name,author -s FEED_EXPORT_ENCODING=utf-8-sig -s TELNETCONSOLE_ENABLED=False -s ITEM_PIPELINES={} -s LOG_FILE=logs/phase2.log`。其中 `-s ITEM_PIPELINES={}` 仅覆盖本次运行、临时关闭数据库管道，避免第四阶段启用 MySQLPipeline 后重跑造成重复入库；`-s LOG_FILE=logs/phase2.log` 使这次成功运行的计数写入日志文件。
- CSV路径：`/home/pwuser/workspace/lab04/shici/data/tangshi_list.csv`。
- 编码与表头顺序：`utf-8-sig`（BOM 便于表格软件识别中文），表头为 `name,author` 两列，名称在前。
- CSV回读记录数（不含表头）：10。
- 缺失数量与不同名称数量：`{'name': 0, 'author': 0}`，10个不同名称（`nunique() == 10`）。
- `phase2.log` 的 `item_scraped_count`：10（`grep item_scraped logs/phase2.log` 输出 `'item_scraped_count': 10`；日志追加保留此前两次抓到0条的失败记录，可对照修正过程）。

| 样本 | 诗名 | 作者 | 与网页是否一致 | 差异与处理 |
|---|---|---|---|---|
| 第一条 | 行宫 | 元稹 | 一致 | 无差异，网页列表第一行即「行宫(元稹)」 |
| 中间一条 | 杂诗 | 王维 | 一致 | 无差异，网页显示「杂诗(王维)」 |
| 最后一条 | 哥舒歌 | 西鄙人 | 一致 | 无差异，网页显示「哥舒歌(西鄙人)」 |

**截图：** 实际表头、pandas回读结果及统计。

![第二阶段日志](images/07_第二阶段日志.png)
![CSV内容](images/08_CSV内容.png)
![CSV回读](images/09_CSV回读.png)
![phase2成功计数](images/18_phase2成功计数.png)

说明：`08_CSV内容.png` 的 `cat data/tangshi_list.csv` 显示表头 `name,author` 和10行数据，与网页逐条一致；`09_CSV回读.png` 是 `实验核对.ipynb` 的CSV回读单元，打印10行表格、`记录数： 10`、`各列缺失数： {'name': 0, 'author': 0}`，并通过 `assert len==10`、`columns==['name','author']`、两列无缺失、`nunique()==10` 四项断言，最后打印「核对通过：10条、两列、无缺失、名称不重复」。`18_phase2成功计数.png` 显示 `grep item_scraped logs/phase2.log` 输出 `'item_scraped_count': 10`，对应日志中 `Stored csv feed (10 items)` 的成功记录。

## 第三阶段：详情请求与正文（第3课时，单元7—9）

### 1. 请求与数据传递

- 一条真实相对链接：`/gushiwen/ts/shiwenv_45c396367f59`（「行宫」列表节点中 `a/@href` 的值）。
- 补全后的实际请求地址：`http://www.bspider.top/gushiwen/ts/shiwenv_45c396367f59`（详情页地址栏显示为 `https://www.bspider.top/gushiwen/ts/shiwenv_45c396367f59`，https 为站点跳转，Scrapy 按教材方式补 http 域名后请求成功）。
- Request中meta的键名和保存的对象：键名 `kk`，保存的是当前这首诗在列表页创建并填好 `name`、`author` 的 `item` 对象，即 `meta={"kk": item}`。
- callback指定的方法：`callback=self.parse_detail`。
- 接收Item的位置：详情回调 `parse_detail(self, response)` 开头，`item = response.meta["kk"]`。
- 为什么callback后面不加括号：`callback=self.parse_detail` 传的是函数对象本身，交给 Scrapy 等详情响应回来时再调用；写成 `self.parse_detail()` 会在构造 Request 的当下就立即执行，且缺少 `response` 参数会报错，语义也变成「先执行再返回None」。
- 为什么不能用一个全局变量保存“当前诗名”：10个详情请求发出后，响应不一定按列表顺序返回（受网络、重试影响），全局变量只能存一个「当前值」，先回来的响应会拿到错误的诗名，造成名称、作者与正文串位。用 `meta={"kk": item}` 把对应的 Item 绑在每条请求上，响应回来时从自己的 `response.meta` 取回，天然一一对应。
- 本阶段在哪里输出完整Item，列表回调中原有的 `yield item` 怎样处理：完整Item只在 `parse_detail()` 末尾 `yield item` 输出一次；列表回调 `parse()` 中第二阶段的 `yield item` 已删除，改为 `yield scrapy.Request(...)`。若两处都 yield，会输出20条（10条只有名称作者、10条含正文），破坏数据完整性。

**截图：** 发出Request、传递meta、接收meta及输出Item的代码。

![第三阶段Request与meta](images/16_第三阶段Request与meta.png)

说明：`16_第三阶段Request与meta.png` 显示 `tangshi.py` 第三阶段最终版本：`parse()` 内 `url = row.xpath("a/@href").get()` 取相对链接、`url = "http://www.bspider.top" + url` 补全域名，`yield scrapy.Request(url, meta={"kk": item}, callback=self.parse_detail)` 发出详情请求；`parse_detail()` 内 `item = response.meta["kk"]` 取回同一条 Item，用 `string(//div[@class='contson'])` 补上 `content` 后 `yield item`。四阶段沿用同一份工程，代码在 JupyterLab 的 `shici/spiders/tangshi.py` 中保存。

### 2. 正文与JSON核对

- 正文XPath：`string(//div[@class='contson'])`。
- 使用 `string(...)` 的原因：正文被 `<br>` 分成两句，若用 `//div[@class='contson']/text()`，只能取到 `<br>` 前半句「寥落古行宫，宫花寂寞红。」；`string(...)` 返回该节点及其所有后代的合并文字，能把 `<br>` 前后的两句都取到。
- 正文清洗去掉哪些字符，保留哪些内容：`content.replace("\n", "").replace(" ", "")` 去掉换行符和空格，保留诗句文字、中文标点和网站提供的异文注释（如「（明年一作：年年）」）。
- JSON路径：`/home/pwuser/workspace/lab04/shici/data/tangshi_detail.json`。
- 实际记录数、缺失数、不同名称数量：记录数10，`{'name': 0, 'author': 0, 'content': 0}` 三列均无缺失，10个不同名称。

| 诗名 | 作者是否正确 | 正文是否完整 | `<br>`前后诗句是否都保留 | 差异与处理 |
|---|---|---|---|---|
| 行宫 | 正确（元稹） | 完整：寥落古行宫，宫花寂寞红。白头宫女在，闲坐说玄宗。 | 都保留 | 无差异，与详情页可见正文逐字一致 |
| 自选：山中送别 | 正确（王维） | 完整：山中相送罢，日暮掩柴扉。春草明年绿，王孙归不归？（明年一作：年年） | 都保留 | 无差异，异文注释也保留 |
| 自选：相思 | 正确（王维） | 完整：红豆生南国，春来发几枝。愿君多采撷，此物最相思。 | 都保留 | 无差异 |

**截图：** 正文HTML、解析代码、统计和3首诗的网页与结果对照。

![正文HTML](images/10_正文HTML.png)
![JSON内容](images/11_JSON内容.png)
![JSON回读](images/12_JSON回读.png)

说明：`10_正文HTML.png` 是详情页开发者工具中 `<div class="contson" id="contson45c396367f59">` 的真实节点，正文被 `<br>` 分成「寥落古行宫，宫花寂寞红。」和「白头宫女在，闲坐说玄宗。」两句；`12_JSON回读.png` 是 `实验核对.ipynb` 的JSON回读单元，打印10行名称作者表、`记录数： 10`、三列缺失数全0，并通过长度、字段集合、非空、正文非空字符串、名称不重复五项断言，最后列出10首诗名与正文，其中「行宫」两句完整。

## 第四阶段：MySQL入库与验证（第4课时，单元10—13）

### 1. 连接与建表

| 参数 | 实际值（密码打码） | 含义 |
|---|---|---|
| host | `mysql` | 课程Docker网络中的MySQL服务名 |
| port | `3306` | 容器网络中的MySQL端口 |
| user | `student` | 已有教学账号 |
| password | ****** | 课程教学账号密码（已打码） |
| database | `smartpark_lab` | 已有教学数据库 |

- 为什么host使用服务名而不是localhost：Docker 中 `localhost` 指向当前 course-workspace 容器，MySQL 在另一个 `mysql` 容器里，用服务名 `mysql` 才能通过 compose 的内部网络解析到数据库容器；写 `localhost` 会连接失败。不用 Windows 本机的 root 账号，也不要求在 Windows 开放3306端口。
- 建表执行结果；已有表是否保留：Notebook 执行 `CREATE TABLE IF NOT EXISTS tangshi (...)` 成功，打印「本轮入库前条数： 0」；`IF NOT EXISTS` 保证已有同名表时保留原表和数据，不清空历史记录。
- 表中id的作用：`id INT PRIMARY KEY AUTO_INCREMENT` 作为自增主键，唯一标识每条记录、便于按插入顺序查看最后10条；INSERT 时不需要自己填 id。

**截图：** 配置（密码打码）、建表及本轮入库前条数。

![建表与基准](images/13_建表与基准.png)

说明：`13_建表与基准.png` 来自 `实验核对.ipynb` 的数据库准备单元，显示 `CREATE TABLE IF NOT EXISTS tangshi` 的完整语句（id 自增主键、三个业务字段均 NOT NULL、utf8mb4 字符集）、`SELECT COUNT(*)` 取 `before_count` 和输出「本轮入库前条数： 0」，说明建表成功且本轮开始前表中没有历史记录。连接参数从 `settings.py` 用 `runpy.run_path()` 读取，密码在报告和截图中打码，不在报告里展示明文。

### 2. 管道与字段对应

- 连接在哪个方法建立：`MySQLPipeline.open_spider(self, spider)`，爬虫启动时从 `spider.settings` 读取5个连接参数，用 `pymysql.connect(...)` 建立一次连接并创建游标，不为每一首诗重连。
- 单条数据在哪个方法处理：`process_item(self, item, spider)`，每收到一条完整 Item 执行一次参数化 INSERT 并 `commit()`。
- 管道类怎样在settings.py中启用：把 `ITEM_PIPELINES = {}` 改为 `ITEM_PIPELINES = {"shici.pipelines.MySQLPipeline": 300}`，只保留一份有效定义；`300` 是执行优先级，不是数量。
- `commit()` 和 `return item` 分别有什么作用：`self.db_conn.commit()` 提交本次 INSERT 事务，让数据真正写入数据库；`return item` 把处理后的 Item 交回 Scrapy 引擎，使后面导出的 JSON 仍能拿到这条数据。`close_spider()` 在结束时关闭游标和连接。

| SQL列名（按顺序） | 对应Item键 | 对应values中第几个值 |
|---|---|---|
| name | `item["name"]` | 第1个 |
| author | `item["author"]` | 第2个 |
| content | `item["content"]` | 第3个 |

**截图：** 管道代码、参数化SQL及启用配置。

![管道INSERT代码](images/17_管道INSERT代码.png)
![启用管道配置](images/19_启用管道配置.png)

说明：`17_管道INSERT代码.png` 显示 `pipelines.py` 中 `values = (item["name"], item["author"], item["content"])` 按 name、author、content 顺序组成元组，`sql = "INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)"` 用三个 `%s` 占位符接收，`self.db_cur.execute(sql, values)` 由 pymysql 做参数转义，不手动拼接诗词文字，随后 `self.db_conn.commit()` 提交、`return item` 交回引擎；`19_启用管道配置.png` 显示 `settings.py` 中 `ITEM_PIPELINES = {"shici.pipelines.MySQLPipeline": 300}` 启用管道（该截图只截取配置项，未包含密码行）。这两份代码在 JupyterLab 的 `shici/pipelines.py` 和 `shici/settings.py` 中保存（第四阶段爬虫和 items.py 未改动）。

### 3. 本轮入库核对

- 本轮实际运行命令：`scrapy crawl tangshi -O data/tangshi_mysql.json -s FEED_EXPORT_FIELDS=name,author,content -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase4.log`，只运行一次。
- 入库前条数：0。
- 入库后条数：10。
- 本轮新增条数：10。
- 本轮JSON路径和条数：`/home/pwuser/workspace/lab04/shici/data/tangshi_mysql.json`，10条。
- 最后10条数据库记录与JSON是否逐字段一致：一致。按 `SELECT name, author, content FROM tangshi ORDER BY id DESC LIMIT 10` 取最后10条，组成元组集合后与本轮 JSON 的 `(name, author, content)` 元组集合比较，完全相等；断言 `after_count - before_count == 10`、`len(db_set) == 10`、`db_set == json_set` 全部通过。
- 是否出现ERROR或弃用警告，分别怎样处理：`grep -i "error" logs/phase4.log` 只匹配到 `scrapy.spidermiddlewares.httperror.HttpErrorMiddleware` 这个中间件类名，不是真正的 ERROR，无连接/SQL/字段错误；未因弃用警告改动代码，Scrapy 2.19 仍可正常运行。
- 若误运行多次、站点变化或未达到10条，如实说明：本轮只运行一次入库命令，未重复运行；站点曾在第二阶段前出现 Cloudflare Error 1033 隧道故障，导致一次导出抓到0条，重跑后恢复正常，本轮 `item_scraped_count: 10`，达到10条。

**截图：** 前后计数与逐字段比较结果。

![入库日志](images/14_入库日志.png)
![数据库核对](images/15_数据库核对.png)

说明：`14_入库日志.png` 显示 `grep item_scraped logs/phase4.log` 输出 `'item_scraped_count': 10`，`grep -i "error"` 只出现 `HttpErrorMiddleware` 类名；`15_数据库核对.png` 是 `实验核对.ipynb` 的入库核对单元输出，打印「入库前条数： 0 / 入库后条数： 10 / 本次新增： 10」以及「核对通过：新增10条，数据库最后10条与导出JSON逐字段一致」，证明本轮新增与字段一致性。

## 四个代码理解题

1. 找到获取所有诗词节点和提取名称、作者的代码，解释 `response.xpath()` 与 `row.xpath()` 的区别。

答：`response.xpath("//div[@class='typecont']/span")[:10]` 以整张列表页响应为起点，用绝对 XPath 找出10个诗词 span 节点；`row.xpath("a/text()")`、`row.xpath("text()")`、`row.xpath("a/@href")` 以循环中的当前 `row`（某一首诗的 span）为起点做相对定位。区别在起点和作用域：前者在整页范围内检索，后者只在这个 span 内部检索，因此取到的名称、作者、链接必定属于同一首诗。如果在循环里对 `response` 重复取 `a/text()`，每次都会拿到第一首「行宫」，10条记录全部重复；`row.xpath()` 保证了「当前这一首」的局部性，这是列表解析正确的关键。`.get()` 取第一个匹配结果、无匹配返回 None；`[:10]` 控制只处理前10首。

2. 找到详情Request和回调函数的代码，说明Item怎样从列表页传给详情页，以及完整Item在哪里输出。

答：列表页 `parse()` 里先创建 `item = ShiciItem()` 并填入 `name`、`author`，取 `a/@href` 补域名后 `yield scrapy.Request(url, meta={"kk": item}, callback=self.parse_detail)`。`meta` 是 Scrapy 请求携带的字典，会把这个 Item 对象随该请求一起调度；详情响应回来时调用 `parse_detail`，用 `item = response.meta["kk"]` 按同一个键名取回同一个 Item，只补 `content`，最后在该函数末尾 `yield item` 输出完整三字段数据。列表回调中第二阶段的 `yield item` 已删除，否则会额外输出10条无正文记录。之所以不用全局变量存「当前诗名」，是因为详情响应顺序不确定，绑定到每条请求的 meta 才能一一对应。

3. 找到正文XPath和清洗代码，解释为什么使用 `string(...)`，怎样验证没有漏掉后半首诗。

答：正文在 `<div class="contson">` 里，被 `<br>` 分成前后两句。用 `//div[@class='contson']/text()` 只能取到 `<br>` 前第一段文字，会漏掉后半首；`string(//div[@class='contson'])` 返回该节点及所有后代合并后的完整文字，前后两句都在。代码 `content.replace("\n", "").replace(" ", "")` 只去掉换行和空格，保留诗句和标点（含异文注释）。验证方法有两层：一是开发者工具 `10_正文HTML.png` 显示真实节点里 `<br>` 前后都有诗句，二是在详情页肉眼比对「行宫」完整正文，并在 JSON 回读 `12_JSON回读.png` 中确认 `content` 为「寥落古行宫，宫花寂寞红。白头宫女在，闲坐说玄宗。」两句俱全；断言 `content` 非空字符串、三列无缺失也全部通过。

4. 找到INSERT和提交代码，说明三个字段怎样对应SQL占位符；解释为什么重复运行仍可能重复入库，以及 `-O` 是否会清空数据库。

答：`values = (item["name"], item["author"], item["content"])` 按 name、author、content 顺序组成元组，`sql = "INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)"` 中三个 `%s` 与列名顺序一一对应：`item["name"]` 填 name 的占位符、`item["author"]` 填 author、`item["content"]` 填 content，`execute(sql, values)` 由 pymysql 安全地绑定参数，然后 `commit()` 提交。重复运行仍会重复入库：Scrapy 一次运行内的请求去重不等于 MySQL 跨多次运行的去重，`INSERT` 是新增语义、没有唯一约束去重，再跑一次就会再插入10条；`-O` 只覆盖本次导出的 `data/tangshi_mysql.json` 文件，不会连接数据库、更不会清空 `tangshi` 表。因此本实验只运行一次入库命令，并用 `before_count`/`after_count` 核对新增数量。

## 问题处理与AI使用

| 实际问题或报错 | 定位证据 | 修改位置与原因 | 重新验证结果 |
|---|---|---|---|
| 列表页出现 Cloudflare Error 1033（站点隧道故障） | 浏览器页面显示 `Error 1033 Cloudflare Tunnel error`，我这边同时访问也是同样错误，说明是站点端故障而非本机/网络问题 | 不修改代码，先保存报错截图，等待站点自行恢复；指导书要求站点不可用时请教师确认，不能用旧文件或编造数据代替 | 稍后刷新页面恢复，能看到「行宫(元稹)」列表，随后代码运行正常 |
| CSV回读报 `EmptyDataError: No columns to parse from file` | 截图显示 pandas 读取 `tangshi_list.csv` 抛出该异常，且 `wc -l data/tangshi_list.csv` 为 `0`，日志无 `item_scraped_count` | 逐文件核对 `items.py` 四字段和 `tangshi.py` 的 `yield item` 均正确（截图 `核对_Item定义.png`、`核对_第二阶段代码.png`），排除代码问题；判断为抓取当时站点抖动返回0条，不改代码、重跑导出命令 | 重跑后终端显示 `Stored csv feed (10 items)`、`item_scraped_count: 10`，CSV 有表头+10行，回读通过（截图 `07`、`08`、`09`） |

上述两问题的截图证据（`问题01` 站点故障页、`问题02` 空CSV报错、`问题03` 零行证据）：

![站点1033故障](images/问题01_站点1033.png)

![空CSV报错](images/问题02_空CSV报错.png)

![零行证据](images/问题03_零行证据.png)

- 是否使用AI；用于哪些位置：使用AI辅助。用于解释四个阶段的要求和XPath线索、排查上述报错（Error 1033、空CSV）、给出每阶段可运行的代码框架和核对断言，以及整理本报告草稿；网页节点、XPath、条数、正文和数据库结果都由我在浏览器、Terminal 和 Notebook 中亲自核对后才采用。
- 对AI建议怎样进行网页、代码或数据核对：AI 给出的 XPath 先在浏览器开发者工具里对照真实 HTML（`04`、`05`、`10` 截图）确认节点层级和作者位置；代码在 JupyterLab 里保存后亲自运行，用终端日志的 `item_scraped_count` 和 CSV/JSON 实际内容验证，不只看命令是否报错；数据用 CSV/JSON 回读断言与数据库前后计数逐字段比对；AI 对报错的判断（如空CSV是站点抖动）先由 `cat` 文件、`wc -l`、逐文件核对代码等证据验证，证据不足时不盲目改代码；凭据以课程配置和指导书为准并在提交材料中打码。

## 提交自查

- [x] 四阶段代码已补全，工程文件已保存。
- [x] CSV、两份JSON和必要日志完整。
- [x] Notebook保留真实统计与核对输出，未用手工数据冒充结果。
- [x] 截图与四阶段对应，解释了关键代码（截图文件见 `images/`，说明文字在对应段落）。
- [x] 保留已有数据库数据，没有清表凑数量（使用 `CREATE TABLE IF NOT EXISTS` 和 `before_count` 核对）。
- [x] 密码与认证信息已遮挡，未混入教师答案和无关文件。
- [x] 上传到原GitHub作业仓库，并向学习通提交原仓库链接。

未完成项及原因：无。
